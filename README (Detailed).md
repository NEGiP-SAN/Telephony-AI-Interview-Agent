# LiveKit AI Telephony Agent

An AI-powered telephone interview agent built with **LiveKit Agents** and **Twilio SIP**.

The agent can make a phone call using a Twilio phone number, connect the caller to a LiveKit room, and allow the AI agent to interact with the caller using speech-to-text, an LLM, and text-to-speech.

---

## Architecture

```text
                    ┌──────────────────┐
                    │   Twilio Number  │
                    └────────┬─────────┘
                             │ PSTN
                             ▼
                    ┌──────────────────┐
                    │  Twilio SIP      │
                    │  Trunk           │
                    └────────┬─────────┘
                             │ SIP
                             ▼
                    ┌──────────────────┐
                    │  LiveKit SIP     │
                    │  Outbound Trunk  │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │   LiveKit Room   │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │  LiveKit Agent   │
                    │ STT → LLM → TTS  │
                    └──────────────────┘
```

LiveKit uses SIP trunks to connect traditional telephone networks with LiveKit rooms and agents.

---

# 1. Requirements

Before running the project, you need:

* Docker
* A LiveKit Cloud project
* A Twilio account
* A Twilio phone number capable of voice calls
* A configured Twilio Elastic SIP Trunk
* API credentials for LiveKit
* Credentials for your STT, LLM and TTS providers

---

# 2. Environment Variables

Create a `.env` file in the project root.

```env
# LiveKit
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

# Twilio SIP
SIP_OUTBOUND_TRUNK_ID=your_sip_outbound_trunk_id

# AI providers
DEEPGRAM_API_KEY=your_deepgram_api_key
SARVAM_API_KEY=your_sarvam_api_key
GROQ_API_KEY=your_groq_api_key

# NEON_URL (for data persistency)
DATABASE_URL=postgresql+psycopg://user:password@host/database

FRONTEND_URL=your_frontend_url

AGENT_NAME=my-agent
```


---

# 3. Connecting Twilio to LiveKit

The connection consists of two parts:

```text
Twilio Elastic SIP Trunk
            │
            ▼
LiveKit Outbound SIP Trunk
```

The Twilio trunk handles the connection to the telephone network, while the LiveKit outbound trunk tells LiveKit how to send calls through Twilio.

---

## Step 1 — Create a Twilio Account

Create/sign into your Twilio account and purchase a phone number.

The phone number will eventually be associated with the Twilio SIP trunk.

---

## Step 2 — Create a Twilio Elastic SIP Trunk

In the Twilio Console:

```text
Explore Products
  → Elastic SIP Trunking
    → Manage
      → Trunks
        → Create new SIP trunk
```

Give the trunk a name, for example:

```text
livekit-outbound
```

Twilio's Elastic SIP Trunking is the recommended approach when using LiveKit for full SIP functionality, including outbound calls.

---

# 4. Configure Twilio Termination

For outbound calls, LiveKit needs to send SIP traffic to Twilio.

Open the Twilio trunk and go to:

```text
Termination
```

There, you will be asked to provide a Trunk Name. For example:

```text
your-trunk.pstn.twilio.com
```

Choose a unique name and write it down, because Twilio uses this name to generate the SIP hostname for your trunk.

---

# 5. Create Twilio SIP Credentials

Twilio needs to authenticate LiveKit when LiveKit sends calls to the Twilio SIP trunk.

In Twilio:

```text
Voice
  → Credential Lists
    → Create new Credential List
```

For example:

```text
Username: livekit
Password: <strong-password>
```

Save these credentials.

Then open:

```text
Elastic SIP Trunking
  → Your Trunk
  → Termination
  → Authentication
  → Credential Lists
```

Select the credential list you just created.

The username and password here must match the credentials configured on the LiveKit outbound SIP trunk.


---

# 6. Associate the Twilio Phone Number

Your Twilio phone number must be associated with the SIP trunk.

In Twilio:

