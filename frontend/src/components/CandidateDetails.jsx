function CandidateDetails({ candidateName, phoneNumber, interviewId, status }) {
  return (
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
        <strong className="calling-text">{status}</strong>
      </div>
    </div>
  );
}

export default CandidateDetails;
