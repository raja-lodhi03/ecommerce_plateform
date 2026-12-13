from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "E-commerce Platform"
    db_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    frontend_url: str = "http://localhost:5173"

    # Email (Zoho SMTP). Leave SMTP_USER empty in development to print emails in the console.
    smtp_host: str = "smtp.zoho.in"
    smtp_port: int = 465
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from_name: str = "E-commerce Platform"

    # OTP rules from the requirements
    otp_expiry_minutes: int = 5
    otp_max_attempts: int = 3
    otp_resend_seconds: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()