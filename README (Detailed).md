# LiveKit AI Telephony Interview System

An AI-powered telephone interview application built with **React, FastAPI, LiveKit Agents, Twilio SIP, and PostgreSQL**.

The application allows users to initiate candidate interviews through a web interface. The backend handles interview management and outbound calls, while a LiveKit AI agent conducts voice-based conversations with candidates using speech-to-text (STT), an LLM, and text-to-speech (TTS).

The application also uses **Server-Sent Events (SSE)** to deliver real-time interview status updates to the React frontend without continuous API polling.

---

## Architecture

The application consists of three main components:

- **Frontend (React):** Provides the interface to initiate interviews and monitor their status.
- **Backend (FastAPI):** Manages interview records, database operations, LiveKit API requests, and real-time event delivery.
- **AI Agent (LiveKit Agents):** Handles outbound calls and conducts voice-based interviews.

### Overall Architecture

```text
                     React Frontend
                           |
                           | REST API
                           |
                     FastAPI Backend
                      /          \
                     /            \
              PostgreSQL       LiveKit API
                                   |
                             Outbound SIP
                                   |
                                 Twilio
                                   |
                            Candidate Phone
                                   |
                              LiveKit Room
                                   |
                              AI Agent
                                   |
                            STT → LLM → TTS
```

### Real-Time Communication (SSE)

The backend uses Server-Sent Events to send interview status updates to the frontend.

```text
                 AI Agent
                    |
                    | Interview Status Update
                    v
             FastAPI Backend
                    |
                    | Update Interview Status
                    v
               PostgreSQL

             FastAPI Backend
                    |
                    | Publish Event
                    v
          Interview Event Manager
                    |
                    | asyncio.Queue
                    v
              SSE Endpoint
                    |
                    | EventSource
                    v
              React Frontend
                    |
                    v
                Update UI
```

LiveKit uses SIP trunks to connect traditional telephone networks with LiveKit rooms and agents.

---



# 1. Requirements

Before running the project, you need:

* Docker
* Node.js and npm
* A LiveKit Cloud project
* A Twilio account
* A Twilio phone number capable of voice calls
* A configured Twilio Elastic SIP Trunk
* API credentials for LiveKit
* Credentials for your STT, LLM and TTS providers
* A PostgreSQL database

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

# AI Providers
DEEPGRAM_API_KEY=your_deepgram_api_key
SARVAM_API_KEY=your_sarvam_api_key
GROQ_API_KEY=your_groq_api_key

# Database (Neon PostgreSQL)
DATABASE_URL=postgresql+psycopg://user:password@host/database

# Frontend
VITE_API_URL=http://localhost:8080

# LiveKit Agent
AGENT_NAME=my-agent
BACKEND_URL=your_backend_url
```

The root `.env` file supplies environment variables to all three services through Docker Compose:

- **Backend:** FastAPI application
- **Agent:** LiveKit AI telephony agent
- **Frontend:** React application (Vite)

For local development outside Docker Compose, you can maintain separate environment files for each service:

- `backend/.env`
- `my-agent/.env`
- `frontend/.env`

>**Note:** `VITE_API_URL` is exposed to the frontend during the Vite build process. Make sure its value is appropriate for the environment. For example, use `http://localhost:8080` for local browser access rather than the Docker service hostname `http://backend:8080`.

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

## Step 1 — Create a Twilio Account

Create or sign in to your Twilio account and purchase a phone number.

The phone number will eventually be associated with the Twilio SIP trunk.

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

Twilio's Elastic SIP Trunking provides the SIP connection required to route outbound calls through Twilio.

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

Fill the form in the JSON Editor:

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

## 7.4 Save the LiveKit Outbound Trunk ID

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

The backend requests LiveKit to create a SIP participant.

Conceptually:

```text
Backend (LiveKit API)
        |
        | Create SIP Participant
        v
     LiveKit
        |
        | SIP INVITE
        v
      Twilio
        |
        | PSTN
        v
   Candidate Phone
```

For example, the application uses:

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

The exact API call depends on the LiveKit SDK version being used.

LiveKit's SIP participant API is responsible for creating the phone participant in the LiveKit room.

Once the candidate answers, the candidate joins the LiveKit room through SIP, allowing the AI agent to interact with them.

---

# 9. Interview Management and Real-Time Status Updates

The application provides an interface to initiate and monitor telephone interviews.

The interview lifecycle is managed by the FastAPI backend, while the React frontend displays the current status.