```text
Elastic SIP Trunking
  → Your Trunk
  → Numbers
```

Add your purchased Twilio phone number.

For example:

```text
+1XXXXXXXXXX
```

This number becomes the caller ID used when LiveKit places the outbound call.

---

# 7. Create the LiveKit Outbound SIP Trunk

LiveKit needs its own **outbound SIP trunk configuration** to make outbound phone calls through Twilio.

At this point, you should already have:

-   A LiveKit project
-   A Twilio account
-   A Twilio Elastic SIP Trunk
-   A Twilio phone number associated with the trunk
-   A Twilio Termination SIP URI
-   A Twilio SIP Credential List

The purpose of this step is to connect the Twilio SIP trunk to LiveKit.

------------------------------------------------------------------------


LiveKit needs its own **outbound SIP trunk configuration** to send outbound calls through Twilio.

This can be created directly from **LiveKit Cloud**. The CLI is not required.

## 7.1 Open LiveKit SIP Settings

Open your LiveKit Cloud project.

Go to:

```text
Telephony
    → SIP trunks
```

Click:

```text
Create new trunk
```

Select:

```text
Outbound
```

LiveKit provides a form and a JSON editor for configuring the trunk.

## 7.2 Configure the Outbound Trunk

Fill the form in the JSON Editor :

```json
{
  "name": "your-trunk",
  "address": "your-address.pstn.twilio.com",
  "transport": "SIP_TRANSPORT_TLS",
  "numbers": [
    "+919876543210"
  ],
  "authUsername": "your_username",
  "authPassword": "your-sip-password"
}
```

---

## 7.3 Create the Trunk

After entering the configuration, click:

```text
Create
```

LiveKit will create the outbound SIP trunk.

The new trunk should appear under:

```text
Telephony
    → SIP trunks
    → Outbound
```

# 7.4 Save the LiveKit Outbound Trunk ID

Open the newly created outbound trunk.

Copy its **Trunk ID**.

It will look similar to:

```text
ST_xxxxxxxxxxxxxxxxx
```

Add it to `.env`:

```env
SIP_OUTBOUND_TRUNK_ID=ST_xxxxxxxxxxxxxxxxx
```

This ID is used by the backend when creating an outbound SIP participant.

You only need to create the trunk once. The application can reuse the same trunk for future calls.

---

# 8. Making an Outbound Call

Your backend will request LiveKit to create an SIP participant.

Conceptually:

```text
Backend (LiveKit API)
  │
  │ Create SIP Participant
  ▼
LiveKit
  │
  │ SIP INVITE
  ▼
Twilio
  │
  │ PSTN
  ▼
Phone Number
```

For example, the application can use:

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

The exact API call depends on the LiveKit SDK/version being used.

LiveKit's SIP participant API is responsible for creating the phone participant in the LiveKit room.


---

# 9. Accessing Environment Variables in Docker Compose

Using .env with Docker Compose

This project uses `env_file` to provide the environment variables to the containers.

The `compose.yaml` looks like:

```yaml
services:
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

The important part is:

```yaml
env_file:
    - .env
```

This tells Docker Compose to:

1. Read the variables from `.env`.
2. Start the container.
3. Put those variables into the container's environment.

Therefore, both the `agent` and `backend` containers can access the variables defined in `.env`.

Visually:

```text
                         .env
                           │
                           │
                      env_file: .env
                           │
                           ▼
                      Docker Compose
                      /            \
                     /              \
                    ▼                ▼
            Agent container    Backend container
                    │                │
                    │                │
                    ▼                ▼
              Environment        Environment
               variables          variables
                    │                │
                    ▼                ▼
                Python code      Python code
```

---

# 10. Dockerfile vs Compose Environment Variables

A common point of confusion is the difference between the `Dockerfile` and `compose.yaml`.

### Dockerfile

The Dockerfile describes how to **build the image**.

Example:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

CMD ["python", "agent.py"]
```

It doesn't need to contain your API keys.

### compose.yaml

Compose describes how to **run the container**.

