"""Persistent management layer. Deterministic policies, no model or write tools."""
import json
import time

ROLES = {
    "chief_of_staff": "Coordinate priorities and escalate failures",
    "engineering": "Review repository evidence",
    "qa": "Validate evidence structure",
    "revenue": "Reserved for future authorized revenue tools",
    "growth": "Reserved for future authorized growth tools",
}
PRIORITIES = {"smartprobonoip": 100, "MeetopiaAPP": 90, "ChessUniverseV2": 90,
              "show-your-hand": 80, "theRounders": 70, "venturestudio": 60}

def init(c):
    c.executescript("""
    CREATE TABLE IF NOT EXISTS agents(id TEXT PRIMARY KEY, mission TEXT NOT NULL, enabled INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS assignments(task_id INTEGER PRIMARY KEY, agent_id TEXT NOT NULL, priority INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS memory(task_id INTEGER PRIMARY KEY, repo TEXT NOT NULL, evidence TEXT NOT NULL, verified_at REAL NOT NULL);
    CREATE TABLE IF NOT EXISTS escalations(task_id INTEGER PRIMARY KEY, reason TEXT NOT NULL, created_at REAL NOT NULL);
    """)
    for role, mission in ROLES.items():
        c.execute("INSERT OR IGNORE INTO agents VALUES(?,?,?)", (role, mission, int(role in ("chief_of_staff","engineering","qa"))))
    c.commit()

def delegate(c):
    for i, repo in c.execute("SELECT id,repo FROM tasks WHERE kind='repo_review' AND state='queued'").fetchall():
        c.execute("INSERT OR IGNORE INTO assignments VALUES(?,?,?)", (i,"engineering",PRIORITIES.get(repo,0)))
    c.commit()

def reconcile(c):
    for i,repo,state,raw in c.execute("""SELECT t.id,t.repo,t.state,t.evidence FROM tasks t
        WHERE t.state IN ('done','failed') AND NOT EXISTS(SELECT 1 FROM memory m WHERE m.task_id=t.id)
        AND NOT EXISTS(SELECT 1 FROM escalations e WHERE e.task_id=t.id)""").fetchall():
        try:
            if state != "done": raise ValueError("worker exhausted retries")
            data=json.loads(raw)
            if data.get("source","").lower().rstrip("/") != ("https://github.com/BTheCoderr/"+repo).lower():
                raise ValueError("source mismatch")
            if not isinstance(data.get("checked_at"),str) or not data["checked_at"]:
                raise ValueError("missing timestamp")
            for key in ("open_pr_sample","open_issue_sample"):
                if not isinstance(data.get(key),list): raise ValueError("invalid sample")
                for item in data[key]:
                    if not isinstance(item.get("number"),int) or not item.get("url","").lower().startswith(("https://github.com/BTheCoderr/"+repo+"/").lower()):
                        raise ValueError("invalid item")
            c.execute("INSERT INTO memory VALUES(?,?,?,?)",(i,repo,raw,time.time()))
        except (ValueError,TypeError,AttributeError) as exc:
            c.execute("INSERT INTO escalations VALUES(?,?,?)",(i,str(exc),time.time()))
    c.commit()

def report(c):
    return {"agents":c.execute("SELECT id,mission,enabled FROM agents ORDER BY id").fetchall(),
            "assignments":c.execute("SELECT agent_id,count(*) FROM assignments GROUP BY agent_id").fetchall(),
            "validated_evidence_count":c.execute("SELECT count(*) FROM memory").fetchone()[0],
            "recent_escalations":c.execute("SELECT task_id,reason FROM escalations ORDER BY created_at DESC LIMIT 20").fetchall()}
