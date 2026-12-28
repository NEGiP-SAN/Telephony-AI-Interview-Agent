import "./App.css";
import { useEffect, useState } from "react";
import { Phone, PhoneCall, CheckCircle } from "lucide-react";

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
      <header className="header">
        <div className="brand">
          <div className="brand-icon">
            <Phone size={20} />
          </div>

          <span>Interview Agent</span>
        </div>

        <span className="header-label">AI Interview System</span>
      </header>

      <section className="main-content">
        {status === "idle" && (
          <div className="interview-card">
            <div className="card-heading">
              <h1>Start an Interview</h1>
              <p>
                Enter the candidate details to initiate an AI-powered phone
                interview.
              </p>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="candidateName">Candidate Name</label>

                <input
                  id="candidateName"
                  className="name-input"
                  type="text"
                  placeholder="Enter candidate name"
                  value={candidateName}
                  onChange={(event) => setCandidateName(event.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="phoneNumber">Phone Number</label>

                <div className="phone-input-wrapper">
                  <span className="country-code">+91</span>

                  <input
                    id="phoneNumber"
                    className="phone-input"
                    type="tel"
                    placeholder="Enter 10-digit number"
                    value={phoneNumber}
                    onChange={(event) => {
                      const value = event.target.value
                        .replace(/\D/g, "")
                        .slice(0, 10);
                      setPhoneNumber(value);
                    }}
                    maxLength={10}
                    required
                  />
                </div>
              </div>

              {error && <p className="error-message">{error}</p>}

              <button
                type="submit"
                className="primary-button"
                disabled={loading}
              >
                <Phone size={17} />
                {loading ? "Starting Interview..." : "Start Interview"}
              </button>
            </form>

            <p className="card-footer">
              The candidate will receive an automated phone call.
            </p>
          </div>
        )}

        {status === "dialing" && (
          <div className="status-card">
            <div className="status-icon calling-icon">
              <PhoneCall size={28} />
            </div>

            <h1>Calling Candidate</h1>

            <p className="status-description">
              Your interview agent is initiating the phone call.
            </p>

            <div className="candidate-details">
              <div className="detail-row mb-16">
                <span>Candidate</span>
                <strong>{candidateName}</strong>
              </div>

              <div className="detail-row mb-16">
                <span>Phone Number</span>
                <strong className="phone-value">+91 {phoneNumber}</strong>
              </div>

              <div className="interview-id-container mb-16">
                <span className="interview-id-label">Interview ID</span>
                <div className="interview-id-value">{interviewId}</div>
              </div>

              <div className="detail-row">
                <span>Status</span>
                <strong className="calling-text">Dialing...</strong>
              </div>
            </div>
          </div>
        )}

        {status === "no_answer" && (
          <div className="status-card">
            <div className="status-icon no-answer-icon">
              <Phone size={28} />
            </div>

            <h1>Candidate Didn't Answer</h1>

            <p className="status-description mb-24">
              The candidate did not answer the phone call.
              <br />
              You can try starting another interview.
            </p>

            <button className="primary-button" onClick={handleReset}>
              Try Again
            </button>
          </div>
        )}

        {status === "in_progress" && (
          <div className="status-card">
            <div className="status-icon calling-icon">
              <PhoneCall size={28} />
            </div>

            <h1>Interview In Progress</h1>

            <p className="status-description">
              The candidate has answered.
              <br />
              The AI interview is now in progress.
            </p>

            <div className="candidate-details">
              <div className="detail-row mb-16">
                <span>Candidate</span>
                <strong>{candidateName}</strong>
              </div>

              <div className="detail-row mb-16">
                <span>Phone Number</span>
                <strong className="phone-value">+91 {phoneNumber}</strong>
              </div>

              <div className="interview-id-container mb-16">
                <span className="interview-id-label">Interview ID</span>
                <div className="interview-id-value">{interviewId}</div>
              </div>

              <div className="detail-row">
                <span>Status</span>
                <strong className="calling-text">In Progress</strong>
              </div>
            </div>
          </div>
        )}

        {status === "completed" && (
          <div className="status-card">
            <div className="status-icon completed-icon">
              <CheckCircle size={28} />
            </div>

            <h1>Interview Completed</h1>

            <p className="status-description mb-24">
              The interview has been completed successfully.
            </p>

            <button className="primary-button" onClick={handleReset}>
              Start Another Interview
            </button>
          </div>
        )}
      </section>
    </main>
  );
}

export default App;
