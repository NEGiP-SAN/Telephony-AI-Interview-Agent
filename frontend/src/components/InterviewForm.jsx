import { Phone } from "lucide-react";

function InterviewForm({
  candidateName,
  phoneNumber,
  setCandidateName,
  setPhoneNumber,
  onSubmit,
  loading,
  error,
}) {
  return (
    <div className="interview-card">
      <div className="card-heading">
        <h1>Start an Interview</h1>

        <p>
          Enter the candidate details to initiate an AI-powered phone interview.
        </p>
      </div>

      <form onSubmit={onSubmit}>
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

        <button type="submit" className="primary-button" disabled={loading}>
          <Phone size={17} />
          {loading ? "Starting Interview..." : "Start Interview"}
        </button>
      </form>

      <p className="card-footer">
        The candidate will receive an automated phone call.
      </p>
    </div>
  );
}

export default InterviewForm;
