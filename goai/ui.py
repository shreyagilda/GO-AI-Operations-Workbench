import streamlit as st, pandas as pd, json, tempfile, os
from goai.db import rows, add_task, add_annotation, add_review, metrics, audit
from goai.models import detect_image, transcribe_audio, classify_text, extract_video

def header(title, desc):
    st.title(title); st.caption(desc)
def show_error(e): st.error(str(e))
def dashboard():
    header("Operations dashboard","A live view of workload, throughput and human-verified quality.")
    m=metrics(); cols=st.columns(5)
    for c,(k,label) in zip(cols,[("tasks","AI tasks"),("annotations","Annotations"),("approved","Approved"),("pending","Pending labels"),("reviews","Peer reviews")]): c.metric(label,m[k])
    tasks=rows("SELECT modality,status,created_at FROM tasks ORDER BY id DESC")
    if tasks:
        import plotly.express as px
        df=pd.DataFrame(tasks); a,b=st.columns(2)
        with a:
            st.subheader("Workload by modality")
            counts=df.groupby("modality",as_index=False).size()
            st.plotly_chart(px.bar(counts,x="modality",y="size",color="modality",template="plotly_white",labels={"size":"Tasks","modality":"Modality"}),use_container_width=True)
        with b:
            st.subheader("Task status")
            counts=df.groupby("status",as_index=False).size()
            st.plotly_chart(px.pie(counts,names="status",values="size",hole=.55,template="plotly_white"),use_container_width=True)
    st.subheader("Recent activity")
    recent=rows("SELECT id,modality,source,status,created_at FROM tasks ORDER BY id DESC LIMIT 10")
    st.dataframe(pd.DataFrame(recent),use_container_width=True,hide_index=True) if recent else st.info("No tasks yet.")
    st.info("Demo seed records are explicitly marked as samples. They are not model predictions. Real inference is run only after you upload media in the relevant module.")
def image_ai():
    header("Image AI","CPU-capable YOLO object detection. Every prediction is stored as requiring human review.")
    f=st.file_uploader("Upload image",type=["jpg","jpeg","png","bmp","webp"])
    conf=st.slider("Detection confidence threshold",.05,.95,.25,.05)
    if f and st.button("Run YOLO detection",type="primary"):
        ext=os.path.splitext(f.name)[1] or ".jpg"
        with tempfile.NamedTemporaryFile(delete=False,suffix=ext) as t: t.write(f.getvalue()); path=t.name
        try:
            with st.spinner("Loading pretrained YOLO model and running CPU inference..."): r=detect_image(path,conf)
            st.image(r.pop("image"),caption="Model-rendered bounding boxes")
            st.dataframe(pd.DataFrame(r["detections"]),use_container_width=True)
            tid=add_task("Image",f.name,r); st.success(f"Inference saved as task #{tid}. Please verify labels and boxes in Annotation Studio.")
        except Exception as e: show_error(e)
        finally: os.unlink(path)
def audio_ai():
    header("Audio AI","Local Whisper speech-to-text with segment-level timestamps.")
    f=st.file_uploader("Upload audio",type=["wav","mp3","m4a","mpeg","mpga","webm"])
    size=st.selectbox("Whisper model size (larger = slower)",["tiny","base","small"],index=1)
    if f and st.button("Transcribe audio",type="primary"):
        with tempfile.NamedTemporaryFile(delete=False,suffix=os.path.splitext(f.name)[1]) as t: t.write(f.getvalue()); path=t.name
        try:
            with st.spinner("Running Whisper on CPU..."): r=transcribe_audio(path,size)
            st.text_area("Transcript",r["text"],height=150)
            st.dataframe(pd.DataFrame(r["segments"]),use_container_width=True)
            tid=add_task("Audio",f.name,r); st.success(f"Transcript saved as task #{tid}; verify wording and timestamps.")
        except Exception as e: show_error(e)
        finally: os.unlink(path)
