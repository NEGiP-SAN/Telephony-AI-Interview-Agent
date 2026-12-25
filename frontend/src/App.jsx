import "./App.css";
import { useState } from "react";
import { PhoneCall, RotateCcw } from "lucide-react";

function App() {
  const [candidateName, setCandidateName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [status, setStatus] = useState("idle");

  function handleSubmit(event) {
    event.preventDefault();

    setStatus("calling");
  }

  function handleReset(event) {
    event.preventDefault();

    setStatus("idle");
  }
  return (
    <main className="page">
      <header className="header">
        <div className="brand">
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
                  type="text"
                  placeholder="Enter candidate name"
                  value={candidateName}
                  onChange={(event) => setCandidateName(event.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="phoneNumber">Phone Number</label>

                <input
                  id="phoneNumber"
                  type="tel"
                  placeholder="+91 XXXXX XXXXX"
                  value={phoneNumber}
                  onChange={(event) => setPhoneNumber(event.target.value)}
                  required
                />
              </div>

              <button type="submit" className="primary-button">
                Start Interview
              </button>
            </form>

            <p className="card-footer">
              The candidate will receive an automated phone call.
            </p>
          </div>
        )}

        {status === "calling" && (
          <div>
            <div>
              <PhoneCall />
            </div>

            <h1>Interview in Progress</h1>

            <p>The interview call is being processed.</p>

            <div>
              <span>Candidate</span>
              <strong>{candidateName}</strong>
            </div>

            <div>
              <span>Phone Number</span>
              <strong>{phoneNumber}</strong>
            </div>

            <div>
              <span>Status</span>
              <strong>Calling...</strong>
            </div>
            <button onClick={handleReset}>
              <RotateCcw />
              Start Another Interview
            </button>
          </div>
        )}
      </section>
    </main>
  );
}

export default App;
