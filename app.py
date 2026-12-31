#!/usr/bin/env python3
"""Sweater Elf — the ugliest useful agent on a Sprite.

Hack-mas Fly.io 2026 entry. Python stdlib + SQLite only.
Personal agent: GitHub issue triage + deadline radar, persistent memory,
deterministic ranking + extractive fallback summary (no LLM required).
Optional LLM summary via connector gateway if configured; never required.

Security: issue/web text is untrusted — read & summarize only, never execute.
No tokens in this process: GitHub access goes through the Fly Sprites
connector gateway (env GITHUB_CONNECTOR_GATEWAY), which injects credentials.
Without a gateway, clearly-labelled demo data is served.
"""
import html
import json
import os
import re
import sqlite3
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = int(os.environ.get("PORT", "8080"))
DB_PATH = os.environ.get("ELF_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "elf.db"))
GITHUB_GATEWAY = os.environ.get("GITHUB_CONNECTOR_GATEWAY", "").rstrip("/")
MAX_BRIEFINGS_PER_DAY = int(os.environ.get("ELF_MAX_BRIEFINGS_DAY", "50"))

# ---------------------------------------------------------------- storage
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS watches(
        id INTEGER PRIMARY KEY, repo TEXT UNIQUE NOT NULL,
        keyword TEXT DEFAULT '', created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS deadlines(
        id INTEGER PRIMARY KEY, title TEXT NOT NULL, due TEXT NOT NULL,
        url TEXT DEFAULT '', created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS briefings(
        id INTEGER PRIMARY KEY, created_at TEXT NOT NULL,
        source TEXT NOT NULL, payload TEXT NOT NULL);
    """)
    return conn

def seed_demo(conn):
    now = datetime.now(timezone.utc).isoformat()
    if conn.execute("SELECT COUNT(*) c FROM watches").fetchone()["c"] == 0:
        conn.execute("INSERT INTO watches(repo,keyword,created_at) VALUES(?,?,?)",
                     ("tamagoxx/sweater-elf", "hackathon", now))
    if conn.execute("SELECT COUNT(*) c FROM deadlines").fetchone()["c"] == 0:
        conn.executemany("INSERT INTO deadlines(title,due,url,created_at) VALUES(?,?,?,?)", [
            ("Hack-mas submit (internal target)", "2026-12-31", "https://fly.io/hackmas/", now),
            ("Hack-mas deadline (midnight PST)", "2027-01-02", "https://fly.io/hackmas/", now),
        ])
    conn.commit()

DEMO_ISSUES = [
    {"repo": "demo/elf-workshop", "number": 12, "title": "Sleigh deploy fails on cold start",
     "labels": ["bug", "urgent"], "comments": 9, "age_days": 6, "url": "#demo"},
    {"repo": "demo/elf-workshop", "number": 31, "title": "Add tinsel to the landing page",
     "labels": ["enhancement"], "comments": 2, "age_days": 20, "url": "#demo"},
    {"repo": "demo/reindeer-api", "number": 7, "title": "Security: carrot tokens leak in logs",
     "labels": ["security", "bug"], "comments": 14, "age_days": 2, "url": "#demo"},
    {"repo": "demo/reindeer-api", "number": 19, "title": "Docs: how to feed the reindeer",
     "labels": ["documentation"], "comments": 0, "age_days": 40, "url": "#demo"},
]

# ---------------------------------------------------------------- logic
LABEL_WEIGHT = {"security": 50, "urgent": 40, "bug": 30, "help wanted": 15,
                "enhancement": 5, "documentation": 2}

def rank_issue(issue):
    score = sum(LABEL_WEIGHT.get(str(l).lower(), 3) for l in issue.get("labels", []))
    score += min(issue.get("comments", 0), 20)
    score += min(issue.get("age_days", 0) // 7, 10)
    return score

def fetch_github_issues(repo):
    """Read-only via Sprites connector gateway. Returns None if unavailable."""
    if not GITHUB_GATEWAY or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        return None
    url = f"{GITHUB_GATEWAY}/repos/{repo}/issues?state=open&per_page=30"
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   "User-Agent": "sweater-elf"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
    except Exception:
        return None
    issues = []
    now = datetime.now(timezone.utc)
    for it in data:
        if "pull_request" in it:
            continue
        created = datetime.fromisoformat(it["created_at"].replace("Z", "+00:00"))
        issues.append({"repo": repo, "number": it["number"], "title": it["title"][:200],
                       "labels": [l["name"] for l in it.get("labels", [])],
                       "comments": it.get("comments", 0),
                       "age_days": max(0, (now - created).days),
                       "url": it.get("html_url", "")})
    return issues

def make_briefing(conn):
    watches = [dict(r) for r in conn.execute("SELECT * FROM watches ORDER BY id")]
    deadlines = [dict(r) for r in conn.execute("SELECT * FROM deadlines ORDER BY due")]
    issues, source = [], "demo"
    for w in watches:
        live = fetch_github_issues(w["repo"])
        if live is not None:
            issues += live
            source = "live-github-connector"
    if source == "demo":
        issues = list(DEMO_ISSUES)
    ranked = sorted(issues, key=rank_issue, reverse=True)
    actions = []
    for it in ranked[:3]:
        why = []
        hot = [l for l in it["labels"] if str(l).lower() in ("security", "urgent", "bug")]
        if hot:
            why.append("label " + "/".join(hot))
        if it["comments"]:
            why.append(f"{it['comments']} comments waiting")
        if it["age_days"] >= 7:
            why.append(f"open {it['age_days']}d")
        actions.append({**it, "score": rank_issue(it),
                        "reason": ", ".join(why) or "oldest open item"})
    today = datetime.now(timezone.utc).date()
    radar = []
    for d in deadlines:
        try:
            due = datetime.fromisoformat(d["due"]).date()
            radar.append({**d, "days_left": (due - today).days})
        except ValueError:
            continue
    # Deterministic extractive fallback summary — no LLM needed.
    if actions:
        top = actions[0]
        summary = (f"Elf says: {len(ranked)} open items across {len(watches)} watch(es). "
                   f"Start with {top['repo']}#{top['number']} \"{top['title']}\" ({top['reason']}).")
    else:
        summary = "Elf says: inbox zero. Suspicious. Drink cocoa."
    if radar:
        nxt = min(radar, key=lambda x: x["days_left"])
        summary += f" Nearest deadline: {nxt['title']} in {nxt['days_left']}d."
    payload = {"source": source, "summary": summary, "actions": actions,
               "radar": radar, "watches": watches,
               "connector": {"github": "connected" if GITHUB_GATEWAY else "not-connected (demo data)",
                             "gateway": (GITHUB_GATEWAY[:40] + "…") if GITHUB_GATEWAY else None,
                             "token_in_sprite": False}}
    conn.execute("INSERT INTO briefings(created_at,source,payload) VALUES(?,?,?)",
                 (datetime.now(timezone.utc).isoformat(), source, json.dumps(payload)))
    conn.commit()
    return payload

# ---------------------------------------------------------------- UI
def render_home(briefing, serious):
    esc = html.escape
    ornaments = ""
    for i, a in enumerate(briefing["actions"]):
        speed = max(0.3, 2.0 - a["score"] / 60)
        ornaments += f"""<div class="ornament o{i%4}" style="animation-duration:{speed:.2f}s">
          <b>{esc(a['repo'])}#{a['number']}</b> (score {a['score']})<br>
          {esc(a['title'])}<br><small>why: {esc(a['reason'])}</small></div>"""
    radar = "".join(
        f"<li>{'🎄' if d['days_left']>=0 else '🪨'} {esc(d['title'])} — "
        f"{d['days_left']}d left ({esc(d['due'])})</li>" for d in briefing["radar"])
    lights = "".join(f'<span class="bulb b{i%5}"></span>' for i in range(40))
    demo_banner = ('<div class="coal">DEMO DATA — GitHub connector not connected yet. '
                   'Live data will be labelled.</div>') if briefing["source"] == "demo" else \
                  '<div class="coal live">LIVE DATA via GitHub connector gateway. No token in this Sprite.</div>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sweater Elf — ugliest useful agent</title>
<style>
body{{font-family:"Comic Sans MS",cursive,sans-serif;background:repeating-linear-gradient(45deg,#7a0c0c 0 60px,#0c5a1e 60px 120px);
color:#fff8dc;margin:0;padding:16px;cursor:crosshair}}
h1{{text-shadow:3px 3px #0c5a1e,-3px -3px #7a0c0c;font-size:2.2em}}
.card{{background:rgba(20,60,20,.88);border:6px ridge gold;border-radius:18px;padding:16px;margin:14px 0}}
.bulb{{display:inline-block;width:14px;height:14px;border-radius:50%;margin:2px;animation:blink .8s infinite alternate}}
.b0{{background:red}}.b1{{background:gold;animation-delay:.2s}}.b2{{background:#0f0;animation-delay:.4s}}
.b3{{background:#0cf;animation-delay:.6s}}.b4{{background:#f0f;animation-delay:.1s}}
@keyframes blink{{from{{opacity:.25;transform:scale(.8)}}to{{opacity:1;transform:scale(1.25)}}}}
.ornament{{border:4px dashed gold;border-radius:50%/40%;padding:18px;margin:10px;display:inline-block;
vertical-align:top;max-width:300px;animation:swing 1.6s ease-in-out infinite alternate;background:#123d12}}
.o1{{background:#4d0d0d}}.o2{{background:#0d2a4d}}.o3{{background:#3d0d4d}}
@keyframes swing{{from{{transform:rotate(-2deg)}}to{{transform:rotate(2deg)}}}}
.coal{{background:#222;border:3px solid #555;padding:10px;border-radius:8px}}
.coal.live{{background:#0c5a1e}}
.snow{{position:fixed;top:-10px;animation:fall linear infinite;pointer-events:none}}
@keyframes fall{{to{{transform:translateY(110vh)}}}}
a{{color:gold}} input,button{{font:inherit;padding:6px;border-radius:8px}}
body.serious{{background:#f7f7f7;color:#111;font-family:system-ui,sans-serif;cursor:auto}}
body.serious .card,body.serious .ornament{{background:#fff;border:1px solid #ccc;border-radius:8px;animation:none}}
body.serious .bulb,body.serious .snow{{display:none}}
body.serious h1{{text-shadow:none;font-size:1.6em}} body.serious a{{color:#0645ad}}
</style></head><body class="{'serious' if serious else ''}">
<div>{lights}</div>
<h1>🧶 Sweater Elf 🎄</h1>
<p><i>the ugliest useful agent on a Sprite</i> — GitHub triage + deadline radar,
persistent memory, zero tokens in the Sprite.
<a href="/?serious={'0' if serious else '1'}">{'🎅 ugly mode' if serious else '🧑‍⚖️ serious mode'}</a></p>
{demo_banner}
<div class="card"><h2>📋 Today's briefing</h2><p>{esc(briefing['summary'])}</p>{ornaments or '<p>No actions. Cocoa time.</p>'}</div>
<div class="card"><h2>🛰️ Deadline radar</h2><ul>{radar or '<li>none</li>'}</ul>
<form method="post" action="/api/deadlines">
<input name="title" placeholder="deadline title" required>
<input name="due" type="date" required><button>hang it on the sweater</button></form></div>
<div class="card"><h2>👀 Watches</h2><ul>
{''.join(f"<li>{esc(w['repo'])} {esc(w['keyword'])}</li>" for w in briefing['watches'])}</ul>
<form method="post" action="/api/watches">
<input name="repo" placeholder="owner/name" required pattern="[\\w.-]+/[\\w.-]+">
<input name="keyword" placeholder="goal keyword"><button>watch it</button></form></div>
<div class="card"><h2>🔌 Connector proof</h2>
<p>GitHub connector: <b>{esc(briefing['connector']['github'])}</b> ·
token in Sprite: <b>no</b> · gateway: {esc(str(briefing['connector']['gateway']))}</p>
<p><a href="/api/briefing">/api/briefing</a> · <a href="/api/health">/api/health</a></p></div>
<script>
if(!document.body.classList.contains('serious')){{
 for(let i=0;i<40;i++){{const s=document.createElement('div');s.className='snow';s.textContent='❄';
 s.style.left=Math.random()*100+'vw';s.style.animationDuration=(4+Math.random()*6)+'s';
 s.style.fontSize=(10+Math.random()*18)+'px';document.body.appendChild(s);}}}}
</script></body></html>"""

# ---------------------------------------------------------------- HTTP
_hits = {}
def rate_ok(ip):
    now = time.time()
    hits = [t for t in _hits.get(ip, []) if now - t < 60]
    hits.append(now)
    _hits[ip] = hits
    return len(hits) <= 60

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not rate_ok(self.client_address[0]):
            return self.send_json({"error": "slow down, elf"}, 429)
        u = urlparse(self.path)
        conn = db(); seed_demo(conn)
        try:
            if u.path == "/api/health":
                return self.send_json({"ok": True, "agent": "sweater-elf",
                                       "connector": bool(GITHUB_GATEWAY)})
            if u.path == "/api/briefing":
                today = datetime.now(timezone.utc).date().isoformat()
                n = conn.execute("SELECT COUNT(*) c FROM briefings WHERE created_at LIKE ?",
                                 (today + "%",)).fetchone()["c"]
                if n >= MAX_BRIEFINGS_PER_DAY:
                    return self.send_json({"error": "daily briefing cap reached"}, 429)
                return self.send_json(make_briefing(conn))
            if u.path == "/api/watches":
                return self.send_json([dict(r) for r in conn.execute("SELECT * FROM watches")])
            if u.path == "/api/deadlines":
                return self.send_json([dict(r) for r in conn.execute("SELECT * FROM deadlines ORDER BY due")])
            if u.path == "/":
                serious = parse_qs(u.query).get("serious", ["0"])[0] == "1"
                body = render_home(make_briefing(conn), serious).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                return self.wfile.write(body)
            return self.send_json({"error": "coal for you (404)"}, 404)
        finally:
            conn.close()

    def do_POST(self):
        if not rate_ok(self.client_address[0]):
            return self.send_json({"error": "slow down, elf"}, 429)
        length = min(int(self.headers.get("Content-Length", 0)), 8192)
        raw = self.rfile.read(length).decode(errors="replace")
        if "application/json" in self.headers.get("Content-Type", ""):
            data = json.loads(raw or "{}")
        else:
            data = {k: v[0] for k, v in parse_qs(raw).items()}
        conn = db(); seed_demo(conn)
        now = datetime.now(timezone.utc).isoformat()
        try:
            if self.path == "/api/watches":
                repo = str(data.get("repo", "")).strip()
                if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
                    return self.send_json({"error": "repo must be owner/name"}, 400)
                conn.execute("INSERT OR IGNORE INTO watches(repo,keyword,created_at) VALUES(?,?,?)",
                             (repo, str(data.get("keyword", ""))[:80], now))
                conn.commit()
            elif self.path == "/api/deadlines":
                title, due = str(data.get("title", ""))[:120], str(data.get("due", ""))
                try:
                    datetime.fromisoformat(due)
                except ValueError:
                    return self.send_json({"error": "due must be YYYY-MM-DD"}, 400)
                if not title:
                    return self.send_json({"error": "title required"}, 400)
                conn.execute("INSERT INTO deadlines(title,due,url,created_at) VALUES(?,?,?,?)",
                             (title, due, str(data.get("url", ""))[:200], now))
                conn.commit()
            else:
                return self.send_json({"error": "coal for you (404)"}, 404)
        finally:
            conn.close()
        if "application/json" in self.headers.get("Content-Type", ""):
            return self.send_json({"ok": True})
        self.send_response(303); self.send_header("Location", "/"); self.end_headers()

if __name__ == "__main__":
    conn = db(); seed_demo(conn); conn.close()
    print(f"Sweater Elf on :{PORT} (db={DB_PATH}, connector={'on' if GITHUB_GATEWAY else 'demo'})")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