## 9.1 Interview Workflow

The complete interview workflow is:

```text
1. User enters candidate details
              |
              v
2. React sends an API request
              |
              v
3. FastAPI creates an interview record
              |
              v
4. Backend requests LiveKit to initiate a call
              |
              v
5. LiveKit sends the call through Twilio
              |
              v
6. Candidate answers the phone
              |
              v
7. Candidate joins the LiveKit room
              |
              v
8. AI Agent joins and starts the conversation
              |
              v
9. Agent conducts the interview
              |
              v
10. Interview status is updated
              |
              v
11. React receives real-time status updates
```

## 9.2 Interview Status Management

Each interview has a status representing its current lifecycle.

The backend manages the interview status using the following states:

| Status | Description |
|---|---|
| `PENDING` | Interview created but not yet initiated |
| `DIALING` | Outbound call is being initiated |
| `IN_PROGRESS` | Interview is in progress |
| `COMPLETED` | Interview has finished |
| `FAILED` | Interview failed |
| `NO_ANSWER` | Candidate did not answer |

The status is stored in PostgreSQL so that interview information remains available independently of the frontend connection.

## 9.3 Server-Sent Events (SSE)

The application uses **Server-Sent Events (SSE)** to deliver interview status updates from the backend to the React frontend.

Instead of continuously sending API requests to check whether the interview status has changed, the frontend establishes a persistent HTTP connection with the backend.

The backend sends events whenever a new interview status is published.

### Backend — Interview Event Manager

The backend maintains an `InterviewEventManager` responsible for managing SSE subscribers.

It uses:

- `asyncio.Queue` to deliver events to individual subscribers.
- `defaultdict(set)` to maintain subscribers for each interview.
- `latest_events` to store the most recently published event for each interview.

When a new event is published:

1. The latest event is stored.
2. The event is broadcast to all subscribers of that interview.
3. Each subscriber receives the event through its queue.

An event contains information such as:

```json
{
  "interview_id": "your-interview-uuid",
  "status": "completed"
}
```

### Backend — SSE Endpoint

The backend exposes an SSE endpoint for individual interviews.

```text
GET /interviews/{interview_id}/events
```

When the frontend connects:

1. The backend subscribes the client to the interview's event manager.
2. If a previous event exists, the latest status is sent immediately.
3. The endpoint waits for new events from the subscriber's queue.
4. Events are streamed using `StreamingResponse`.
5. Keep-alive messages are sent periodically to maintain the connection.
6. When the client disconnects, the subscriber is removed.

The response uses:

```text
Content-Type: text/event-stream
```

### Frontend — EventSource

React uses the browser's native `EventSource` API to establish the connection.

```javascript
const eventSource = new EventSource(
    `${API_URL}/interviews/${interviewId}/events`
);

eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data);

    console.log("Interview status:", data.status);
};
```

The received status is used to update the React component's state and display the appropriate interview status.

For example:

- `dialing` updates the interface to the calling state.
- `no_answer` displays a candidate didn't answer message
- `in_progress` keeps the interview in the calling/active state.
- `completed` updates the interface to completed and closes the connection.
- `failed` displays an error state and closes the connection.

The frontend also handles connection cleanup when the component is unmounted or the interview reaches a terminal state.

### Why SSE?

SSE is suitable for this feature because interview status updates only need to travel from the backend to the frontend.

Unlike WebSockets, SSE provides one-way communication over HTTP and is supported natively by browsers through `EventSource`.

It also supports automatic reconnection when a connection is interrupted.

**Note:** The current event manager uses in-memory storage. Events are not persisted in the event manager across backend restarts, and this implementation is intended for a single backend process. PostgreSQL remains the persistent source of interview status. A distributed deployment would require shared event infrastructure such as Redis.

---

# 10. Accessing Environment Variables in Docker Compose

This project uses two different approaches to provide environment variables to Docker services:

- **Backend and Agent:** Use `env_file` to inject environment variables into the running containers.
- **Frontend:** Uses Docker build arguments (`args`) to provide `VITE_API_URL` during the Vite production build.

The root `.env` file contains the environment variables used by Docker Compose.

### Updated compose.yaml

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

    frontend:
        build:
            context: frontend/
            args:
                VITE_API_URL: ${VITE_API_URL}
        image: telephony-frontend
        ports:
            - "5173:80"
        depends_on:
            - backend
