import { useState } from "react";
import "./App.css";

function App() {
  const [candidateName, setCandidateName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");

  return (
    <main className="page">
      <header className="header">
        <div className="brand">
          <span>Interview Agent</span>
        </div>

        <span className="header-label">AI Interview System</span>
      </header>

      <section>
        <div>
          <div>
            <h1>Start an Interview</h1>
            <p>
              Enter the candidate details to initiate an AI-powered phone
              interview.
            </p>
          </div>

          <form>
            <div>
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

            <div>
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

            <button type="submit">Start Interview</button>
          </form>
        </div>
      </section>
    </main>
  );
}

export default App;
