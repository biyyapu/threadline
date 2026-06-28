# Threadline

**A context layer for business requirements.** Meeting notes go in. Structured, searchable, permanent knowledge comes out.

## Why I built this

Every Business Analyst has lived this problem: a sprint planning call happens, a stakeholder mentions a KPI, someone says "the system must support X," an action item gets assigned out loud — and then it all evaporates into someone's personal notes app, never to be searched again. The next person who needs that context has to either remember it, dig through a transcript, or ask again.

That's the same failure mode [Nessie](https://www.workatastartup.com/companies/entangl) solves for AI conversations, just one layer up the stack: reasoning and decisions that should compound instead disappear after every session. I wanted to prove I could ship something real toward that thesis, in a domain I actually know — requirements gathering — rather than just talk about it.

So: Threadline takes raw meeting notes, Slack threads, or requirements docs and automatically extracts **requirements, action items (with owners), KPIs, and stakeholders** into a structured, searchable knowledge base. No manual tagging. No re-reading old transcripts. The thinking compounds instead of evaporating.

## What it actually does

1. Paste in raw text (a meeting transcript, a Slack thread, a requirements doc).
2. Threadline parses it and extracts four structured knowledge types:
   - **Requirements** ("the system must/should...")
   - **Action items**, with owner detection where a name precedes a modal verb ("Daniel will own...")
   - **KPIs / metrics** (percentages, dollar amounts, SLA/KPI keywords)
   - **Stakeholders** mentioned in the text
3. Everything is stored in SQLite and instantly searchable across every past entry — so six months of scattered meeting notes become one queryable knowledge base.

## Tech stack

- **Backend:** Python, FastAPI, SQLite
- **Frontend:** vanilla HTML/CSS/JS (no build step, no framework — deliberately simple so the whole thing runs with `pip install` and nothing else)
- **Tests:** pytest, covering the core extraction logic

## Architecture note: where AI plugs in

The current extraction engine (`app/extractor.py`) is a fast, dependency-free **rule-based v1** — regex and heuristics, zero API keys, zero cost, runs instantly. It's intentionally built behind a small `Extractor` interface so a real LLM backend (Claude, GPT-4, etc.) can be dropped in as a second implementation with **zero changes** to the API or frontend — see the `LLMExtractor` stub at the bottom of `extractor.py` for exactly where that seam is.

I didn't wire up a live LLM call for this submission since shipping a public repo with an embedded API key isn't appropriate — but the prompt is sketched in the stub, and swapping it in is a one-line change in `main.py`. Known limitations of the v1 heuristic (e.g., occasionally flagging a doc title as a "stakeholder") are exactly the kind of thing an LLM-backed v2 would fix immediately — which is part of why I built v1 as rule-based first: it's the fastest way to validate the product shape before paying for a smarter (and slower) extraction backend.

## Running it locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open `http://localhost:8000`. Two sample transcripts are in `sample_transcripts/` if you want to see it work without writing your own meeting notes — just paste their contents into the ingest box.

## Running the tests

```bash
pytest tests/ -v
```

## What I'd build next

- Swap in the `LLMExtractor` for materially better extraction quality (better entity resolution, intent classification, summarization)
- Slack/Zoom/Google Meet integrations so transcripts flow in automatically instead of being pasted
- Team-level sharing and permissions, so a knowledge card created in one meeting is visible to everyone who needs it later
- Lightweight ontology over time — same idea Nessie is building, applied to structured business requirements instead of raw AI conversation traces

---

Built by Vaishmitha Reddy Biyyapu — [LinkedIn](https://www.linkedin.com/in/vaishmithareddy-b-2a0918194)