def video_ai():
    header("Video AI","Extract sampled frames and run pretrained YOLO detections. Frame-level outputs are reviewable.")
    f=st.file_uploader("Upload video",type=["mp4","avi","mov","mkv"])
    interval=st.slider("Frame sampling interval (seconds)",.5,5.,1.,.5)
    if f and st.button("Process video",type="primary"):
        with tempfile.NamedTemporaryFile(delete=False,suffix=os.path.splitext(f.name)[1]) as t: t.write(f.getvalue()); path=t.name
        try:
            with st.spinner("Extracting frames and running YOLO on CPU..."): r=extract_video(path,interval)
            st.write(f"Duration: {r['duration_seconds']} sec · Frames analyzed: {len(r['frames'])}")
            for frame in r["frames"][:12]:
                with st.expander(f"Frame at {frame['timestamp']}s · {len(frame['detections'])} detections"):
                    st.image(frame["annotated_frame"]); st.dataframe(pd.DataFrame(frame["detections"]))
                frame.pop("annotated_frame",None)
            tid=add_task("Video",f.name,r); st.success(f"Video results saved as task #{tid}. Human review required.")
        except Exception as e: show_error(e)
        finally: os.unlink(path)
def text_llm():
    header("Text & LLM","Pretrained Hugging Face classification plus a structured prompt test/evaluation log.")
    tab1,tab2=st.tabs(["Text classification","Prompt test & evaluation"])
    with tab1:
        txt=st.text_area("Text to classify",height=140,placeholder="Paste customer feedback or a short text sample...")
        if st.button("Classify with DistilBERT",type="primary",key="classify"):
            if not txt.strip(): st.warning("Enter text first.")
            else:
                try:
                    with st.spinner("Loading pretrained model (first run downloads weights)..."): r=classify_text(txt)
                    st.json(r); tid=add_task("Text","pasted text",{"input":txt,**r}); st.success(f"Saved as task #{tid}; validate the label against the text.")
                except Exception as e: show_error(e)
    with tab2:
        prompt=st.text_area("Prompt",placeholder="You are a support triage assistant...")
        sample=st.text_area("Test input")
        response=st.text_area("Model response (paste output from the model under test)")
        expected=st.text_input("Expected criteria / reference")
        score=st.select_slider("Human evaluation",options=["Not evaluated","Fail","Needs work","Pass"])
        notes=st.text_area("Evaluator notes")
        if st.button("Save prompt evaluation"):
            if not prompt.strip() or not sample.strip() or not response.strip(): st.warning("Prompt, test input and response are required.")
            else:
                tid=add_task("Prompt evaluation","manual prompt test",{"prompt":prompt,"input":sample,"response":response,"expected":expected,"human_score":score,"notes":notes})
                st.success(f"Evaluation #{tid} saved. This is human-entered evaluation, not an LLM-generated score.")
def annotation_studio():
    header("Annotation Studio","Create, correct and submit human labels for image, audio, video and text tasks.")
    tasks=rows("SELECT * FROM tasks ORDER BY id DESC")
    if not tasks: st.info("Run an inference or add a task first."); return
    opts={f"#{t['id']} · {t['modality']} · {t['source']} · {t['status']}":t for t in tasks}
    selected=st.selectbox("Select task",list(opts)); task=opts[selected]
    st.json(json.loads(task["result_json"]))
    with st.form("annotation"):
        label=st.text_input("Correct label / transcript / finding")
        payload=st.text_area("Structured correction (JSON optional)",placeholder='{"bbox_xyxy":[10,20,100,120],"class":"person"}')
        annotator=st.text_input("Annotator ID", "operator")
        submitted=st.form_submit_button("Submit human annotation")
    if submitted:
        if not label.strip(): st.error("A human label is required.")
        else:
            try: p=json.loads(payload) if payload.strip() else {}
            except Exception: st.error("Correction payload must be valid JSON."); return
            aid=add_annotation(task["id"],task["modality"],label,p,annotator); st.success(f"Annotation #{aid} submitted to Review Center.")
    st.subheader("Existing annotations")
    st.dataframe(pd.DataFrame(rows("SELECT id,task_id,modality,label,annotator,status,created_at FROM annotations WHERE task_id=?",(task["id"],))),use_container_width=True)
