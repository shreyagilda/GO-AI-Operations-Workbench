import sqlite3, json, os
from pathlib import Path
from datetime import datetime, timezone
DB_PATH=os.getenv("GOAI_DB_PATH", str(Path(__file__).resolve().parent.parent/"data"/"goai.sqlite3"))
def conn():
    c=sqlite3.connect(DB_PATH, check_same_thread=False); c.row_factory=sqlite3.Row; return c
def init_db():
    Path(DB_PATH).parent.mkdir(parents=True,exist_ok=True)
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, modality TEXT NOT NULL, source TEXT, status TEXT NOT NULL DEFAULT 'Needs review', result_json TEXT, created_at TEXT NOT NULL, created_by TEXT DEFAULT 'operator');
        CREATE TABLE IF NOT EXISTS annotations(id INTEGER PRIMARY KEY, task_id INTEGER, modality TEXT, label TEXT NOT NULL, payload_json TEXT, annotator TEXT, status TEXT DEFAULT 'Draft', created_at TEXT, FOREIGN KEY(task_id) REFERENCES tasks(id));
        CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, task_id INTEGER, annotation_id INTEGER, reviewer TEXT, decision TEXT, notes TEXT, created_at TEXT);
        CREATE TABLE IF NOT EXISTS audits(id INTEGER PRIMARY KEY, entity_type TEXT, entity_id INTEGER, action TEXT, actor TEXT, details TEXT, created_at TEXT);
        """)
def audit(entity, eid, action, details="", actor="operator"):
    with conn() as c: c.execute("INSERT INTO audits(entity_type,entity_id,action,actor,details,created_at) VALUES(?,?,?,?,?,?)",(entity,eid,action,actor,details,now()))
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def add_task(modality, source, result, status="Needs review"):
    with conn() as c:
        cur=c.execute("INSERT INTO tasks(modality,source,status,result_json,created_at) VALUES(?,?,?,?,?)",(modality,source,status,json.dumps(result,default=str),now()))
        tid=cur.lastrowid
    audit("task",tid,"created",f"{modality}: {source}"); return tid
def add_annotation(task_id, modality, label, payload, annotator):
    with conn() as c:
        cur=c.execute("INSERT INTO annotations(task_id,modality,label,payload_json,annotator,created_at) VALUES(?,?,?,?,?,?)",(task_id,modality,label,json.dumps(payload,default=str),annotator,now()))
        aid=cur.lastrowid
    audit("annotation",aid,"submitted",f"task={task_id}; label={label}",annotator); return aid
def add_review(task_id, annotation_id, reviewer, decision, notes):
    with conn() as c:
        c.execute("INSERT INTO reviews(task_id,annotation_id,reviewer,decision,notes,created_at) VALUES(?,?,?,?,?,?)",(task_id,annotation_id,reviewer,decision,notes,now()))
        if decision=="Approved": c.execute("UPDATE annotations SET status='Approved' WHERE id=?",(annotation_id,))
        elif decision=="Changes requested": c.execute("UPDATE annotations SET status='Changes requested' WHERE id=?",(annotation_id,))
    audit("annotation",annotation_id,"peer review",f"{decision}: {notes}",reviewer)
def rows(sql,args=()):
    with conn() as c: return [dict(x) for x in c.execute(sql,args).fetchall()]
def metrics():
    t=rows("SELECT * FROM tasks"); a=rows("SELECT * FROM annotations"); r=rows("SELECT * FROM reviews")
    accepted=sum(x["status"]=="Approved" for x in a)
    return {"tasks":len(t),"annotations":len(a),"approved":accepted,"pending":sum(x["status"]!="Approved" for x in a),"reviews":len(r),"tasks_pending":sum(x["status"]=="Needs review" for x in t)}
def seed_demo():
    if rows("SELECT id FROM tasks LIMIT 1"): return
    samples=[
      ("Image","demo/street_scene.jpg",{"model":"YOLOv8n","detections":[{"class":"car","confidence":0.91},{"class":"person","confidence":0.87}]},"Needs review"),
      ("Audio","demo/support_call.wav",{"model":"Whisper","segments":[{"start":0.0,"end":3.2,"text":"I need help with my order."}]},"Needs review"),
      ("Text","demo/customer_feedback.csv",{"model":"DistilBERT","label":"negative","confidence":0.84},"Needs review"),
      ("Video","demo/warehouse_clip.mp4",{"model":"YOLO tracking","frames_processed":12},"Needs review")]
    for mod,src,res,status in samples:
        tid=add_task(mod,src,res,status)
        add_annotation(tid,mod,"Needs verification",{"sample":True,"note":"Demo record; not a model inference."},"demo-annotator")
