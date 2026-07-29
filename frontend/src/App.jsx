import { useState, useEffect } from "react";
import Recorder from "./components/Recorder";
import FeedbackReport from "./components/FeedbackReport";
import TrendChart from "./components/TrendChart";
import { createSession, uploadAudio, getTrends } from "./api";
import "./App.css";

export default function App() {
  const [questionPrompt, setQuestionPrompt] = useState("Tell me about a time you failed.");
  const [sessionId, setSessionId] = useState(null);
  const [feedback, setFeedback] = useState(null);
  const [trends, setTrends] = useState([]);
  const [status, setStatus] = useState("idle"); // idle | recording | analyzing | done | error
  const [errorMsg, setErrorMsg] = useState("");

  useEffect(() => {
    getTrends(1).then((data) => setTrends(data.trends)).catch(() => {});
  }, [feedback]);

  async function handleStartQuestion() {
    setFeedback(null);
    setStatus("idle");
    try {
      const { session_id } = await createSession(questionPrompt);
      setSessionId(session_id);
    } catch (e) {
      setErrorMsg(e.message);
      setStatus("error");
    }
  }

  async function handleRecordingComplete(blob) {
    if (!sessionId) return;
    setStatus("analyzing");
    setErrorMsg("");
    try {
      const result = await uploadAudio(sessionId, blob);
      setFeedback(result);
      setStatus("done");
    } catch (e) {
      setErrorMsg(e.message);
      setStatus("error");
    }
  }

  return (
    <div className="app">
      <h1>AI Interview Coach</h1>

      <div className="prompt-box">
        <label>Question:</label>
        <input
          value={questionPrompt}
          onChange={(e) => setQuestionPrompt(e.target.value)}
        />
        <button onClick={handleStartQuestion}>New Session</button>
      </div>

      {sessionId && (
        <Recorder
          onRecordingComplete={handleRecordingComplete}
          disabled={status === "analyzing"}
        />
      )}

      {status === "analyzing" && <p className="status">Analyzing your answer...</p>}
      {status === "error" && <p className="status error">{errorMsg}</p>}

      <FeedbackReport feedback={feedback} />
      <TrendChart trends={trends} />
    </div>
  );
}
