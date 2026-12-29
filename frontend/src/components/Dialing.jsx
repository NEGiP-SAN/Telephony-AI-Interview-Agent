import { PhoneCall } from "lucide-react";
import CandidateDetails from "./CandidateDetails";

function Dialing({ candidateName, phoneNumber, interviewId }) {
  return (
    <div className="status-card">
      <div className="status-icon calling-icon">
        <PhoneCall size={28} />
      </div>

      <h1>Calling Candidate</h1>

      <p className="status-description">
        Your interview agent is initiating the phone call.
      </p>

      <CandidateDetails
        candidateName={candidateName}
        phoneNumber={phoneNumber}
        interviewId={interviewId}
        status="Dialing..."
      />
    </div>
  );
}

export default Dialing;
