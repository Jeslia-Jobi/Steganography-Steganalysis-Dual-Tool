# Dual System for Secure Data Embedding and Hidden Data Detection in Digital Images

This project is a complete cybersecurity-oriented image security tool with two major functions:

- `Steganography`: securely hide secret text inside a digital image.
- `Steganalysis`: detect whether an image is likely to contain hidden data.

It is designed for academic demonstration, cybersecurity awareness, and digital-forensics learning.

## Features

- Image preprocessing with RGB conversion and optional resizing
- Password-protected LSB steganography
- Structured payload header with message-length encoding
- Message extraction with password verification
- Steganalysis using:
  - LSB distribution analysis
  - entropy analysis
  - chi-square pair analysis
  - adjacent pixel difference analysis
  - channel imbalance analysis
- Risk scoring with human-readable reasons
- CLI workflow for hide, extract, and analyze operations
- Tkinter GUI for interactive demonstrations
- Automatic logs, forensic reports, and suspicious-image archiving

## Project Structure

- `main.py`: CLI entry point
- `gui.py`: Tkinter user interface
- `preprocessing.py`: image preparation pipeline
- `steganography.py`: secret embedding logic
- `extraction.py`: message recovery logic
- `steganalysis.py`: hidden-data detection engine
- `security.py`: password hashing and payload protection helpers
- `reporting.py`: logs, reports, and suspicious-image storage
- `utils.py`: shared image and file helpers

## Installation

```bash
pip install -r requirements.txt
```

## CLI Usage

### Hide Data

```bash
python main.py hide --input images/input.png --output images/stego.png --message "Secret note" --password mypass123
```

Optional resize:

```bash
python main.py hide --input images/input.png --output images/stego.png --message "Secret note" --password mypass123 --resize 800x600
```

### Extract Data

```bash
python main.py extract --input images/stego.png --password mypass123
```

### Analyze Image

```bash
python main.py analyze --input images/stego.png --flag
```

## Web UI Usage

```bash
python gui.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Output

The system can produce:

- stego images
- extracted hidden messages
- hidden-data probability estimates
- risk levels: `LOW`, `MEDIUM`, `HIGH`
- explanatory reports
- JSON analysis logs
- archived suspicious images

## Interface

The project now includes a browser-based interface instead of Tkinter. The web UI provides:

- a polished landing dashboard
- separate hide, extract, and analyze workspaces
- image preview and stego-image download
- risk cards, metrics, and explanation panels
- forensic output paths for generated logs and reports

## Social Relevance

Images are widely used in emails, messaging platforms, and social media. Attackers can misuse steganography to hide malware instructions, illegal content, or confidential information inside images. This project addresses that gap by combining secure message hiding with hidden-data detection and forensic reporting.

## Awareness Note

Hidden data inside images is a known cybercrime technique used for covert communication and data exfiltration.
