from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image


def prepare_image(
    image_path: str | Path,
    color_mode: str = "RGB",
    resize: tuple[int, int] | None = None,
    normalize: bool = False,
) -> tuple[np.ndarray, dict]:
    source = Path(image_path)
    image = Image.open(source).convert(color_mode)
    original_size = image.size

    if resize:
        image = image.resize(resize)

    array = np.array(image, dtype=np.uint8)
    processed = array.astype(np.float32) / 255.0 if normalize else array

    metadata = {
        "source": str(source),
        "color_mode": color_mode,
        "original_size": {"width": original_size[0], "height": original_size[1]},
        "processed_size": {"width": image.size[0], "height": image.size[1]},
        "normalized": normalize,
        "channels": int(array.shape[2]) if array.ndim == 3 else 1,
    }
    return processed, metadata
