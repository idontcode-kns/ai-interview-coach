const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function createSession(questionPrompt) {
  const res = await fetch(`${BASE_URL}/api/sessions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question_prompt: questionPrompt, user_id: 1 }),
  });
  if (!res.ok) throw new Error("Failed to create session");
  return res.json();
}

export async function uploadAudio(sessionId, audioBlob) {
  const formData = new FormData();
  formData.append("file", audioBlob, "answer.webm");
  const res = await fetch(`${BASE_URL}/api/sessions/${sessionId}/audio`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    throw new Error(detail.detail || "Failed to analyze audio");
  }
  return res.json();
}

export async function getTrends(userId = 1) {
  const res = await fetch(`${BASE_URL}/api/users/${userId}/trends`);
  if (!res.ok) throw new Error("Failed to fetch trends");
  return res.json();
}
