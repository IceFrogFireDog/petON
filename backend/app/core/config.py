from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Pet Medi Healthcare"
    app_version: str = "1.0.0"

    # .env 미설정 시의 fallback. 실제 비밀번호는 backend/.env 에서 주입한다.
    database_url: str = "mysql+pymysql://root:YOUR_DB_PASSWORD@127.0.0.1:3306/petcare"

    secret_key: str = "change_this_secret_key_in_env"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    upload_dir: str = "app/uploads"

    # 네이버 검색 API (병원 자동 분석)
    naver_client_id: str = ""
    naver_client_secret: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
