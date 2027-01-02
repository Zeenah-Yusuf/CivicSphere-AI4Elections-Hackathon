from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str
    ADMIN_KEY: str = ""
    HASH_KEY: str = ""  # secret for keyed hashes and delete codes; set once, never change
    YARNGPT_API_KEY: str = ""
    STT_ENGINE: str = "yarngpt" # options: "yarngpt" or "naijavox"
    CORS_ORIGINS: str = "*"
    RATE_LIMIT_PER_MIN: int = 120

    MODEL_NAME: str = "BAAI/bge-m3"
    SIM_THRESHOLD: float = 0.70
    MIN_MARGIN: float = 0.03
    USE_SCOPE_GUARD: bool = False
    SCOPE_THRESHOLD: float = 0.35

    CLAIM_SIM_THRESHOLD: float = 0.80
    K_ANON: int = 5
    PRELOAD_MODELS: bool = True
    ALLOW_DRAFT_TRANSLATIONS: bool = True

    STT_ENABLED: bool = False
    STT_MODEL: str = "Axiveri/NaijaVox-2.0"
    STT_FALLBACK: str = "naijavox"  # second engine, or "" for none
    LOCAL_STT_DIR: str = "models/naijavox-ct2"
    LOCAL_STT_PRELOAD: bool = True
    AUDIO_DIR: str = "static/audio"
    AUTO_LANGUAGE: bool = True  # answer in the language the person used
    # A question with report words ("queue", "vote buying") normally goes to the Report screen. If it strongly
    # matches one of these rule answers instead, the answer is shown, with the Report button still offered.
    REPORT_OVERRIDE_TOPICS: str = "CS-113,CS-114,CS-116,CS-117"
    REPORT_OVERRIDE_SCORE: float = 0.80
    # "Look up the law": sections of the Electoral Act shown word for word. Below this score nothing is shown.
    LAW_MIN_SCORE: float = 0.50
    LAW_MAX_RESULTS: int = 3
    LAW_PDF_URL: str = "/downloads/Electoral-Act-2026.pdf"
    # Translate-first matching (Azure AI Translator). Off until approved and tested; see translate_service.py
    TRANSLATE_ENABLED: bool = False
    TRANSLATE_LANGS: str = "ha,yo,ig"
    TRANSLATE_TIMEOUT_S: float = 3.0
    AZURE_TRANSLATOR_KEY: str = ""
    AZURE_TRANSLATOR_REGION: str = ""  # e.g. southafricanorth; leave empty for a global resource
    AZURE_TRANSLATOR_ENDPOINT: str = "https://api.cognitive.microsofttranslator.com"
    CLUSTER_MIN: int = 3
    CLUSTER_WINDOW_HOURS: int = 2
    EVIDENCE_DIR: str = "private/evidence"  # never served publicly
    MAX_PHOTO_BYTES: int = 6_000_000
    MAX_PHOTOS_PER_ITEM: int = 3
    MAX_AUDIO_BYTES: int = 2_000_000

    @property
    def async_database_url(self) -> str:
        u = urlsplit(self.DATABASE_URL)
        q = [(k, v) for k, v in parse_qsl(u.query) if k not in {"sslmode", "channel_binding", "ssl"}]
        return urlunsplit(("postgresql+asyncpg", u.netloc, u.path, urlencode(q), ""))

    @property
    def connect_args(self) -> dict:
        return {"ssl": True}


settings = Settings()