```yaml
services:
  agent:
    build: .
    env_file:
      - .env
```

This is where the `.env` variables are injected into the running container.

Therefore, avoid doing this:

```dockerfile
ENV OPENAI_API_KEY=actual-secret-key
```

Secrets should not be baked into the Docker image.

Docker also documents that Compose environment configuration takes precedence over values defined with `ENV` in the image.

---

# 11. Running the Agent with Docker

Start the agent:

```bash
docker compose up
```

Or run it in detached mode:

```bash
docker compose up -d
```

View logs:

```bash
docker compose logs -f agent
```

Stop the agent:

```bash
docker compose down
```

---

# 12. Testing Environment Variables

You can verify that the variables reached the container without printing the actual secret values.

For example:

```bash
docker compose exec agent env
```

Or test a specific variable:

```bash
docker compose exec agent printenv LIVEKIT_URL
```

Avoid doing this with secrets such as:

```bash
docker compose exec agent printenv OPENAI_API_KEY
```

because it exposes the secret in your terminal.

---

# 13. Running in Development

For active development, running each service directly (without Docker) is faster — you get instant reload and easier debugging, at the cost of manually managing two terminals and local env vars.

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

- Local runs use their **own** `.env` files (`backend/.env`, `my-agent/.env`) — not the root `.env` used by Compose. Keep them in sync manually, or symlink if preferred.
- Postgres: point `DATABASE_URL` at a reachable dev database (a local Postgres instance or the same Neon instance used in Docker).
- Docker Compose is still the source of truth for how the two services run together in production — use local dev mode primarily for fast iteration on one service at a time.

### When to use which

| | Docker Compose | Local dev |
|---|---|---|
| Speed of iteration | Slower (rebuild on change) | Fast (hot reload) |
| Matches production | Yes | Approximate |
| Good for | Final testing, full-stack runs | Day-to-day coding, debugging |

---

# 14. Project Structure

This project consists of two main services:

* **Backend** — Handles the API, database, authentication/business logic, LiveKit API operations, etc.
* **Agent** — Contains the LiveKit AI voice agent.

Docker Compose runs these services together.

The project structure is:

```text
telephony-project/
│
├── backend/
│   │
│   ├── app/
│   │   └── ...
│   │
│   └── ...
│
├── my-agent/
│   └── ...
|
├── .env
├── .gitignore
├── compose.yaml
└── README.md
```

---

## `backend/`

The `backend/` directory contains the backend application.

```text
backend/
│
├── alembic/
│   └── ...
│
├── app/
│   └── ...
│
├── .dockerignore
├── .env
├── alembic.ini
├── Dockerfile
├── pyproject.toml
└── uv.lock
```

### `app/`

Contains the backend application's source code.

```text
app/
├── __init__.py
├── config.py
├── database.py
├── helper.py
├── main.py
├── models.py
├── schemas.py
└── services/
```

## `my-agent/`

The `my-agent/` directory contains the LiveKit AI agent.

This service is responsible for the voice interaction with the caller.

It contains the agent code and its own dependencies/configuration.

---

## Root `compose.yaml`

The `compose.yaml` file is located at the project root because it is responsible for running **both services together**.

For example:

```yaml
services:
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

Here:

```yaml
build: my-agent/
```

tells Docker Compose to build the agent using the Dockerfile inside `my-agent/`.

Similarly:

```yaml
build: backend/
```

tells Docker Compose to build the backend using the Dockerfile inside `backend/`.

Therefore, the root `compose.yaml` acts as the entry point for running the entire project.

---

## Root `.env`

The `.env` file at the project root contains the environment variables used by the Docker Compose services.

For example:

```env
LIVEKIT_URL=...
LIVEKIT_API_KEY=...
LIVEKIT_API_SECRET=...

DEEPGRAM_API_KEY=...
SARVAM_API_KEY=...
GROQ_API_KEY=...

