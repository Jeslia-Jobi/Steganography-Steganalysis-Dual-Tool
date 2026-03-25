from __future__ import annotations

import base64
import os
from pathlib import Path

from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename

from extraction import extract_data
from reporting import flag_suspicious_image, store_analysis_log, store_report
from steganalysis import analyze_image, generate_report
from steganography import calculate_capacity, embed_data
from utils import ensure_directory, load_image, save_image


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = ensure_directory(BASE_DIR / "web_uploads")
OUTPUT_DIR = ensure_directory(BASE_DIR / "web_outputs")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024


def allowed_file(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file_storage, prefix: str) -> Path:
    filename = secure_filename(file_storage.filename or "")
    if not filename or not allowed_file(filename):
        raise ValueError("Please upload a valid PNG, JPG, JPEG, or BMP image.")

    destination = UPLOAD_DIR / f"{prefix}_{filename}"
    file_storage.save(destination)
    return destination


def image_to_data_uri(image_path: str | Path) -> str:
    suffix = Path(image_path).suffix.lower().lstrip(".")
    mime_type = "jpeg" if suffix == "jpg" else suffix
    encoded = base64.b64encode(Path(image_path).read_bytes()).decode("ascii")
    return f"data:image/{mime_type};base64,{encoded}"


def render_home(**context):
    defaults = {
        "active_tab": "embed",
        "embed_result": None,
        "extract_result": None,
        "analysis_result": None,
        "error_message": None,
    }
    defaults.update(context)
    return render_template("index.html", **defaults)


@app.get("/")
def home():
    return render_home()


@app.post("/embed")
def embed_view():
    try:
        uploaded = request.files.get("embed_image")
        message = request.form.get("message", "").strip()
        password = request.form.get("password", "").strip()

        if uploaded is None or not uploaded.filename:
            raise ValueError("Select an image for embedding.")
        if not message:
            raise ValueError("Enter the secret message to embed.")
        if not password:
            raise ValueError("Enter a password for secure embedding.")

        input_path = save_uploaded_file(uploaded, "embed")
        image = load_image(input_path)
        stego_image, metadata = embed_data(image, message, password)

        output_name = f"stego_{input_path.stem}.png"
        output_path = OUTPUT_DIR / output_name
        save_image(stego_image, output_path)
        capacity = calculate_capacity(image)

        embed_result = {
            "source_name": input_path.name,
            "preview_uri": image_to_data_uri(output_path),
            "download_name": output_name,
            "download_path": output_path.name,
            "capacity": capacity["usable_bytes"],
            "embedded_bytes": metadata["embedded_bytes"],
            "message_characters": len(message),
            "status": "Secure embedding completed successfully.",
        }
        return render_home(active_tab="embed", embed_result=embed_result)
    except Exception as exc:
        return render_home(active_tab="embed", error_message=str(exc))


@app.post("/extract")
def extract_view():
    try:
        uploaded = request.files.get("extract_image")
        password = request.form.get("extract_password", "").strip()

        if uploaded is None or not uploaded.filename:
            raise ValueError("Select a stego image for extraction.")
        if not password:
            raise ValueError("Enter the password used during embedding.")

        input_path = save_uploaded_file(uploaded, "extract")
        image = load_image(input_path)
        message, metadata = extract_data(image, password)

        extract_result = {
            "source_name": input_path.name,
            "preview_uri": image_to_data_uri(input_path),
            "message": message,
            "recovered_bytes": metadata["message_bytes"],
            "status": "Hidden message recovered successfully.",
        }
        return render_home(active_tab="extract", extract_result=extract_result)
    except Exception as exc:
        return render_home(active_tab="extract", error_message=str(exc))


@app.post("/analyze")
def analyze_view():
    try:
        uploaded = request.files.get("analyze_image")
        if uploaded is None or not uploaded.filename:
            raise ValueError("Select an image for steganalysis.")

        input_path = save_uploaded_file(uploaded, "analyze")
        image = load_image(input_path)
        result = analyze_image(image, str(input_path))
        report = generate_report(result)
        log_path = store_analysis_log(result)
        report_path = store_report(report)

        suspicious_archive = None
        if result["risk_level"] in {"MEDIUM", "HIGH"}:
            suspicious_archive = flag_suspicious_image(input_path)

        analysis_result = {
            "source_name": input_path.name,
            "preview_uri": image_to_data_uri(input_path),
            "risk_level": result["risk_level"],
            "hidden_data_probability": result["hidden_data_probability"],
            "metrics": result["metrics"],
            "reasons": result["reasons"],
            "report": report,
            "log_path": str(Path(log_path).resolve()),
            "report_path": str(Path(report_path).resolve()),
            "suspicious_archive": str(Path(suspicious_archive).resolve()) if suspicious_archive else None,
        }
        return render_home(active_tab="analyze", analysis_result=analysis_result)
    except Exception as exc:
        return render_home(active_tab="analyze", error_message=str(exc))


@app.get("/download/<path:filename>")
def download_file(filename: str):
    output_path = OUTPUT_DIR / secure_filename(filename)
    if not output_path.exists():
        return render_home(active_tab="embed", error_message="Requested file was not found.")
    return send_file(output_path, as_attachment=True, download_name=output_path.name)


if __name__ == "__main__":
    host = os.environ.get("STEGO_UI_HOST", "127.0.0.1")
    port = int(os.environ.get("STEGO_UI_PORT", "5000"))
    app.run(host=host, port=port, debug=False)
