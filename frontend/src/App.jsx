import "./App.css";
import { useEffect, useState } from "react";
import Header from "./components/Header.jsx";
import Dialing from "./components/Dialing.jsx";
import NoAnswer from "./components/NoAnswer.jsx";
import InProgress from "./components/InProgress.jsx";
import Completed from "./components/Completed.jsx";
import InterviewForm from "./components/InterviewForm.jsx";

const API_URL = import.meta.env.VITE_API_URL;

function App() {
  const [candidateName, setCandidateName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [status, setStatus] = useState("idle");

  const [interviewId, setInterviewId] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!interviewId) {
      return;
    }

    const eventSource = new EventSource(
      `${API_URL}/interviews/${interviewId}/events`,
    );

    eventSource.onmessage = (event) => {
      const data = JSON.parse(event.data);

      console.log("Interview status:", data.status);

      switch (data.status) {
        case "dialing":
          setStatus("dialing");
          break;

        case "no_answer":
          setStatus("no_answer");
          eventSource.close();
          break;

        case "in_progress":
          setStatus("in_progress");
          break;

        case "completed":
          setStatus("completed");
          eventSource.close();
          break;

        case "failed":
          setError("The interview call failed");
          setStatus("idle");
          eventSource.close();
          break;

        default:
          console.warn("Unknown interview status:", data.status);
      }
    };

    eventSource.onerror = (error) => {
      // EventSource automatically attempts to reconnect
      console.error("SSE connection error:", error);
    };

    return () => {
      eventSource.close();
    };
  }, [interviewId]);

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/interviews`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          candidate_name: candidateName,
          phone_number: `+91${phoneNumber}`,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to start interview");
      }

      // Save the interview ID returned by FastAPI
      setInterviewId(data.id);

      // Show the calling screen only after successful dispatch
      setStatus("dialing");
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  }

  function handleReset() {
    setStatus("idle");
    setInterviewId(null);
    setError("");
  }

  return (
    <main className="page">
      <Header />
      <section className="main-content">
        {status === "idle" && (
          <InterviewForm
            candidateName={candidateName}
            phoneNumber={phoneNumber}
            setCandidateName={setCandidateName}
            setPhoneNumber={setPhoneNumber}
            onSubmit={handleSubmit}
            loading={loading}
            error={error}
          />
        )}

        {status === "dialing" && (
          <Dialing
            candidateName={candidateName}
            phoneNumber={phoneNumber}
            interviewId={interviewId}
          />
        )}

        {status === "no_answer" && <NoAnswer onReset={handleReset} />}

        {status === "in_progress" && (
          <InProgress
            candidateName={candidateName}
            phoneNumber={phoneNumber}
            interviewId={interviewId}
          />
        )}

        {status === "completed" && <Completed onReset={handleReset} />}
      </section>
    </main>
  );
}

export default App;
