"""Solar Load Calculator — configuration management."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load .env from project root (or parent)
_project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(_project_root / ".env", override=False)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=str(_project_root / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Gemini
    gemini_api_key: str = Field(..., description="Google Gemini API key")
    gemini_model: str = Field("gemini-2.0-flash", description="Gemini model name")

    # File paths
    template_path: Path = Field(
        Path("templates/template.xlsx"), description="Path to Excel template"
    )
    output_dir: Path = Field(Path("output"), description="Directory for generated files")
    mapping_path: Path = Field(
        Path("mapping.json"), description="Path to cell mapping config"
    )

    # Thresholds
    confidence_threshold: float = Field(
        0.6, ge=0.0, le=1.0, description="Min confidence to skip OCR fallback"
    )
    max_upload_size_mb: int = Field(10, description="Max upload size in MB")

    # Logging
    log_level: str = Field("INFO", description="Logging level")

    @property
    def template_abs(self) -> Path:
        """Absolute path to the Excel template."""
        p = self.template_path
        if not p.is_absolute():
            p = _project_root / p
        return p

    @property
    def output_abs(self) -> Path:
        """Absolute path to output directory."""
        p = self.output_dir
        if not p.is_absolute():
            p = _project_root / p
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def mapping_abs(self) -> Path:
        """Absolute path to mapping.json."""
        p = self.mapping_path
        if not p.is_absolute():
            p = _project_root / p
        return p


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Return the singleton Settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