```

### Backend and Agent

The `env_file` configuration tells Docker Compose to read the variables from the root `.env` file and inject them into the respective containers.

For example:

```yaml
agent:
    env_file:
        - .env
```

The agent can then access these variables through Python:

```python
import os

livekit_url = os.getenv("LIVEKIT_URL")
```

The same approach applies to the backend.

### Frontend

The frontend uses a different approach because Vite replaces `import.meta.env` variables during the build process.

Instead of using `env_file`, we pass `VITE_API_URL` as a Docker build argument:

```yaml
frontend:
    build:
        context: frontend/
        args:
            VITE_API_URL: ${VITE_API_URL}
```

Docker Compose reads `VITE_API_URL` from the root `.env` file and passes it to the frontend Dockerfile as a build argument.

The Dockerfile makes `VITE_API_URL` available as an environment variable inside the builder stage. Vite accesses it through `import.meta.env.VITE_API_URL` when generating the production assets.

As a result, the API URL is embedded into the generated frontend JavaScript files.

**Important:** `VITE_API_URL` is only required during the build stage. It is not injected into the final Nginx container as a runtime environment variable.

> **Note:** Whenever you change `VITE_API_URL` in the root `.env` file, you must rebuild the frontend image for the change to take effect.

```bash
docker compose up --build frontend
```

This is necessary because changing `.env` alone does not update an already-built frontend. The previously generated static assets will still contain the old API URL.

---

# 11. Dockerfile vs Compose Environment Variables

A common point of confusion is the difference between the `Dockerfile` and `compose.yaml`.

### Dockerfile

The Dockerfile describes how to **build the image**.

For the frontend, we use a multi-stage Dockerfile:

```dockerfile
# BUILD STAGE
FROM node:22-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ARG VITE_API_URL
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build

# PRODUCTION STAGE
FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80
```

Here:

- `ARG VITE_API_URL` declares a build-time argument.
- `ENV VITE_API_URL=$VITE_API_URL` makes the argument available as an environment variable inside the build stage.
- `RUN npm run build` executes the Vite production build using that value.

The second stage uses Nginx to serve the generated static files. It does not need Node.js or the original build arguments.

### compose.yaml

Compose describes how to **build and run the containers**.

For the backend and agent, we use:

```yaml
env_file:
    - .env
```

This injects the environment variables into the running containers.

For the frontend, we use:

```yaml
build:
    context: frontend/
    args:
        VITE_API_URL: ${VITE_API_URL}
```

This passes `VITE_API_URL` to the Dockerfile during image building.

### Understanding the Difference

| Configuration | Purpose | When available |
|---|---|---|
| `ARG` | Defines a build-time argument | During image build |
| `ENV` | Defines an environment variable in an image stage | Build time or container runtime, depending on the stage |
| `env_file` | Injects variables into a container | Container runtime |
| `build.args` | Passes arguments to the Dockerfile | During image build |

>**Important:** Vite exposes frontend environment variables through `import.meta.env` and replaces them during the build. Therefore, passing `VITE_API_URL` through `env_file` to the final Nginx container would not automatically update the already-generated JavaScript files.

Also, never pass secret API keys as frontend build arguments. Variables prefixed with `VITE_` are exposed to browser users.

---

# 12. Running the Application with Docker

Start all three services (frontend, backend, and agent):

```bash
docker compose up
```

Or run them in detached mode:

```bash
docker compose up -d
```

Rebuild the images and start all services:

```bash
docker compose up --build
```

Access the application:

- **Frontend:** http://localhost:5173
- **Backend:** http://localhost:8080

View logs:

```bash
docker compose logs -f frontend

docker compose logs -f backend

docker compose logs -f agent
```

Stop all services:

```bash
docker compose down
```

---

# 13. Testing Environment Variables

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
docker compose exec agent printenv GROQ_API_KEY
```

because it exposes the secret in your terminal.

---

# 14. Running in Development

For active development, running each service directly (without Docker) is faster — you get instant reload and easier debugging, at the cost of manually managing separate terminals and local environment variables.

## Backend (FastAPI)

```bash
cd backend

uv sync

uv run fastapi dev app/main.py
```

Or:

```bash
uv run uvicorn app.main:app --reload --port 8080
```

Either command starts the backend with auto-reload enabled.

Make sure `backend/.env` is present. Locally, environment variables are loaded through the application's settings configuration rather than Docker's `env_file`.

The backend will be available at:

```text
http://localhost:8080
```

FastAPI documentation:

```text
http://localhost:8080/docs
```

## Agent (LiveKit)

