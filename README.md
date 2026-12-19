# GO-AI Operations Workbench

**A local-first multimodal ML data operations portfolio project** built with Python and Streamlit. It brings model-assisted inference, human annotation, quality checks, peer review, adjudication records and reporting into one workflow.

> Portfolio simulation only. This is not an Amazon product or production-certified quality system. Model predictions are suggestions and require human verification.

## What it demonstrates

- **Multimodal AI:** image object detection, audio transcription, video frame analysis and text sentiment classification.
- **Human-in-the-loop operations:** review model suggestions, correct annotations and retain structured records.
- **Quality workflows:** validate annotation structure and required evidence, then route work for peer review or adjudication.
- **Operational reporting:** inspect workload/review indicators and export records to CSV or Excel.
- **Local-first engineering:** Python, Streamlit, SQLite, Pandas, OpenCV and open-source pretrained models; no paid inference API.

## Modules

| Workspace | Technology / capability | What to demonstrate |
|---|---|---|
| Dashboard | Streamlit, SQLite, Plotly | Workload, annotation and review indicators |
| Image AI | Ultralytics YOLOv8n | Detect objects and inspect rendered bounding boxes and confidence |
| Audio AI | OpenAI Whisper | Transcribe audio and inspect segment timestamps |
| Video AI | OpenCV + YOLO + ByteTrack | Sample frames, inspect detections and available track IDs |
| Text & LLM | Hugging Face DistilBERT + prompt-test log | Run English sentiment inference and record manual prompt evaluations |
| Annotation Studio | Human-in-the-loop workflow | Correct model suggestions and save structured annotations |
| Quality Control | Workflow-integrity checks | Identify missing or malformed required annotation data and record QC snapshots |
| Review Center | Peer review / adjudication workflow | Approve, request changes or escalate with rationale |
| Analytics & Reports | Pandas, CSV, Excel | Export operational and audit records |

## Workflow architecture

```mermaid
flowchart TD
    A[Media or text intake] --> B[Pretrained model inference]
    B --> C[Human annotation and correction]
    C --> D[Quality-control checks]
    D --> E{QC ready?}
    E -- No --> C
    E -- Yes --> F[Peer review]
    F --> G{Review decision}
    G -- Changes requested --> C
    G -- Escalate --> H[Adjudication with rationale]
    G -- Approved --> I[SQLite records and audit trail]
    H --> I
    I --> J[Dashboard and CSV / Excel reports]
```

## Technology stack

- **Application:** Python, Streamlit
- **Data:** SQLite, Pandas
- **Computer vision:** Ultralytics YOLOv8n, OpenCV, ByteTrack
- **Speech:** OpenAI Whisper
- **Text:** Hugging Face Transformers, DistilBERT
- **Reporting:** Plotly, openpyxl
- **Testing:** pytest

## Run locally (Chromebook / Linux)

1. Enable the Linux development environment in Chromebook settings and open Terminal.
2. Place the project ZIP in your Linux files, then run:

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

Install the CPU build of PyTorch using the current command from [PyTorch's official installer](https://pytorch.org/get-started/locally/), then install the model dependencies:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-models.txt
```

Start the application:

```bash
streamlit run app.py
```

Open the local URL printed in Terminal (usually `http://localhost:8501`). Keep Terminal open while using the app.

## Application Screenshots

The following screenshots demonstrate the core functionality of the GO-AI Operations Workbench.

### 1. Application Dashboard
Overview of the AI data operations platform.

![Application Dashboard](goai/screenshots/screenshot.png)

### 2. Image AI – Object Detection
AI-assisted image analysis and object detection.

![Image Detection](goai/screenshots/images.png)

### 3. Audio AI – Transcription
Speech-to-text processing using Whisper.

![Audio Transcription](goai/screenshots/audios.png)

### 4. Quality Control
Annotation validation and quality review workflow.

![Quality Control](goai/screenshots/qualitycontrol.png)

## Run tests

With the virtual environment activated:

```bash
pytest -q
```
---

## Application Screenshots

Explore the main modules of the GO-AI Operations Workbench.

### 1. Application Dashboard
Overview of the AI data operations platform.

![Application Dashboard](screenshots/Screenshot.png)

### 2. Image AI – Object Detection
YOLOv8-powered object detection and visual annotation.

![Image Detection](screenshots/images.png)

### 3. Audio AI – Transcription
Speech-to-text processing using OpenAI Whisper.

![Audio Transcription](screenshots/audios.png)

### 4. Quality Control
Annotation validation and quality review workflow.

![Quality Control](screenshots/qualitycontrol.png)

## Model behavior and limitations

- Model weights are downloaded from their public repositories on first use; internet access and disk space are required for the initial download. Inference then runs locally.
- Image and video use `yolov8n.pt`. Detection quality depends on image conditions and the model's supported classes.
- Audio uses Whisper `tiny`, `base` or `small`. Smaller models are faster but can be less accurate; review transcripts against the source audio.
- Text uses `distilbert-base-uncased-finetuned-sst-2-english`, an English binary sentiment model. It is **not** a general-purpose text classifier or LLM.
- Video processing samples frames, so short events between sampled frames can be missed. Track IDs may be unavailable when detections do not support a track.
- QC checks workflow integrity (such as required fields and approval evidence); they do not independently prove semantic label accuracy.
- Dashboard values are operational indicators from the app's records, not independently validated production KPIs.
- No model output is ground truth. Human verification remains necessary.

## Data handling


The SQLite database is stored at `data/goai.sqlite3`. Set `GOAI_DB_PATH` to use a different location. Uploaded media is processed from temporary files and is not retained by the app; derived JSON outputs, labels and audit records are stored in SQLite. Protect and back up the database, and avoid entering secrets or unnecessary personal information.

## Repository guide

- `app.py` — Streamlit application entry point
- `goai/` — database, model and UI modules
- `docs/SOP.md` — annotation, QC and review standard operating procedure
- `docs/JD_SKILL_MAPPING.md` — portfolio evidence mapped to ML data operations skill areas
- `tests/` — automated tests
- `requirements*.txt` — application and model dependencies

## Job-skill mapping

See [JD-to-feature skill mapping](docs/JD_SKILL_MAPPING.md) for a demonstration guide. It describes project evidence, not proof of employment experience or production-scale results.

## Suggested demo walkthrough

1. Run one image, audio, video and text example.
2. Show the original model output, then explain a human correction.
3. Run QC and show how a missing or invalid required field is handled.
4. Demonstrate a peer-review decision and, where relevant, adjudication rationale.
5. Export records and explain what the audit trail preserves.

**Built as a hands-on portfolio project to explore reliable, human-reviewed multimodal data operations.**
