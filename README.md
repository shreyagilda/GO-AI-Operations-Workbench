# GO-AI Operations Workbench

A local-first Streamlit portfolio application for multimodal ML data operations. It combines pretrained open-source inference with human annotation, QC, peer review, adjudication records and auditable exports. SQLite is persistent across restarts.

## Features
- Dashboard with workload, annotation and review KPIs.
- Image: YOLO object detection with rendered bounding boxes and confidence.
- Audio: local OpenAI Whisper transcription with segment timestamps.
- Video: OpenCV frame sampling + YOLO ByteTrack IDs where detections support tracking.
- Text: Hugging Face DistilBERT sentiment classification; manual prompt-test evaluation log.
- Annotation Studio: human corrections and structured payloads across modalities.
- QC: JSON integrity, annotation coverage, non-empty labels, approval evidence and audit snapshots.
- Review Center: approve, request changes, or escalate for adjudication with required rationale.
- Analytics: CSV per table and multi-sheet Excel export.

## Chromebook / Linux setup

On a Chromebook, enable **Settings → Developers → Linux development environment**. Open the Linux Terminal.

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg libgl1 libglib2.0-0
unzip GO-AI-Operations-Workbench.zip
cd GO-AI-Operations-Workbench
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Install CPU PyTorch first (choose the current command for your Python version from https://pytorch.org/get-started/locally/). A common CPU install is:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-models.txt
```

Launch:

```bash
streamlit run app.py
```

Streamlit prints a local URL, usually `http://localhost:8501`. Keep the terminal open while using the app.

## Model behavior and hardware
- Models are downloaded from their public model repositories on first use and cached locally. This requires internet access once; inference itself runs locally.
- Image/video use `yolov8n.pt` (Ultralytics) and CPU inference. Video frame processing uses ByteTrack tracking IDs; IDs can be absent when a frame has no matching track.
- Audio uses Whisper `tiny`, `base` or `small`, on CPU. `tiny` is fastest; `small` is more accurate but substantially slower.
- Text uses `distilbert-base-uncased-finetuned-sst-2-english`, an English binary sentiment model. Do not treat it as a general-purpose classifier.
- There are no paid API calls. No model output is treated as ground truth. Human review is required.
- This is a portfolio/demo workbench, not a certified production quality system. QC checks are workflow-integrity checks, not semantic accuracy measurement.

## Data and privacy
SQLite database: `data/goai.sqlite3`. Set `GOAI_DB_PATH` to use another path. Uploaded media is processed from temporary files and is not retained by the app; derived JSON outputs, labels and audit records are stored in SQLite. Keep the database secure and back it up. Demo records are clearly identified as samples and are not model inference.

## Tests
```bash
pytest -q
```

## Troubleshooting
- `ModuleNotFoundError`: activate `.venv` and install the corresponding requirements.
- YOLO/Whisper/Transformers first-run failures: confirm internet access for model download, disk space and writable model cache.
- Audio decode errors: install `ffmpeg`.
- Slow CPU inference: use Whisper tiny/base and increase video frame interval.
- If OpenCV reports GUI library errors, use the headless dependency in requirements-models.txt.
