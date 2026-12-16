import os
from dotenv import load_dotenv

load_dotenv()


class Config:

    # Flask oturum güvenliği
    SECRET_KEY = os.environ["SECRET_KEY"]

    # CSRF güvenlik ayarları
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    WTF_CSRF_HEADERS = ["X-CSRFToken"]

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Uygulama çalışma ortamı
    APP_ENV = os.getenv("APP_ENV", "development")

    # Debug modu
    DEBUG = (
        APP_ENV == "development"
        and os.getenv("FLASK_DEBUG", "0") == "1"
    )

    # Canlı ortamda güvenli oturum çerezi
    SESSION_COOKIE_SECURE = APP_ENV == "production"

    PERMANENT_SESSION_LIFETIME = 3600

    # MSSQL bağlantı ayarları
    DB_SERVER = os.getenv("DB_SERVER")
    DB_PORT = os.getenv("DB_PORT", "1434")
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_DRIVER = os.getenv("DB_DRIVER")