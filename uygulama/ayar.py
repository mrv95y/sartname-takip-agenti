"""Ortam ayarları ve dosya yolları."""
import os
from pathlib import Path

from dotenv import load_dotenv

KOK = Path(__file__).resolve().parent.parent
load_dotenv(KOK / ".env")
VERI = Path(os.environ.get("SARTNAME_VERI", KOK / "veri"))
ORNEK = KOK / "ornek_veri"
BECERILER = KOK / "beceriler"

EKIPLER = ["Proje Yönetimi", "Yazılım", "Veri ve Entegrasyon",
           "Altyapı ve Güvenlik", "Test ve Kalite", "Eğitim ve Destek"]


def anahtar() -> str:
    return os.environ.get("GEMINI_API_KEY", "").strip()


def model() -> str:
    return os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.5-flash-lite"


def risk_modeli() -> str:
    """Risk taraması az çağrı ister ama daha çok muhakeme gerektirir."""
    return os.environ.get("GEMINI_RISK_MODEL", "").strip() or "gemini-3.8-flash"


def embed_modeli() -> str:
    return os.environ.get("GEMINI_EMBED_MODEL", "").strip() or "gemini-embedding-2"