def quality_control():
    header("Quality Control","Deterministic validation checks, completeness checks, and auditable SOP review.")
    tasks=rows("SELECT * FROM tasks ORDER BY id DESC")
    annotations=rows("SELECT * FROM annotations ORDER BY id DESC")
    checks=[
      ("Task result payload valid JSON",all(_valid(t["result_json"]) for t in tasks)),
      ("Every task has at least one annotation",all(any(a["task_id"]==t["id"] for a in annotations) for t in tasks)),
      ("Annotations have non-empty labels",all(bool(a["label"].strip()) for a in annotations)),
      ("Approved annotations have reviewer decision",all(bool(rows("SELECT id FROM reviews WHERE annotation_id=?",(a["id"],))) for a in annotations if a["status"]=="Approved")),
    ]
    for name,ok in checks: st.write(("PASS" if ok else "CHECK"),"—",name)
    st.caption("These checks validate workflow integrity; they do not claim semantic model accuracy.")
    st.subheader("Audit log")
    logs=rows("SELECT * FROM audits ORDER BY id DESC LIMIT 100")
    st.dataframe(pd.DataFrame(logs),use_container_width=True,hide_index=True) if logs else st.info("No audit events.")
    if st.button("Record QC audit snapshot"):
        audit("qc",0,"snapshot",json.dumps({"checks":checks,"tasks":len(tasks),"annotations":len(annotations)}))
        st.success("QC snapshot written to the audit trail.")
def _valid(s):
    try: json.loads(s); return True
    except Exception: return False
def review_center():
    header("Review Center","Peer review, disagreement resolution and adjudication. Reviewers must make explicit decisions.")
    anns=rows("SELECT a.*,t.source,t.status AS task_status FROM annotations a LEFT JOIN tasks t ON t.id=a.task_id ORDER BY a.id DESC")
    pending=[a for a in anns if a["status"]!="Approved"]
    if not pending: st.success("No annotations awaiting review."); return
    opts={f"Annotation #{a['id']} · task #{a['task_id']} · {a['label']} · {a['status']}":a for a in pending}
    a=opts[st.selectbox("Select annotation",list(opts))]
    st.write(f"Source: {a['source']} · Modality: {a['modality']} · Annotator: {a['annotator']}")
    st.write("Submitted label:",a["label"]); st.json(json.loads(a["payload_json"] or "{}"))
    reviewer=st.text_input("Reviewer ID","reviewer")
    decision=st.radio("Decision",["Approved","Changes requested","Escalate for adjudication"],horizontal=True)
    notes=st.text_area("Review rationale (required)")
    if st.button("Submit review",type="primary"):
        if not notes.strip(): st.error("A rationale is required for auditability.")
        else:
            add_review(a["task_id"],a["id"],reviewer,decision,notes)
            st.success("Review decision saved.")
    st.subheader("Review history")
    st.dataframe(pd.DataFrame(rows("SELECT * FROM reviews ORDER BY id DESC LIMIT 50")),use_container_width=True)
def analytics():
    header("Analytics & Reports","Operational metrics, traceable exports and a full audit trail.")
    m=metrics()
    c=st.columns(4)
    for col,(k,l) in zip(c,[("tasks","Tasks"),("annotations","Annotations"),("approved","Approved labels"),("reviews","Reviews")]): col.metric(l,m[k])
    for title,sql in [("Tasks","SELECT * FROM tasks ORDER BY id"),("Annotations","SELECT * FROM annotations ORDER BY id"),("Reviews","SELECT * FROM reviews ORDER BY id"),("Audit trail","SELECT * FROM audits ORDER BY id")]:
        with st.expander(title):
            df=pd.DataFrame(rows(sql)); st.dataframe(df,use_container_width=True)
            if not df.empty: st.download_button(f"Download {title} CSV",df.to_csv(index=False).encode(),file_name=title.lower().replace(" ","_")+".csv",mime="text/csv")
    if st.button("Export complete workbook (Excel)"):
        try:
            import io
            b=io.BytesIO()
            with pd.ExcelWriter(b,engine="openpyxl") as w:
                for name,sql in [("Tasks","SELECT * FROM tasks"),("Annotations","SELECT * FROM annotations"),("Reviews","SELECT * FROM reviews"),("Audit","SELECT * FROM audits")]:
                    pd.DataFrame(rows(sql)).to_excel(w,sheet_name=name,index=False)
            st.download_button("Download Excel workbook",b.getvalue(),file_name="goai_operations_report.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        except Exception as e: show_error(e)
