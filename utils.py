from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image


SUPPORTED_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp"}


def ensure_directory(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def load_image(path: str | Path, mode: str = "RGB") -> np.ndarray:
    image = Image.open(path).convert(mode)
    return np.array(image, dtype=np.uint8)


def save_image(array: np.ndarray, path: str | Path) -> Path:
    output_path = Path(path)
    ensure_directory(output_path.parent)
    Image.fromarray(array.astype(np.uint8)).save(output_path)
    return output_path


def preprocess_image(
    path: str | Path,
    mode: str = "RGB",
    resize: tuple[int, int] | None = None,
) -> np.ndarray:
    image = Image.open(path).convert(mode)
    if resize:
        image = image.resize(resize)
    return np.array(image, dtype=np.uint8)


def text_to_binary(text: str) -> str:
    return "".join(format(byte, "08b") for byte in text.encode("utf-8"))


def binary_to_text(binary: str) -> str:
    if len(binary) % 8 != 0:
        raise ValueError("Binary payload is not byte-aligned.")
    payload = bytes(int(binary[i : i + 8], 2) for i in range(0, len(binary), 8))
    return payload.decode("utf-8", errors="strict")


def bytes_to_binary(payload: bytes) -> str:
    return "".join(format(byte, "08b") for byte in payload)


def binary_to_bytes(binary: str) -> bytes:
    if len(binary) % 8 != 0:
        raise ValueError("Binary payload is not byte-aligned.")
    return bytes(int(binary[i : i + 8], 2) for i in range(0, len(binary), 8))


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def json_dumps_pretty(payload: dict) -> str:
    return json.dumps(payload, indent=2, sort_keys=True)


def write_json(path: str | Path, payload: dict) -> Path:
    output_path = Path(path)
    ensure_directory(output_path.parent)
    output_path.write_text(json_dumps_pretty(payload), encoding="utf-8")
    return output_path


def write_text(path: str | Path, content: str) -> Path:
    output_path = Path(path)
    ensure_directory(output_path.parent)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def flatten_image_bits(image: np.ndarray) -> np.ndarray:
    return image.flatten()


def chunked(values: Iterable[int], size: int) -> list[list[int]]:
    values = list(values)
    return [values[index : index + size] for index in range(0, len(values), size)]
