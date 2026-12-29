# LiveKit AI Telephony Agent

An AI-powered telephone interview agent built with **LiveKit Agents** and **Twilio SIP**. It places a call via Twilio, connects the caller into a LiveKit room, and lets the AI agent converse using STT → LLM → TTS.

## Architecture

```text
React Frontend → FastAPI Backend → LiveKit Outbound SIP Trunk → Twilio → Candidate → LiveKit Room → AI Agent (STT → LLM → TTS)
```

The frontend communicates with the backend through REST APIs and Server-Sent Events (SSE) to display real-time interview status updates.

## Screenshots

### Application Interface

![Interview Dashboard](screenshots/dashboard.png)

### Outbound Calling

![Calling Interface](screenshots/calling.png)

### No Answer Interface

![Interview Completed](screenshots/no_answer.png)

### Completed Interface

![Interview Completed](screenshots/completed.png)


## 1. Requirements

- Docker
- Node.js and npm (for local frontend development)
- Python and uv (for local backend and agent development)
- LiveKit Cloud project
- Twilio account + voice-capable phone number + Elastic SIP Trunk
- LiveKit API credentials
- STT / LLM / TTS provider credentials

## 2. Environment Variables (`.env` in project root)

```env
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

SIP_OUTBOUND_TRUNK_ID=your_sip_outbound_trunk_id

DEEPGRAM_API_KEY=your_deepgram_api_key
SARVAM_API_KEY=your_sarvam_api_key
GROQ_API_KEY=your_groq_api_key

DATABASE_URL=postgresql+psycopg://user:password@host/database
BACKEND_URL=your_backend_url
AGENT_NAME=my-agent

VITE_API_URL=http://localhost:8080
```

`VITE_API_URL` specifies the backend API URL used by the React frontend. For the Docker development setup, it is injected through Compose's `env_file`.

## 3. Connecting Twilio to LiveKit

**Twilio side:**
1. Buy a voice-capable phone number.
2. Create an Elastic SIP Trunk (`Elastic SIP Trunking → Trunks → Create`), e.g. named `livekit-outbound`.
3. Under **Termination**, set a unique Trunk Name (e.g. `your-trunk.pstn.twilio.com`) — this becomes your SIP hostname.
4. Create SIP credentials: `Voice → Credential Lists → Create` (username/password).
5. Attach that credential list under **Termination → Authentication**.
6. Under **Numbers**, associate your purchased phone number with the trunk (used as caller ID).

**LiveKit side:**
1. In LiveKit Cloud: `Telephony → SIP trunks → Create new trunk → Outbound`.
2. Configure via JSON editor:
```json
{
  "name": "your-trunk",
  "address": "your-address.pstn.twilio.com",
  "transport": "SIP_TRANSPORT_TLS",
  "numbers": ["+919876543210"],
  "authUsername": "your_username",
  "authPassword": "your-sip-password"
}
```
3. Create the trunk, then copy its **Trunk ID** (`ST_xxxxxxxxxxxxxxxxx`) into `.env` as `SIP_OUTBOUND_TRUNK_ID`. Only needs to be created once.

## 4. Making an Outbound Call

The backend requests LiveKit to create a SIP participant:

```python
participant = await livekit_api.sip.create_sip_participant(
    sip_trunk_id,
    phone_number,
    room_name,
    participant_identity="candidate",
    participant_name="candidate_name",
    wait_until_answered=False,
)
```

Flow: Backend → LiveKit (create SIP participant) → SIP INVITE → Twilio → PSTN → phone rings.

### Interview Status Updates

The backend tracks the interview lifecycle using statuses such as:

- `PENDING`
- `DIALING`
- `IN_PROGRESS`
- `COMPLETED`
- `FAILED`
- `NO_ANSWER`

The frontend uses **Server-Sent Events (SSE)** to receive interview status updates without repeatedly polling the backend.

When an interview starts, the frontend establishes an SSE connection using the interview ID. The backend publishes status changes through the event manager, and the frontend updates its UI accordingly.

The frontend also handles the `no_answer` event:

- Displays a **Candidate Didn't Answer** message.
- Closes the SSE connection after receiving the terminal status.
- Provides a Try Again option to reset the interface and initiate another interview.

## 5. Docker Setup

`compose.yaml` (project root) runs all three services via `env_file`:

```yaml
services:
  frontend:
    build: frontend/
    image: telephony-frontend
    ports:
      - "5173:5173"
    env_file:
      - .env

  agent:
    build: my-agent/
    image: telephony-agent
    env_file:
      - .env

  backend:
    build: backend/
    image: telephony-backend
    ports:
      - "8080:8080"
    env_file:
      - .env
```

- **Dockerfile** — defines how the image is built. No secrets here.
- **compose.yaml** — defines how the containers run and injects `.env` variables.
- **Frontend** — runs the Vite development server, exposed on port `5173`.
- **Backend** — exposes the FastAPI application on port `8080`.
- **Agent** — connects to LiveKit Cloud and handles voice interactions.

Compose environment variables override `ENV` in the image, so never bake secrets into Dockerfiles using `ENV KEY=value`.

For the frontend development Dockerfile, the Vite server must listen on `0.0.0.0` to be accessible outside the container.

