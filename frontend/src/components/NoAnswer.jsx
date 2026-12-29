import { Phone } from "lucide-react";

function NoAnswer({ onReset }) {
  return (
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

      <button className="primary-button" onClick={onReset}>
        Try Again
      </button>
    </div>
  );
}

export default NoAnswer;
