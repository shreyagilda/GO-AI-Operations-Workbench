"""Lazy, local pretrained model adapters. No cloud APIs and no fabricated inference."""
import tempfile, os
def detect_image(path, conf=0.25, model_name="yolov8n.pt"):
    try:
        from ultralytics import YOLO
        model=YOLO(model_name)
        result=model.predict(path,conf=conf,device="cpu",verbose=False)[0]
        items=[]
        for b in result.boxes:
            xyxy=[round(float(v),2) for v in b.xyxy[0].tolist()]
            items.append({"class":result.names[int(b.cls[0])],"confidence":round(float(b.conf[0]),4),"bbox_xyxy":xyxy})
        return {"model":model_name,"detections":items,"image":result.plot()[:,:,::-1]}
    except ImportError as e: raise RuntimeError("Ultralytics is not installed. Install requirements-models.txt, then retry.") from e
    except Exception as e: raise RuntimeError(f"YOLO inference failed: {e}") from e
def transcribe_audio(path, model_size="base"):
    try: import whisper
    except ImportError as e: raise RuntimeError("openai-whisper is not installed. Install requirements-models.txt, then retry.") from e
    try:
        model=whisper.load_model(model_size,device="cpu")
        r=model.transcribe(path,fp16=False,verbose=False)
        return {"model":f"Whisper {model_size}","text":r.get("text",""),"segments":[{"start":s["start"],"end":s["end"],"text":s["text"]} for s in r.get("segments",[])]}
    except Exception as e: raise RuntimeError(f"Whisper transcription failed: {e}") from e
def classify_text(text, model_name="distilbert-base-uncased-finetuned-sst-2-english"):
    try: from transformers import pipeline
    except ImportError as e: raise RuntimeError("Transformers is not installed. Install requirements-models.txt, then retry.") from e
    try:
        clf=pipeline("text-classification",model=model_name,device=-1)
        return {"model":model_name,"predictions":clf(text,truncation=True)}
    except Exception as e: raise RuntimeError(f"Text model failed (first run may download weights): {e}") from e
def extract_video(path, interval=1.0, conf=.25):
    try: import cv2
    except ImportError as e: raise RuntimeError("OpenCV is not installed.") from e
    from ultralytics import YOLO
    cap=cv2.VideoCapture(path)
    if not cap.isOpened(): raise RuntimeError("Could not open video file.")
    fps=cap.get(cv2.CAP_PROP_FPS) or 25
    duration=cap.get(cv2.CAP_PROP_FRAME_COUNT)/fps
    model=YOLO("yolov8n.pt"); out=[]; next_t=0.0; idx=0
    while True:
        ok,frame=cap.read()
        if not ok: break
        t=idx/fps
        if t>=next_t:
            r=model.predict(frame,conf=conf,device="cpu",verbose=False)[0]
            det=[{"class":r.names[int(b.cls[0])],"confidence":round(float(b.conf[0]),4),"bbox_xyxy":[round(float(v),1) for v in b.xyxy[0].tolist()]} for b in r.boxes]
            out.append({"timestamp":round(t,3),"detections":det,"annotated_frame":r.plot()[:,:,::-1]})
            next_t+=interval
        idx+=1
    cap.release()
    return {"model":"YOLOv8n frame inference (CPU)","duration_seconds":round(duration,2),"frames":out}
