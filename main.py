from __future__ import annotations

import argparse
from pathlib import Path

from extraction import extract_data
from preprocessing import prepare_image
from reporting import flag_suspicious_image, store_analysis_log, store_report
from steganalysis import analyze_image, generate_report
from steganography import calculate_capacity, embed_data
from utils import load_image, save_image


def parse_resize(value: str | None) -> tuple[int, int] | None:
    if not value:
        return None
    width, height = value.lower().split("x", maxsplit=1)
    return int(width), int(height)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Dual System for Secure Data Embedding and Hidden Data Detection in Digital Images"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    hide_parser = subparsers.add_parser("hide", help="Embed a secret message into an image")
    hide_parser.add_argument("--input", required=True, help="Input image path")
    hide_parser.add_argument("--output", required=True, help="Output stego image path")
    hide_parser.add_argument("--message", required=True, help="Secret message")
    hide_parser.add_argument("--password", required=True, help="Password for embedding")
    hide_parser.add_argument("--resize", help="Optional resize, e.g. 800x600")

    extract_parser = subparsers.add_parser("extract", help="Extract a hidden message from an image")
    extract_parser.add_argument("--input", required=True, help="Stego image path")
    extract_parser.add_argument("--password", required=True, help="Password for extraction")

    analyze_parser = subparsers.add_parser("analyze", help="Analyze an image for hidden data")
    analyze_parser.add_argument("--input", required=True, help="Image path")
    analyze_parser.add_argument("--flag", action="store_true", help="Copy suspicious images to the forensic folder")

    return parser


def run_hide(args: argparse.Namespace) -> None:
    resize = parse_resize(args.resize)
    processed, prep_meta = prepare_image(args.input, resize=resize)
    image = processed.astype("uint8")
    stego_image, embed_meta = embed_data(image, args.message, args.password)
    output_path = save_image(stego_image, args.output)

    print("Embedding completed successfully.")
    print(f"Saved stego image to: {output_path.resolve()}")
    print(f"Prepared image size: {prep_meta['processed_size']['width']}x{prep_meta['processed_size']['height']}")
    print(f"Capacity: {calculate_capacity(image)['usable_bytes']} bytes")
    print(f"Embedded payload bytes: {embed_meta['embedded_bytes']}")


def run_extract(args: argparse.Namespace) -> None:
    image = load_image(args.input)
    message, meta = extract_data(image, args.password)
    print("Extraction completed successfully.")
    print(f"Recovered message: {message}")
    print(f"Recovered bytes: {meta['message_bytes']}")


def run_analyze(args: argparse.Namespace) -> None:
    image = load_image(args.input)
    result = analyze_image(image, args.input)
    report = generate_report(result)

    log_path = store_analysis_log(result)
    report_path = store_report(report)

    suspicious_copy = None
    if args.flag and result["risk_level"] in {"MEDIUM", "HIGH"}:
        suspicious_copy = flag_suspicious_image(args.input)

    print(report)
    print("")
    print(f"Analysis log saved to: {Path(log_path).resolve()}")
    print(f"Report saved to: {Path(report_path).resolve()}")
    if suspicious_copy:
        print(f"Suspicious image copied to: {Path(suspicious_copy).resolve()}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "hide":
        run_hide(args)
    elif args.command == "extract":
        run_extract(args)
    elif args.command == "analyze":
        run_analyze(args)


if __name__ == "__main__":
    main()
