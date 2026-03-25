from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from utils import binary_to_bytes

def lsb_ratio(image: np.ndarray) -> float:
    flat = image.flatten()
    return float(np.mean(flat & 1))


def shannon_entropy(image: np.ndarray) -> float:
    histogram, _ = np.histogram(image.flatten(), bins=256, range=(0, 256))
    probabilities = histogram / np.sum(histogram)
    probabilities = probabilities[probabilities > 0]
    return float(-np.sum(probabilities * np.log2(probabilities)))


def chi_square_lsb(image: np.ndarray) -> float:
    histogram, _ = np.histogram(image.flatten(), bins=256, range=(0, 256))
    score = 0.0
    for index in range(0, 256, 2):
        observed_even = histogram[index]
        observed_odd = histogram[index + 1]
        expected = (observed_even + observed_odd) / 2
        if expected > 0:
            score += ((observed_even - expected) ** 2 + (observed_odd - expected) ** 2) / expected
    return float(score)


def adjacent_pixel_difference(image: np.ndarray) -> float:
    if image.ndim == 3:
        diff_x = np.abs(np.diff(image.astype(np.int16), axis=1))
        diff_y = np.abs(np.diff(image.astype(np.int16), axis=0))
        return float((np.mean(diff_x) + np.mean(diff_y)) / 2)
    diff_x = np.abs(np.diff(image.astype(np.int16), axis=1))
    diff_y = np.abs(np.diff(image.astype(np.int16), axis=0))
    return float((np.mean(diff_x) + np.mean(diff_y)) / 2)


def channel_lsb_imbalance(image: np.ndarray) -> float:
    if image.ndim != 3 or image.shape[2] < 3:
        return 0.0
    ratios = [float(np.mean(image[:, :, channel] & 1)) for channel in range(image.shape[2])]
    return float(max(ratios) - min(ratios))


def _sigmoid(value: float) -> float:
    return 1.0 / (1.0 + math.exp(-value))


def structured_header_detected(image: np.ndarray) -> bool:
    flat = image.flatten()
    required_bits = 32
    if flat.size < required_bits:
        return False
    binary = "".join(str(int(flat[index]) & 1) for index in range(required_bits))
    return binary_to_bytes(binary) == b"STEG"


def analyze_image(image: np.ndarray, image_path: str | None = None) -> dict:
    metrics = {
        "lsb_ratio": round(lsb_ratio(image), 6),
        "entropy": round(shannon_entropy(image), 6),
        "chi_square": round(chi_square_lsb(image), 6),
        "adjacent_difference": round(adjacent_pixel_difference(image), 6),
        "channel_imbalance": round(channel_lsb_imbalance(image), 6),
        "structured_header_detected": structured_header_detected(image),
    }

    reasons = []
    suspicion_score = 0.0

    if metrics["structured_header_detected"]:
        suspicion_score += 4.5
        reasons.append("A structured LSB payload header used by this system was detected.")

    lsb_deviation = abs(metrics["lsb_ratio"] - 0.5)
    if lsb_deviation < 0.01:
        suspicion_score += 1.6
        reasons.append("LSB distribution is unusually close to perfectly random.")
    elif lsb_deviation < 0.02:
        suspicion_score += 0.8
        reasons.append("LSB distribution is closer to random than many natural images.")

    if metrics["entropy"] > 7.45:
        suspicion_score += 1.0
        reasons.append("High entropy indicates altered or highly randomized pixel patterns.")

    if metrics["chi_square"] < 140:
        suspicion_score += 1.2
        reasons.append("Chi-square pairing suggests even and odd pixel values are overly balanced.")

    if metrics["channel_imbalance"] < 0.01:
        suspicion_score += 0.6
        reasons.append("Color-channel LSB behaviour is unusually uniform.")

    if metrics["adjacent_difference"] > 45:
        suspicion_score += 0.4
        reasons.append("Neighbouring pixel differences are elevated.")

    probability = round(_sigmoid(suspicion_score - 1.5) * 100, 2)
    if probability >= 80:
        risk_level = "HIGH"
    elif probability >= 55:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    if not reasons:
        reasons.append("Image statistics mostly match natural-image behaviour.")

    explanation = (
        f"Risk Level: {risk_level}\n"
        f"Hidden Data Probability: {probability}%\n"
        f"Reasons:\n- " + "\n- ".join(reasons)
    )

    return {
        "image": str(Path(image_path).resolve()) if image_path else None,
        "metrics": metrics,
        "risk_level": risk_level,
        "hidden_data_probability": probability,
        "reasons": reasons,
        "explanation": explanation,
    }


def generate_report(result: dict) -> str:
    metrics = result["metrics"]
    lines = [
        "Dual System for Secure Data Embedding and Hidden Data Detection in Digital Images",
        "",
        f"Image: {result.get('image', 'N/A')}",
        f"Risk Level: {result['risk_level']}",
        f"Hidden Data Probability: {result['hidden_data_probability']}%",
        "",
        "Metrics:",
        f"- LSB Ratio: {metrics['lsb_ratio']}",
        f"- Entropy: {metrics['entropy']}",
        f"- Chi-square: {metrics['chi_square']}",
        f"- Adjacent Pixel Difference: {metrics['adjacent_difference']}",
        f"- Channel LSB Imbalance: {metrics['channel_imbalance']}",
        f"- Structured Header Detected: {metrics['structured_header_detected']}",
        "",
        "Reasons:",
    ]
    lines.extend(f"- {reason}" for reason in result["reasons"])
    lines.extend(
        [
            "",
            "Awareness Note:",
            "Hidden data inside images is a known cybercrime technique used for covert communication and data exfiltration.",
        ]
    )
    return "\n".join(lines)
