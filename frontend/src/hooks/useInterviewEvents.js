import { useEffect } from "react";

const API_URL = import.meta.env.VITE_API_URL;

function useInterviewEvents(interviewId, setStatus, setError) {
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
  }, [interviewId, setStatus, setError]);
}

export default useInterviewEvents;
