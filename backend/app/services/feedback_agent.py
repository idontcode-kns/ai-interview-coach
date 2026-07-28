"""
Single-node LangGraph agent that turns transcript + prosody metrics into
structured coaching feedback.

Provider fallback chain (all free): Groq -> Gemini -> local Ollama.
This isn't over-engineering — it's what keeps a live demo from dying if
one free-tier API is rate-limited or down mid-presentation.
"""
import json
import logging
from typing import TypedDict, Optional

import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from langgraph.graph import StateGraph, END

from app.core.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert interview coach. You will be given a
transcript of a spoken interview answer, delivery metrics, and (optionally)
the user's recent session history. Respond with ONLY valid JSON, no markdown
fences, in exactly this shape:

{
  "clarity_score": <1-10 int>,
  "pace_score": <1-10 int>,
  "confidence_score": <1-10 int>,
  "strengths": [<string>, ...],
  "improvements": [<string>, ...],
  "trend_note": <string, comparison to recent sessions, or "" if none available>
}"""


def _build_user_prompt(transcript_text: str, prosody: dict, filler: dict, recent_summary: Optional[str]) -> str:
    return f"""TRANSCRIPT:
{transcript_text}

DELIVERY METRICS:
- Words per minute: {prosody['wpm']}
- Pause count: {prosody['pause_count']} (avg {prosody['avg_pause_ms']}ms)
- Filler words: {filler['filler_count']} ({filler['filler_rate_per_100_words']} per 100 words)
- Pitch variance: {prosody['pitch_variance']} (low = monotone)

RECENT SESSION HISTORY:
{recent_summary or "No prior sessions."}

Give feedback as specified."""


class AgentState(TypedDict):
    transcript_text: str
    prosody: dict
    filler: dict
    recent_summary: Optional[str]
    result: Optional[dict]
    provider_used: Optional[str]


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=4),
       retry=retry_if_exception_type(Exception), reraise=True)
def _call_groq(user_prompt: str) -> str:
    from groq import Groq
    client = Groq(api_key=settings.groq_api_key)
    resp = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt}],
        temperature=0.3,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=4),
       retry=retry_if_exception_type(Exception), reraise=True)
def _call_gemini(user_prompt: str) -> str:
    import google.generativeai as genai
    genai.configure(api_key=settings.gemini_api_key)
    model = genai.GenerativeModel("gemini-2.0-flash", system_instruction=SYSTEM_PROMPT)
    resp = model.generate_content(user_prompt)
    return resp.text


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=4),
       retry=retry_if_exception_type(Exception), reraise=True)
def _call_ollama(user_prompt: str) -> str:
    # Fully local, zero API key, zero rate limit — the "works with no internet" fallback
    resp = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3.1", "prompt": f"{SYSTEM_PROMPT}\n\n{user_prompt}", "stream": False},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["response"]


def _parse_json_response(raw: str) -> dict:
    # Models sometimes wrap JSON in ```json fences, or add stray text around it,
    # despite instructions -- extract the outermost {...} block defensively
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1:
        cleaned = cleaned[start:end + 1]
    return json.loads(cleaned)


def generate_feedback_node(state: AgentState) -> AgentState:
    user_prompt = _build_user_prompt(
        state["transcript_text"], state["prosody"], state["filler"], state["recent_summary"]
    )

    providers = [("groq", _call_groq), ("gemini", _call_gemini), ("ollama", _call_ollama)]
    errors = []

    for name, fn in providers:
        try:
            raw = fn(user_prompt)
            parsed = _parse_json_response(raw)
            state["result"] = parsed
            state["provider_used"] = name
            return state
        except Exception as e:
            print(f"[feedback_agent] Provider '{name}' failed: {e}")
            logger.warning(f"Provider '{name}' failed: {e}")
            errors.append(f"{name}: {e}")
            continue

    # All three failed — return a safe degraded response rather than crashing the request
    state["result"] = {
        "clarity_score": 0, "pace_score": 0, "confidence_score": 0,
        "strengths": [], "improvements": ["Feedback generation temporarily unavailable."],
        "trend_note": "",
    }
    state["provider_used"] = "none (" + " || ".join(errors) + ")"
    return state


def build_feedback_graph():
    graph = StateGraph(AgentState)
    graph.add_node("generate_feedback", generate_feedback_node)
    graph.set_entry_point("generate_feedback")
    graph.add_edge("generate_feedback", END)
    return graph.compile()


_compiled_graph = build_feedback_graph()


def run_feedback_agent(transcript_text: str, prosody: dict, filler: dict, recent_summary: Optional[str] = None) -> dict:
    final_state = _compiled_graph.invoke({
        "transcript_text": transcript_text,
        "prosody": prosody,
        "filler": filler,
        "recent_summary": recent_summary,
        "result": None,
        "provider_used": None,
    })
    return {"feedback": final_state["result"], "provider_used": final_state["provider_used"]}