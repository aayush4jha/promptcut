# Promptcut

Prompt-driven AI video editor for D2C ad campaigns. Describe the ad. Ship the whole campaign.

**Positioning:** ₹10L per campaign package. 5-day SLA. Replaces ₹15-30L agency engagements. D2C beauty beachhead. India-first.

**Stack:** 100% free tier. Gemini (Veo 3 + 2.5 Pro/Flash + Imagen-class) for intelligence and generation, edge-tts for voiceover, Pexels for stock b-roll, a local royalty-free library for music, FFmpeg for assembly.

---

## What's in this repo

```
promptcut/
├── api/                  FastAPI backend
│   ├── main.py           Entry point
│   ├── config.py         Env-driven settings
│   ├── db.py             SQLite storage (brands / projects / assets / jobs)
│   ├── models/           Pydantic schemas (ParsedBrief, EDL, Shot, AudioTrack)
│   ├── prompts/          Versioned LLM prompts (brief parser, shot planner)
│   ├── services/         Core pipeline
│   │   ├── brief_parser.py     brief text → ParsedBrief   (Gemini 2.5 Flash)
│   │   ├── shot_planner.py     ParsedBrief → EDL          (Gemini 2.5 Pro)
│   │   ├── asset_router.py     Shot → resolved asset file
│   │   ├── video_gen.py        Veo 3 → Veo 3 Fast → Pexels stock
│   │   ├── still_gen.py        Gemini image (gemini-2.5-flash-image)
│   │   ├── voiceover.py        edge-tts (no key, Microsoft neural voices)
│   │   ├── music.py            Local royalty-free library picker
│   │   ├── stock.py            Pexels b-roll
│   │   ├── assembly.py         FFmpeg timeline → MP4 per aspect ratio
│   │   ├── variants.py         base EDL → 15+ variants
│   │   ├── pipeline.py         End-to-end orchestrator
│   │   └── storage.py          R2/S3 upload (unused on free stack)
│   ├── routes/           HTTP routes (projects, assets, jobs, brief)
│   ├── assets/music/     Drop-in royalty-free music beds by mood
│   └── evals/            Eval sets + runners
│
├── web/                  Next.js 15 + Tailwind editor
│   ├── app/
│   │   ├── page.tsx                Cinematic landing page
│   │   ├── editor/new/page.tsx     Create a project
│   │   └── editor/[projectId]/     The editor
│   ├── components/EditorShell.tsx  3-pane editor + timeline + prompt bar
│   └── lib/api.ts                  Typed API client
│
├── scripts/dev.sh        One-shot dev launcher
├── .env.example          All environment variables
└── docs/
    ├── edl-schema.md     The EDL format
    └── backlog.md        What we're building next
```

## Prerequisites

- **Python 3.11+**
- **Node 20+**
- **FFmpeg** (`brew install ffmpeg`)
- **One free API key** (Gemini). Everything else is optional.

## API keys

The only key you need to boot is `GEMINI_API_KEY` — free at https://aistudio.google.com/apikey.

| Key | What it powers | Required? | Where |
|---|---|---|---|
| `GEMINI_API_KEY` | Brief parse, shot plan, video gen (Veo 3), still gen | **Yes** | aistudio.google.com/apikey |
| `PEXELS_API_KEY` | Stock b-roll + fallback when Veo daily quota is exhausted | Recommended | pexels.com/api |
| `GROQ_API_KEY` | Whisper ASR for captions | Optional | console.groq.com |

No key needed for:
- **Voiceover** — edge-tts hits Microsoft's public TTS endpoint
- **Music** — picked from local files you drop into `api/assets/music/<mood>/`
- **Assembly** — local FFmpeg

## Quick start

```bash
git clone <your fork> promptcut
cd promptcut
cp .env.example .env
# Set GEMINI_API_KEY in .env. Everything else is optional.

./scripts/dev.sh
```

Then open <http://localhost:3000> (the dev script launches Next on 3000 and the API on 8000).

## Manual start

**Backend:**
```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd web
npm install --legacy-peer-deps
npm run dev
```

## The first render