```bash
cd my-agent

uv sync

uv run python -m src.agent dev
```

The LiveKit Agents CLI's `dev` mode enables hot-reload and connects to your LiveKit Cloud project using the credentials in `my-agent/.env`.

> **Note:** The agent is run as a module (`python -m src.agent`) rather than as a script (`python src/agent.py`). This ensures Python resolves `src` as a package, so internal imports (e.g. `from src.something import ...`) work correctly — running it as a plain script would break those imports since `src` wouldn't be on the import path the same way.

### Notes

- Local development uses separate `.env` files (`backend/.env`, `my-agent/.env`, and `frontend/.env`). Docker Compose uses the root `.env` file.
- PostgreSQL: Set `DATABASE_URL` to a reachable development database, such as a local PostgreSQL instance or your Neon database.
- Make sure the FastAPI CORS configuration allows the frontend development origin.
- The frontend, backend, and agent must all be running for the complete application workflow.
- Docker Compose starts all three services (frontend, backend, and agent) together. For local development, you can also run each service separately using its respective development commands.

## When to use which

| | Docker Compose | Local Development |
|---|---|---|
| Speed of iteration | Slower (rebuild on change) | Fast (hot reload) |
| Matches production | Closer to the containerized deployment setup | Approximate |
| Good for | Testing the complete application in a containerized environment | Day-to-day coding, debugging, and rapid iteration |

---

# 15. Project Structure

This project consists of three main components:

- **Frontend** — React application responsible for the interview interface and real-time status updates.
- **Backend** — Handles API requests, database operations, interview management, and LiveKit API calls.
- **Agent** — Contains the LiveKit AI voice agent responsible for interacting with candidates.

The project structure is:

```text
telephony-project/
│
├── backend/
│   ├── alembic/
│   │   └── ...
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── helper.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── services/
│   │       └── ...
│   │
│   ├── .dockerignore
│   ├── .env
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── uv.lock
│
├── frontend/
│   ├── src/
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── main.jsx
│   │   ├── ...
│   │
│   ├── public/
│   ├── .env
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   └── ...
│
├── my-agent/
│   ├── src/
│   │   └── ...
│   │
│   ├── .env
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── uv.lock
│
├── screenshots/
│   ├── dashboard.png
│   ├── calling.png
│   └── completed.png
│
├── .env
├── .gitignore
├── compose.yaml
└── README.md
```


## `backend/`

The `backend/` directory contains the FastAPI application.

It is responsible for:

- Creating and managing interview records.
- Managing interview status.
- Interacting with the PostgreSQL database.
- Initiating outbound calls using the LiveKit API.
- Providing REST API endpoints to the frontend.
- Publishing real-time interview events through SSE.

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

The `services/` directory contains application-level services, including the logic responsible for managing interview events and other operations.

## `frontend/`

The `frontend/` directory contains the React application.

It is responsible for:

- Providing the interview interface.
- Collecting candidate details.
- Sending requests to the backend to initiate interviews.
- Displaying interview status.
- Establishing SSE connections using `EventSource`.
- Updating the interface when new interview events are received.

## `my-agent/`

The `my-agent/` directory contains the LiveKit AI agent.

This service is responsible for:

- Connecting to LiveKit rooms.
- Handling candidate audio.
- Processing speech using STT.
- Generating responses using the LLM.
- Converting generated responses into speech using TTS.
- Communicating interview status changes to the backend.

## Root `compose.yaml`

The `compose.yaml` file is located at the project root because it is responsible for running **all three services (frontend, backend, and agent) together**.

It also handles environment variable configuration differently depending on the service.

- **Agent:** Receives environment variables through `env_file`.
- **Backend:** Receives environment variables through `env_file`.
- **Frontend:** Receives `VITE_API_URL` through a Docker build argument.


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

    frontend:
        build:
            context: frontend/
            args:
                VITE_API_URL: ${VITE_API_URL}
        image: telephony-frontend
        ports:
            - "5173:80"
        depends_on:
            - backend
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

For the frontend, we explicitly provide the build context and build arguments:

```yaml
build:
    context: frontend/
    args:
        VITE_API_URL: ${VITE_API_URL}
```

Docker Compose reads `VITE_API_URL` from the root `.env` file and passes it to the frontend Dockerfile.

The frontend Dockerfile uses this argument during the Vite production build.

Therefore, the root `compose.yaml` acts as the entry point for building and running the **entire application** using Docker Compose.


