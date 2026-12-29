import "./App.css";
import { useState } from "react";
import Header from "./components/Header.jsx";
import Dialing from "./components/Dialing.jsx";
import NoAnswer from "./components/NoAnswer.jsx";
import InProgress from "./components/InProgress.jsx";
import Completed from "./components/Completed.jsx";
import InterviewForm from "./components/InterviewForm.jsx";
import { startInterview } from "./components/interviewApi.js";
import useInterviewEvents from "./hooks/useInterviewEvents.js";

function App() {
  const [candidateName, setCandidateName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [status, setStatus] = useState("idle");

  const [interviewId, setInterviewId] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  useInterviewEvents(interviewId, setStatus, setError);

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const data = await startInterview({
        candidateName,
        phoneNumber,
      });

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
