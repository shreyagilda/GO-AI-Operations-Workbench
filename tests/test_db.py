import tempfile, os
from goai import db

def test_task_annotation_review_and_metrics(monkeypatch):
    path=tempfile.mktemp(suffix='.sqlite3')
    monkeypatch.setattr(db,'DB_PATH',path)
    db.init_db()
    tid=db.add_task('Text','unit-test',{'label':'positive'})
    aid=db.add_annotation(tid,'Text','positive',{},'tester')
    db.add_review(tid,aid,'reviewer','Approved','Matches source')
    m=db.metrics()
    assert m['tasks']==1 and m['annotations']==1 and m['approved']==1 and m['reviews']==1
    os.remove(path)
