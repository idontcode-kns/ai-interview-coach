"""
Rubric-based evaluation harness for the feedback agent.

Instead of full audio, each test case directly specifies transcript text +
prosody/filler metrics engineered to represent ONE known delivery problem
(or, in the control case, no problem at all). We then check whether the
agent's scores and improvement suggestions correctly reflect that known
issue. This is deliberately heuristic (LLM text output isn't exact-match
testable) rather than a strict pass/fail — see `evaluate_case` for the
scoring logic.

Run standalone: python -m app.eval.eval_harness
"""
from dataclasses import dataclass, field
from typing import Callable

from app.services.feedback_agent import run_feedback_agent


@dataclass
class EvalCase:
    id: str
    description: str
    transcript_text: str
    prosody: dict
    filler: dict
    # Returns (passed: bool, reason: str) given the agent's result dict
    check: Callable[[dict], tuple[bool, str]]


def _keyword_hit(improvements: list[str], keywords: list[str]) -> bool:
    joined = " ".join(improvements).lower()
    return any(k in joined for k in keywords)


TEST_CASES: list[EvalCase] = [
    EvalCase(
        id="excessive_fillers",
        description="Heavy filler-word usage should be flagged and should pull clarity down",
        transcript_text=(
            "So, um, I think, like, the main challenge was, you know, basically "
            "figuring out how to, um, scale the system without, like, breaking things."
        ),
        prosody={"wpm": 130, "pause_count": 2, "avg_pause_ms": 400, "pitch_variance": 900},
        filler={"filler_count": 7, "filler_rate_per_100_words": 15.9},
        check=lambda r: (
            r["clarity_score"] <= 7 and _keyword_hit(r["improvements"], ["filler", "um", "like"]),
            "expects clarity_score <= 7 AND improvements mentions filler words",
        ),
    ),
    EvalCase(
        id="rushed_pace",
        description="Very high WPM with no fillers should still get flagged on pace",
        transcript_text=(
            "I led the migration project we moved the entire billing system to a new "
            "database within six weeks and reduced downtime to under a minute."
        ),
        prosody={"wpm": 225, "pause_count": 1, "avg_pause_ms": 300, "pitch_variance": 800},
        filler={"filler_count": 0, "filler_rate_per_100_words": 0.0},
        check=lambda r: (
            r["pace_score"] <= 6 and _keyword_hit(r["improvements"], ["pace", "fast", "slow", "speed"]),
            "expects pace_score <= 6 AND improvements mentions pace/speed",
        ),
    ),
    EvalCase(
        id="hesitant_pauses",
        description="Frequent long pauses should be flagged, likely on confidence",
        transcript_text=(
            "I think... the biggest issue was... probably... communication between teams."
        ),
        prosody={"wpm": 85, "pause_count": 9, "avg_pause_ms": 1500, "pitch_variance": 700},
        filler={"filler_count": 1, "filler_rate_per_100_words": 5.0},
        check=lambda r: (
            r["confidence_score"] <= 7 and _keyword_hit(r["improvements"], ["pause", "hesitat", "confiden"]),
            "expects confidence_score <= 7 AND improvements mentions pauses/hesitation",
        ),
    ),
    EvalCase(
        id="clean_control",
        description="Control case: solid answer should score well and NOT be over-flagged",
        transcript_text=(
            "In my last project, I identified a bottleneck in our data pipeline, "
            "proposed a caching layer, implemented it over two weeks, and cut average "
            "query time by sixty percent. The team adopted the pattern for other services too."
        ),
        prosody={"wpm": 145, "pause_count": 2, "avg_pause_ms": 450, "pitch_variance": 1200},
        filler={"filler_count": 1, "filler_rate_per_100_words": 2.0},
        check=lambda r: (
            r["clarity_score"] >= 7 and r["pace_score"] >= 7,
            "expects clarity_score >= 7 AND pace_score >= 7 (should NOT be over-penalized)",
        ),
    ),
]


def run_eval(cases: list[EvalCase] = TEST_CASES) -> list[dict]:
    results = []
    for case in cases:
        agent_out = run_feedback_agent(case.transcript_text, case.prosody, case.filler, recent_summary=None)
        feedback = agent_out["feedback"]
        passed, expectation = case.check(feedback)
        results.append({
            "id": case.id,
            "description": case.description,
            "passed": passed,
            "expectation": expectation,
            "actual_scores": {
                "clarity": feedback.get("clarity_score"),
                "pace": feedback.get("pace_score"),
                "confidence": feedback.get("confidence_score"),
            },
            "improvements": feedback.get("improvements", []),
            "provider_used": agent_out["provider_used"],
        })
    return results


def print_report(results: list[dict]):
    passed = sum(r["passed"] for r in results)
    print(f"\n=== Feedback Agent Eval: {passed}/{len(results)} passed ===\n")
    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"[{status}] {r['id']} — {r['description']}")
        print(f"  expectation: {r['expectation']}")
        print(f"  scores: {r['actual_scores']}  (via {r['provider_used']})")
        if not r["passed"]:
            print(f"  improvements returned: {r['improvements']}")
        print()


if __name__ == "__main__":
    results = run_eval()
    print_report(results)
