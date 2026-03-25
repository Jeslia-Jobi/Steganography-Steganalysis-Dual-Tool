from __future__ import annotations

from datetime import datetime
from pathlib import Path

from utils import ensure_directory, write_json, write_text


LOG_DIR = Path("logs")
SUSPICIOUS_DIR = LOG_DIR / "suspicious_images"
REPORT_DIR = LOG_DIR / "reports"


def timestamp_label() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def store_analysis_log(result: dict) -> Path:
    ensure_directory(LOG_DIR)
    output = LOG_DIR / f"analysis_{timestamp_label()}.json"
    return write_json(output, result)


def store_report(report_text: str) -> Path:
    ensure_directory(REPORT_DIR)
    output = REPORT_DIR / f"report_{timestamp_label()}.txt"
    return write_text(output, report_text)


def flag_suspicious_image(image_path: str | Path) -> Path:
    ensure_directory(SUSPICIOUS_DIR)
    source = Path(image_path)
    destination = SUSPICIOUS_DIR / f"{timestamp_label()}_{source.name}"
    destination.write_bytes(source.read_bytes())
    return destination