DATABASE_URL=...
SIP_OUTBOUND_TRUNK_ID=...
AGENT_NAME=...
FRONTEND_URL=...
```

Docker Compose passes these variables to the services through:

```yaml
env_file:
    - .env
```

Both the `agent` and `backend` services can therefore access the required variables.

---

## Overall Architecture

The important part of the structure is:

```text
telephony-project/
│
├── backend/          ← Backend service
│   └── ...
│
├── my-agent/         ← LiveKit Agent service
│   └── ...
│
├── compose.yaml      ← Runs both services
│
├── .env              ← Environment variables
│
└── README.md         ← Project documentation
```

When you run:

```bash
docker compose up
```

Docker Compose reads the root `compose.yaml` and starts both:

```text
                compose.yaml
                     │
             ┌───────┴───────┐
             ▼               ▼
        agent service    backend service
             │               │
       my-agent/          backend/
             │               │
             ▼               ▼
      Agent container   Backend container
```

This is why `compose.yaml` is located at the **root of the project** rather than inside `backend/` or `my-agent/`.

---

# 15. Troubleshooting

## `401 Unauthorized` / SIP authentication failure

Check your LIVEKIT Outboud Trunk Credentials and make sure they exactly match the credentials in the Twilio Credential List.

Also verify that the credential list is attached to the Twilio trunk's **Termination → Authentication** settings.

---

## Call does not connect

Check:

1. The Twilio phone number is associated with the SIP trunk.
2. The LiveKit outbound trunk uses the correct Twilio termination hostname.
3. The LiveKit outbound trunk contains the correct caller ID number.
4. The SIP authentication credentials are correct.
5. The destination phone number is in the correct E.164 format.

Example:

```text
+919876543210
```

instead of:

```text
9876543210
```

---

## Agent starts but API keys are missing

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

---

## `.env` works locally but not in Docker

This usually means the variables exist on your host but were never passed into the container.

Local Python:

```text
.env
 ↓
Python
```

Docker:

```text
.env
 ↓
Docker Compose
 ↓
Container environment
 ↓
Python
```

Make sure `env_file` or an equivalent Compose `environment` configuration is being used.

---

# 16. Security Notes

Never commit:

```text
.env
```

or hard-code:

```python
OPENAI_API_KEY = "sk-..."
```

or:

```dockerfile
ENV OPENAI_API_KEY="sk-..."
```

Use environment variables instead.

For production deployments, consider using a dedicated secrets-management solution rather than storing sensitive credentials directly in environment files. Docker also recommends using secrets rather than environment variables for sensitive information where appropriate.

---

# 17. Complete Flow

Once everything is configured, the complete flow is:

```text
1. User starts Docker Compose
                │
                ▼
2. Docker builds/starts the LiveKit Agent and the Backend
                │
                ▼
3. Docker Compose loads .env
                │
                ▼
4. Environment variables become available
   inside the agent container
                │
                ▼
5. Agent connects to LiveKit Cloud
                │
                ▼
6. Backend requests an outbound SIP participant
                │
                ▼
7. LiveKit uses the configured outbound SIP trunk
                │
                ▼
8. LiveKit sends SIP traffic to Twilio
                │
                ▼
9. Twilio routes the call through the PSTN
                │
                ▼
10. Candidate answers the phone
                │
                ▼
11. Candidate joins the LiveKit room through SIP
                │
                ▼
12. LiveKit Agent handles the conversation
                │
                ├── Speech → STT
                ├── Text → LLM
                └── Response → TTS
```

---

## Useful Documentation

* LiveKit SIP trunk setup: https://docs.livekit.io/telephony/start/sip-trunk-setup/
* LiveKit + Twilio setup: https://docs.livekit.io/telephony/start/providers/twilio/
* LiveKit outbound SIP trunk: https://docs.livekit.io/telephony/making-calls/outbound-trunk/
* LiveKit outbound calls: https://docs.livekit.io/telephony/making-calls/outbound-calls/
* Docker Compose environment variables: https://docs.docker.com/compose/how-tos/environment-variables/set-environment-variables/
