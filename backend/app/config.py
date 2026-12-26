from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Postgres — asyncpg driver, since the whole backend is async end to end
    database_url: str

    # LiveKit server credentials (same project your agent worker connects to)
    livekit_url: str  # e.g. wss://your-project.livekit.cloud
    livekit_api_key: str
    livekit_api_secret: str

    # From `LiveKit SIP outbound list` — the trunk that points at your Twilio SIP trunk
    sip_outbound_trunk_id: str

    # The agent_name you set on @server.rtc_session(agent_name="agent-name")
    agent_name: str

    # Allowed frontend origins for cross-origin requests to the backend
    cors_origins: list[str]


settings = Settings()
