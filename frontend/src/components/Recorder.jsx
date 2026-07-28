import { useState, useRef } from "react";

export default function Recorder({ onRecordingComplete, disabled }) {
  const [isRecording, setIsRecording] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);

  async function startRecording() {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const recorder = new MediaRecorder(stream);
    chunksRef.current = [];

    recorder.ondataavailable = (e) => chunksRef.current.push(e.data);
    recorder.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: "audio/webm" });
      onRecordingComplete(blob);
      stream.getTracks().forEach((track) => track.stop()); // release the mic
    };

    recorder.start();
    mediaRecorderRef.current = recorder;
    setIsRecording(true);
    setElapsedSec(0);
    timerRef.current = setInterval(() => setElapsedSec((s) => s + 1), 1000);
  }

  function stopRecording() {
    mediaRecorderRef.current?.stop();
    clearInterval(timerRef.current);
    setIsRecording(false);
  }

  return (
    <div className="recorder">
      {!isRecording ? (
        <button onClick={startRecording} disabled={disabled}>
          🎙️ Start Answer
        </button>
      ) : (
        <button onClick={stopRecording} className="recording">
          ⏹ Stop ({elapsedSec}s)
        </button>
      )}
    </div>
  );
}