1. Open <http://localhost:3000>
2. Click **"Open the editor"**
3. Name your campaign, paste a brief (one-click example briefs included)
4. In the editor, click **"Generate first cut"**
5. Watch the pipeline run (≈3-6 minutes for a 15-sec ad on Veo 3)
6. Preview the master, click through the timeline shots, download variants

## What the pipeline does for each render

1. **Parse brief** (Gemini 2.5 Flash, JSON mode) → ParsedBrief
2. **Plan shots** (Gemini 2.5 Pro) → EDL with shot-by-shot composition prompts
3. **Resolve assets in parallel** → user uploads where applicable, Veo 3 generation for custom shots, Pexels for stock b-roll
4. **Synthesize voiceover** (edge-tts) — defaults to `en-IN-NeerjaNeural`; switch to `hi-IN-SwaraNeural` or any other Microsoft neural voice via the voice selector
5. **Pick music** — picks a random bed from `api/assets/music/<mood>/`. Renders with VO-only if the library is empty.
6. **Assemble** (FFmpeg) — normalized clips, platform crop, captions burned in, audio mix
7. **Variant fan-out** — hook/CTA/music/aspect variants (15+ variants per campaign)
8. **Deliver** — files mounted at `/files/*` for the editor to preview + download

## Music library

Drop `.mp3` / `.wav` / `.m4a` files into:

```
api/assets/music/
├── upbeat/
├── chill/
├── cinematic/
├── emotional/
├── corporate/
└── tense/
```

The shot planner infers mood from the brief, and `music.py` picks one bed at random from the matching folder. If a folder is empty it falls back to any non-empty one; if the whole library is empty the render still ships, VO-only.

Free sources (CC0 / commercial-use OK):

- https://freepd.com
- https://pixabay.com/music
- https://www.chosic.com/free-music

60–90 second beds work best. FFmpeg trims and fades to EDL length.

## Video quality ladder

Veo 3 free tier has a small daily quota. When a shot request fails that quota, the pipeline automatically steps down:

1. **Veo 3** (`veo-3.0-generate-preview`) — primary, highest quality
2. **Veo 3 Fast** (`veo-3.0-fast-generate-preview`) — same model family, lower latency
3. **Pexels stock** — commercial-use footage matched to the shot's prompt

Each `VideoShotResult` carries a `provider` tag so the editor UI can label which shots came from where.

## Development loop

- **Change a prompt:** `api/prompts/*.txt` — hot-reloaded on next request
- **Change a schema:** `api/models/*.py` — Pydantic enforces on API boundary
- **Change a service:** `api/services/*.py` — uvicorn auto-reloads
- **Change UI:** `web/app/` or `web/components/` — Next.js HMR

## Evaluation

```bash
cd api
source .venv/bin/activate
python -m evals.run_brief_evals
```

Runs 5 real D2C brief test cases, prints pass/fail per expected field. Target: 5/5 before running real client briefs.

## Architecture decisions

- **SQLite in M1** — zero setup, fast. Migrate to Postgres (Supabase) once multi-user hits.
- **Local filesystem for assets in M1** — moved to R2 behind a feature flag by M2.
- **FFmpeg via subprocess, not a Python wrapper** — simpler debugging.
- **FastAPI BackgroundTasks for jobs** — upgrade to Celery/RQ only when job queue depth > 10.
- **No auth yet** — single-tenant M1. Clerk or Supabase Auth in M2 before public SaaS.
- **Free-tier-only stack** — Gemini + edge-tts + Pexels + FFmpeg lets M1 ship at ₹0 marginal cost per render. Paid providers (ElevenLabs for cloned brand voices, Suno for custom music, Fal for Veo-at-scale) slot back in behind flags when revenue starts.

## Where we're going

See [`docs/backlog.md`](docs/backlog.md) for the P1-P4 feature roadmap.

Immediate next sprint (M2 week 1):
- Shot-level regeneration from the inspector panel
- Prompt-driven refine iteration ("make cuts 20% faster" that actually re-plans)
- Reference-video vibe ingest (paste a URL → style profile)
- R2 upload + CDN for outputs
- Brand profile persistence across projects

## License

Private. All rights reserved. © Promptcut 2026.