**Commands:**
```bash
docker compose up               # start
docker compose up -d            # detached
docker compose logs -f agent    # logs
docker compose logs -f backend  # backend logs
docker compose logs -f frontend # frontend logs
docker compose down             # stop

docker compose exec agent env
docker compose exec backend env
docker compose exec frontend printenv VITE_API_URL
```

To rebuild and recreate containers after configuration or dependency changes:

```bash
docker compose up -d --build
```

## 6. Project Structure

```
telephony-project/
├── frontend/        # React + Vite frontend
│   ├── src/
│   ├── Dockerfile
│   ├── package.json
│   └── package-lock.json
├── backend/         # FastAPI API, DB, auth, LiveKit API calls
│   ├── alembic/
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── uv.lock
├── my-agent/        # LiveKit voice agent (STT/LLM/TTS)
│   └── ...
├── .env
├── compose.yaml
└── README.md
```

`compose.yaml` sits at the project root because it builds and runs all three services together.

## 7. Troubleshooting

**401 Unauthorized / SIP auth failure**

Check that LiveKit outbound trunk credentials exactly match the Twilio Credential List, and that the list is attached under Twilio's Termination → Authentication.

**Call doesn't connect** — verify:
1. Phone number is associated with the Twilio SIP trunk
2. LiveKit trunk uses the correct Twilio termination hostname
3. Caller ID number is correct
4. SIP credentials match
5. Destination number is in E.164 format (`+919876543210`, not `9876543210`)

**Agent starts but API keys missing**

Check that your `compose.yaml` contains:

```yaml
env_file:
  - .env
```

Then recreate the container:

```bash
docker compose down
docker compose up --build
```

Remember that changing `.env` does not modify an already-running container's environment; recreate the container to ensure the new values are loaded.

**Frontend cannot connect to backend**

Check that the root `.env` contains:

```env
VITE_API_URL=http://localhost:8080
```

Also verify that the frontend service has `env_file` configured in `compose.yaml`.

Recreate the frontend container after changing environment variables:

```bash
docker compose up -d --build frontend
```

For the development Dockerfile, Vite must run with:

```bash
npm run dev -- --host 0.0.0.0
```

**`.env` works locally but not in Docker**

Local applications can load their own `.env` files, but Docker containers need environment variables passed through Compose's `env_file` or `environment` configuration.

## 8. Security Notes

- Never commit `.env`.
- Never hardcode secrets in code or `ENV` instructions in the Dockerfile.
- For production, prefer a dedicated secrets manager over `.env` files (Docker also recommends Docker secrets over env vars for sensitive data).
- Remember that Vite exposes variables prefixed with `VITE_` to frontend client-side code. Never put secrets in these variables.

## 9. Running in Development

For active development, running each service directly (without Docker) is faster — you get instant reload and easier debugging, at the cost of manually managing three terminals and local environment variables.

### Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

The Vite development server starts locally. The frontend uses `VITE_API_URL` to communicate with the backend.

### Backend (FastAPI)

```bash
cd backend
uv sync                        # install deps
uv run fastapi dev app/main.py
# or
uv run uvicorn app.main:app --reload --port 8080
```

Either command starts the backend with auto-reload enabled. Make sure `backend/.env` is present — locally, environment variables are loaded via `python-dotenv` (or Pydantic's `Settings`) instead of Docker's `env_file`.

### Agent (LiveKit)

```bash
cd my-agent
uv sync
uv run python -m src.agent dev
```
The LiveKit Agents CLI's `dev` mode enables hot-reload and connects to your LiveKit Cloud project using the credentials in `my-agent/.env`.

> **Note:** The agent is run as a module (`python -m src.agent`) rather than as a script (`python src/agent.py`). This ensures Python resolves `src` as a package, so internal imports (e.g. `from src.something import ...`) work correctly — running it as a plain script would break those imports since `src` wouldn't be on the import path the same way.


### Notes

- Local runs use their own `.env` files (`frontend/.env`, `backend/.env`, `my-agent/.env`) — not the root `.env` used by Compose. Keep them in sync manually, or symlink if preferred.
- Postgres: point `DATABASE_URL` at a reachable dev database (a local Postgres instance or the same Neon instance used in Docker).
- For the frontend, configure `VITE_API_URL` in `frontend/.env`.
- Docker Compose runs all three services together, while local development allows you to work on individual services independently.

### When to use which

| | Docker Compose | Local dev |
|---|---|---|
| Speed of iteration | Slower (rebuild on change) | Fast (hot reload) |
| Matches production | Yes (containerized environment) | Approximate |
| Good for | Final testing, full-stack runs | Day-to-day coding, debugging |


## Useful Docs

- SIP trunk setup: https://docs.livekit.io/telephony/start/sip-trunk-setup/
- LiveKit + Twilio: https://docs.livekit.io/telephony/start/providers/twilio/
- Outbound SIP trunk: https://docs.livekit.io/telephony/making-calls/outbound-trunk/
- Outbound calls: https://docs.livekit.io/telephony/making-calls/outbound-calls/
- Docker Compose env vars: https://docs.docker.com/compose/how-tos/environment-variables/set-environment-variables/