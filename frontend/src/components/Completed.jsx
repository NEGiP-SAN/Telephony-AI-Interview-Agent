import { CheckCircle } from "lucide-react";

function Completed({ onReset }) {
  return (
    <div className="status-card">
      <div className="status-icon completed-icon">
        <CheckCircle size={28} />
      </div>

      <h1>Interview Completed</h1>

      <p className="status-description mb-24">
        The interview has been completed successfully.
      </p>

      <button className="primary-button" onClick={onReset}>
        Start Another Interview
      </button>
    </div>
  );
}

export default Completed;
