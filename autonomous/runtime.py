"""Local, single-worker autonomous runtime. Python 3.11+, stdlib only."""
import os, sqlite3, json, time, urllib.request, urllib.parse, argparse
from datetime import datetime, timezone
import management
import planner
import policy
REPOS=("venturestudio","smartprobonoip","MeetopiaAPP","ChessUniverseV2","theRounders","show-your-hand")
def db(path):
    c=sqlite3.connect(path, timeout=30)
    c.executescript("""CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, kind TEXT NOT NULL, repo TEXT NOT NULL, slot INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'queued', attempts INTEGER DEFAULT 0, next_at REAL DEFAULT 0, evidence TEXT, UNIQUE(kind,repo,slot));
    CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, at REAL, task_id INTEGER, event TEXT, detail TEXT);
    CREATE TABLE IF NOT EXISTS control(key TEXT PRIMARY KEY,value TEXT);
    INSERT OR IGNORE INTO control VALUES('paused','0');""")
    management.init(c)
    planner.init(c)
    return c
def event(c,i,name,detail=""):
    c.execute("INSERT INTO events(at,task_id,event,detail) VALUES(?,?,?,?)",(time.time(),i,name,detail))
def schedule(c,now):
    for repo in REPOS:
        c.execute("INSERT OR IGNORE INTO tasks(kind,repo,slot) VALUES('repo_review',?,?)",(repo,int(now//3600)))
    c.commit()
def github(repo,resource):
    policy.require(policy.Request(action='monitor_infrastructure'))
    if repo not in REPOS or resource not in ("","/pulls?state=open&per_page=10","/issues?state=open&per_page=10"):
        raise ValueError("not allowlisted")
    url="https://api.github.com/repos/BTheCoderr/"+urllib.parse.quote(repo,safe="")+resource
    headers={"Accept":"application/vnd.github+json","User-Agent":"venturestudio-runtime"}
    token=os.getenv("GITHUB_READ_TOKEN")
    if token: headers["Authorization"]="Bearer "+token
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=15) as response:
        return json.load(response)
def review(repo):
    meta=github(repo,"")
    prs=github(repo,"/pulls?state=open&per_page=10")
    issues=github(repo,"/issues?state=open&per_page=10")
    return {"source":meta["html_url"],"checked_at":datetime.now(timezone.utc).isoformat(),"default_branch":meta["default_branch"],"open_pr_sample":[{"number":p["number"],"url":p["html_url"]} for p in prs],"open_issue_sample":[{"number":i["number"],"url":i["html_url"]} for i in issues if "pull_request" not in i],"sample_limit":10}
def tick(c,handler=review,now=None):
    now=time.time() if now is None else now
    c.execute("BEGIN IMMEDIATE")
    if c.execute("SELECT value FROM control WHERE key='paused'").fetchone()[0]=="1":
        c.commit(); return False
    row=c.execute("SELECT t.id,t.repo,t.attempts FROM tasks t JOIN assignments a ON a.task_id=t.id JOIN agents g ON g.id=a.agent_id WHERE t.state='queued' AND t.next_at<=? AND g.enabled=1 ORDER BY t.slot DESC,a.priority DESC,t.id LIMIT 1",(now,)).fetchone()
    if not row: c.commit(); return False
    i,repo,attempts=row
    c.execute("UPDATE tasks SET state='running',attempts=attempts+1,next_at=? WHERE id=?",(now+120,i))
    event(c,i,"claimed"); c.commit()
    try:
        evidence=handler(repo)
        if not evidence.get("source") or not evidence.get("checked_at"): raise ValueError("missing evidence")
        c.execute("UPDATE tasks SET state='done',evidence=? WHERE id=?",(json.dumps(evidence),i))
        event(c,i,"completed")
    except Exception as exc:
        state="failed" if attempts>=2 else "queued"
        c.execute("UPDATE tasks SET state=?,next_at=? WHERE id=?",(state,now+60*2**attempts,i))
        event(c,i,"error",type(exc).__name__)
    c.commit(); return True
def main():
    p=argparse.ArgumentParser(); p.add_argument("command",choices=["run","once","status","pause","resume"]); p.add_argument("--db",default="runtime.sqlite3"); a=p.parse_args()
    c=db(a.db)
    if a.command in ("pause","resume"):
        c.execute("UPDATE control SET value=? WHERE key='paused'",("1" if a.command=="pause" else "0",)); c.commit(); return
    if a.command=="status":
        print(json.dumps({"plans":c.execute("SELECT slot,state,detail FROM plans ORDER BY slot DESC LIMIT 10").fetchall(),"proposals":c.execute("SELECT id,repo,kind,rationale,state FROM proposals ORDER BY id DESC LIMIT 20").fetchall(),"management":management.report(c),"paused":c.execute("SELECT value FROM control WHERE key='paused'").fetchone()[0],"tasks":c.execute("SELECT state,count(*) FROM tasks GROUP BY state").fetchall(),"recent":c.execute("SELECT repo,state,evidence FROM tasks ORDER BY id DESC LIMIT 6").fetchall()},indent=2)); return
    while True:
        now=time.time()
        # Recover interrupted work after lease expires; run only one worker.
        c.execute("UPDATE tasks SET state=CASE WHEN attempts>=3 THEN 'failed' ELSE 'queued' END WHERE state='running' AND next_at<=?",(now,)); c.commit()
        schedule(c,now)
        management.delegate(c)
        tick(c)
        management.reconcile(c)
        if os.getenv('OLLAMA_MODEL'): planner.plan(c)
        if a.command=="once": break
        time.sleep(10)
if __name__=="__main__": main()
