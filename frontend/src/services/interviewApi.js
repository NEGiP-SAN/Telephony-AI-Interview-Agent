const API_URL = import.meta.env.VITE_API_URL;

export async function startInterview({ candidateName, phoneNumber }) {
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

  return data;
}