# 16. Troubleshooting

## `401 Unauthorized` / SIP Authentication Failure

Check your LiveKit outbound trunk credentials and make sure they exactly match the credentials in the Twilio Credential List.

Also verify that the credential list is attached to the Twilio trunk's **Termination → Authentication** settings.

---

## Call Does Not Connect

Check:

1. The Twilio phone number is associated with the SIP trunk.
2. The LiveKit outbound trunk uses the correct Twilio termination hostname.
3. The LiveKit outbound trunk contains the correct caller ID number.
4. The SIP authentication credentials are correct.

## Agent Starts but API Keys Are Missing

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

## `.env` Works Locally but Not in Docker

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

## Frontend Cannot Connect to Backend

Check:

1. The FastAPI backend is running.
2. The frontend API URL is correct.
3. The backend URL is reachable from the browser.
4. FastAPI CORS configuration allows the frontend origin.
5. The frontend environment variables are correctly configured.

Restart the frontend development server after changing its environment variables.

---

## Frontend Does Not Receive SSE Events

Check:

1. The interview ID is correct.
2. The SSE endpoint is reachable.
3. The browser successfully establishes the `EventSource` connection.
4. The backend receives the status update from the agent.
5. The event manager publishes the event for the correct interview ID.
6. The SSE endpoint is subscribed to that same interview ID.

Also check the browser's Network tab and inspect the SSE request.

---

## SSE Events Are Not Received After Backend Restart

The current event manager stores subscribers and the latest event in memory.

Restarting the backend clears this in-memory information.

The interview's persisted status remains in PostgreSQL, but previously stored in-memory events are not recovered automatically.

---

# 17. Security Notes

Never commit:

```text
.env
```

or hard-code:

```python
API_KEY = "actual-secret-key"
```

or:

```dockerfile
ENV API_KEY="actual-secret-key"
```

Use environment variables instead.

Additional considerations:

- Keep API credentials private.
- Configure CORS to allow only trusted frontend origins.
- Protect interview management endpoints with appropriate authentication and authorization.
- Validate candidate information before initiating calls.
- Use HTTPS in production.
- Use a dedicated secrets-management solution for production deployments.

---

# 18. Complete Application Flow

Once everything is configured, the complete application workflow is:

```text
1. User opens the React application
                 |
                 v
2. User enters candidate details
                 |
                 v
3. React sends a request to FastAPI
                 |
                 v
4. Backend creates an interview record
                 |
                 v
5. Backend requests an outbound SIP participant
                 |
                 v
6. LiveKit uses the configured outbound SIP trunk
                 |
                 v
7. LiveKit sends SIP traffic to Twilio
                 |
                 v
8. Twilio routes the call through the PSTN
                 |
                 v
9. Candidate answers the phone
                 |
                 v
10. Candidate joins the LiveKit room through SIP
                 |
                 v
11. LiveKit Agent handles the conversation
                 |
                 ├── Speech → STT
                 ├── Text → LLM
                 └── Response → TTS
                 |
                 v
12. Agent communicates interview status to backend
                 |
                 v
13. Backend updates the interview record
                 |
                 v
14. Backend publishes an SSE event
                 |
                 v
15. Event Manager broadcasts the event
                 |
                 v
16. SSE endpoint streams the event to React
                 |
                 v
17. React updates the interview interface
```


## Screenshots

### Application Interface

![Interview Dashboard](screenshots/dashboard.png)

### Outbound Calling

![Calling Interface](screenshots/calling.png)

### No Answer Interface

![Interview Completed](screenshots/no_answer.png)

### Completed Interface

![Interview Completed](screenshots/completed.png)

---

## Useful Documentation

* LiveKit Agents: https://docs.livekit.io/agents/
* LiveKit SIP trunk setup: https://docs.livekit.io/telephony/start/sip-trunk-setup/
* LiveKit + Twilio setup: https://docs.livekit.io/telephony/start/providers/twilio/
* LiveKit outbound SIP trunk: https://docs.livekit.io/telephony/making-calls/outbound-trunk/
* LiveKit outbound calls: https://docs.livekit.io/telephony/making-calls/outbound-calls/
* FastAPI: https://fastapi.tiangolo.com/
* React: https://react.dev/
* Server-Sent Events: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
* Docker Compose environment variables: https://docs.docker.com/compose/how-tos/environment-variables/set-environment-variables/

---

**Built with React, FastAPI, LiveKit Agents, Twilio SIP, and PostgreSQL.**