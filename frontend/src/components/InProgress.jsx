import { PhoneCall } from "lucide-react";
import CandidateDetails from "./CandidateDetails";

function InProgress({ candidateName, phoneNumber, interviewId }) {
  return (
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

      <CandidateDetails
        candidateName={candidateName}
        phoneNumber={phoneNumber}
        interviewId={interviewId}
        status="In Progress"
      />
    </div>
  );
}

export default InProgress;
