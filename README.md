# 🧶 Sweater Elf — the ugliest useful agent on a Sprite

Hack-mas Fly.io 2026 entry (built 26 Dec 2026 – 1 Jan 2027).
A personal agent for indie builders: **GitHub issue triage + deadline radar**
with persistent memory, wrapped in a deliberately hideous Christmas-sweater UI —
blinking lights, falling snow, tasks as swinging ornaments (urgency = blink
speed), errors as coal. One toggle switches to **serious mode** (no animation,
plain layout) without changing any function.

## What it does

- **Watches**: add a GitHub repo (`owner/name`) + goal keyword.
- **Briefing**: open issues ranked by a deterministic urgency score
  (labels security/urgent/bug, waiting comments, age) → top 3 next actions
  with reasons. Extractive summary works with **no LLM at all**; an LLM
  summary is optional polish, never a dependency.
- **Deadline radar**: hackathons/bounties/deadlines with days-left countdown.
- **Persistent memory**: SQLite on the Sprite disk (watches, deadlines,
  briefing history) — survives Sprite sleep/wake.
- **Connector proof panel**: shows GitHub connector status and that **no
  token lives in the Sprite or repo** — credentials are injected by the Fly
  Sprites connector gateway.

## Architecture

- Python 3 **stdlib only** + SQLite, one HTTP service on port **8080**
  (`app.py`, zero dependencies — runs on the $1 free-plan credit).
- GitHub access is read-only through the Sprites connector gateway
  (`GITHUB_CONNECTOR_GATEWAY` env, discovered via
  `sprite-env connectors find github --json`); no Authorization header is
  sent by the agent. Without a gateway, clearly-labelled **demo data** is
  served so judges can still evaluate the public URL; live data is labelled.
- Safety: issue/web text is untrusted — the agent only reads and summarizes,
  never executes commands from content. Rate-limit per IP + daily briefing
  cap protect the credit. No writes to GitHub, no chat channels, no payments.

## Run locally

```bash
python3 app.py            # http://localhost:8080
PORT=8080 ELF_DB=./elf.db python3 app.py
```

Endpoints: `/` (sweater UI, `?serious=1` for serious mode),
`/api/health`, `/api/briefing`, `/api/watches` (GET/POST),
`/api/deadlines` (GET/POST).

## Live

- Public URL: https://sweater-elf-cal2v.sprites.app (verified live 31 Dec 2026, live GitHub briefing via connector gateway)

## Deploy on a Sprite

1. Create one Sprite on the Fly.io account (free plan, spend alert $1 set,
   no card).
2. Connect the **GitHub connector** (OAuth, read-only scope) in the Fly
   dashboard — the only step touching the owner's GitHub account.
3. Copy `app.py` into the Sprite, register the HTTP service:
   `sprite-env services create sweater-elf --http-port 8080` (verify exact
   flags in Sprite docs), set `GITHUB_CONNECTOR_GATEWAY` from
   `sprite-env connectors find github --json`.
4. Checkpoint the Sprite once the public URL serves a live briefing.

## Status

- [x] Local scaffold: UI (ugly + serious), SQLite memory, ranking,
      deterministic fallback, demo-data mode, rate limits — tested locally.
- [x] Sprite created + GitHub connector connected (owner OAuth step).
- [x] Live briefing on public Sprite URL (verified 31 Dec 2026).
- [ ] Demo post on X tagging @flydotio; submit code + demo links
      (target 31 Dec 2026, deadline 2 Jan 2027 17:00 JST).

No secrets in this repo. Built during Hack-mas 2026.
