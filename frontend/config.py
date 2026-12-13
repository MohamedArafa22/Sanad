"""Frontend configuration for Sanad."""
import os

API_BASE_URL = os.getenv("SANAD_API_URL", "http://127.0.0.1:8000").rstrip("/")
APP_TITLE = "Sanad"
APP_SUBTITLE = "AI Customer Support & Service Desk Intelligence"
REQUEST_TIMEOUT = int(os.getenv("SANAD_API_TIMEOUT", "45"))
MAX_TICKETS_PER_REQUEST = 100
