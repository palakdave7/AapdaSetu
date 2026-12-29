from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    database_url: str = "sqlite:///./aapdasetu.db"
    twilio_account_sid: str = ""
    twilio_api_key_sid: str = ""
    twilio_api_key_secret: str = ""
    twilio_auth_token: str = ""
    twilio_twiML_app_sid: str = ""
    public_base_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"
    jwt_secret: str = "local-development-secret-change-me"
    admin_email: str = "coordinator@example.test"
    admin_password: str = "change-me"
    demo_mode: bool = True
    enable_twilio: bool = False
    enable_sms: bool = False
    enable_gujarati: bool = False
    max_call_duration_seconds: int = 600
    max_daily_calls: int = 100

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
