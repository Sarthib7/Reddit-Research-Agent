# CLAUDE.md — Reddit Research Agent Build Instructions

> **This file tells Claude Code HOW to build the project. The PRD (`PRD_REDDIT_RESEARCH_AGENT.md`) tells it WHAT to build.**
> Read the PRD first, then follow these instructions.

---

## Ground Rules

1. **Read the PRD fully before writing any code.** Every data model, endpoint, CLI command, and service method is specified there.
2. **Build incrementally.** Follow the phase order below. Do NOT scaffold the entire project at once.
3. **Test each phase before moving to the next.** Every service should have at least basic unit tests.
4. **Use the exact tech stack from the PRD.** Do not substitute libraries (e.g., don't swap Typer for argparse, don't swap diskcache for Redis).
5. **Pydantic models are the single source of truth.** CLI, API, storage, and export all share the same models from `models/`.
6. **Async everywhere.** Use `async/await` throughout. Async PRAW, async Ollama client, httpx for any HTTP calls.
7. **No over-engineering.** This is a CLI tool first. Keep it simple. No Docker, no Kubernetes, no message queues.

---

## Build Order (4 Phases)

### Phase 1: Foundation (build this first)

**Goal:** Project skeleton, config, models, and storage — the agent can be installed and configured but doesn't do anything yet.

```
1. Initialize project structure (pyproject.toml, src layout, __init__.py files)
2. Implement core/config.py (pydantic-settings, load .env)
3. Implement core/exceptions.py (custom exceptions)
4. Implement ALL Pydantic models (models/reddit.py, models/analysis.py, models/research.py)
5. Implement storage/database.py (SQLite schema creation, CRUD operations)
6. Implement storage/cache.py (diskcache wrapper with TTL)
7. Implement storage/export.py (JSON/CSV export from Pydantic models)
8. Write .env.example
9. Write tests for models and storage
```

**Verify:** `python -c "from reddit_research_agent.core.config import Settings; print(Settings())"` should load config from .env.

### Phase 2: Reddit Data Collection

**Goal:** The agent can search Reddit, fetch posts/comments, discover subreddits, and store everything in SQLite.

```
1. Implement services/reddit.py (Async PRAW wrapper)
   - search_posts(): search by keyword across subreddits
   - fetch_comments(): get comments for a post (with depth limit)
   - discover_subreddits(): find relevant subreddits for a topic
   - get_subreddit_info(): metadata for a subreddit
2. Add rate limit handling with Tenacity (retry decorator)
3. Integrate diskcache into reddit service (cache search results, subreddit metadata)
4. Wire up basic CLI commands via Typer:
   - `reddit-research search --topic "..." --subreddits "..." --limit N`
   - `reddit-research discover --topic "..."`
   - `reddit-research export --job-id "..." --format json`
   - `reddit-research config show`
   - `reddit-research config validate`
   - `reddit-research cache stats`
   - `reddit-research cache clear`
5. Write integration tests (these require Reddit API credentials, mark with @pytest.mark.integration)
```

**Verify:** `reddit-research search --topic "python frameworks" --limit 10` should return posts and store them in SQLite.

### Phase 3: Analysis & Reports

**Goal:** The agent can analyze collected data (sentiment, trends) and generate structured markdown reports — all without any LLM.

```
1. Implement services/analysis.py
   - analyze_sentiment(): VADER sentiment scoring
   - analyze_batch_sentiment(): batch processing
   - detect_trends(): group posts by time interval, compute aggregates
   - extract_key_opinions(): top comments by score
   - compute_subreddit_breakdown(): per-subreddit stats
2. Implement services/report.py
   - generate_report(): full markdown report from template
   - Template sections: header, executive summary, key findings, sentiment breakdown,
     trend analysis, subreddit breakdown, top opinions, methodology
   - The template-based report should work with ZERO LLM — just structured data filling
3. Wire up CLI commands:
   - `reddit-research analyze --job-id "..." --sentiment --trends`
   - `reddit-research report --job-id "..." --output report.md`
   - `reddit-research research --topic "..." --depth quick|standard|deep`
     (this is the full pipeline: search → analyze → report)
4. Write unit tests for analysis service (mock Reddit data, test sentiment scoring, trend detection)
```

**Verify:** `reddit-research research --topic "mechanical keyboards" --depth quick` should produce a complete markdown report file.

### Phase 4: LLM Enhancement & API Mode

**Goal:** Optional LLM integration (Ollama/Claude) for better summaries, plus FastAPI server mode.

```
1. Implement services/llm.py
   - Abstract base: LLMProvider with summarize_posts(), generate_analysis(), generate_report_section()
   - OllamaProvider: uses `ollama.AsyncClient`
   - ClaudeProvider: uses `anthropic.AsyncAnthropic`
   - NoneProvider: returns empty strings (graceful no-op)
   - Provider selection based on REDDIT_AGENT_LLM_PROVIDER env var
2. Integrate LLM service into report.py
   - If LLM available: enhance executive summary, key findings, trend narrative
   - If no LLM: fall back to template-based report (Phase 3 behavior)
3. Implement api/app.py (FastAPI app factory)
4. Implement api/routes.py (REST endpoints from PRD section 8)
5. Wire up CLI: `reddit-research serve --port 8000`
6. Write tests for LLM service (mock Ollama/Claude responses)
```

**Verify:** `reddit-research serve --port 8000` then `curl http://localhost:8000/docs` should show OpenAPI docs.

---

## Implementation Guidelines

### Async PRAW Usage

```python
import asyncpraw

async def get_reddit_client(config: Settings) -> asyncpraw.Reddit:
    return asyncpraw.Reddit(
        client_id=config.reddit_client_id,
        client_secret=config.reddit_client_secret.get_secret_value(),
        username=config.reddit_username,
        password=config.reddit_password.get_secret_value(),
        user_agent=config.reddit_user_agent,
    )

# IMPORTANT: Always use async context manager
async with await get_reddit_client(config) as reddit:
    subreddit = await reddit.subreddit("python")
    async for submission in subreddit.search(query, limit=limit):
        # process submission
```

### VADER Sentiment Pattern

```python
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text: str) -> SentimentResult:
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]
    label = "positive" if compound > 0.05 else "negative" if compound < -0.05 else "neutral"
    return SentimentResult(
        compound=compound,
        positive=scores["pos"],
        negative=scores["neg"],
        neutral=scores["neu"],
        label=label,
    )
```

### Job ID Generation

Use UUID4 truncated to 8 chars for human-friendly job IDs:

```python
import uuid
job_id = uuid.uuid4().hex[:8]  # e.g., "a1b2c3d4"
```

### Research Depth Presets

The `--depth` flag maps to these defaults:

| Depth | max_posts | max_comments_per_post | subreddits | time_filter |
|-------|-----------|----------------------|------------|-------------|
| quick | 25 | 10 | auto-discover (top 3) | week |
| standard | 100 | 50 | auto-discover (top 5) | month |
| deep | 250 | 100 | auto-discover (top 10) | year |

### CLI Output with Rich

Use `rich` for all CLI output — tables, progress bars, status spinners:

```python
from rich.console import Console
from rich.progress import Progress
from rich.table import Table

console = Console()

with Progress() as progress:
    task = progress.add_task("Collecting posts...", total=max_posts)
    # ...
    progress.update(task, advance=1)
```

### Error Handling Pattern

```python
from reddit_research_agent.core.exceptions import (
    RedditAPIError,
    RateLimitExceeded,
    SubredditNotFound,
    ResearchJobError,
)

# In services — raise specific exceptions
# In CLI — catch and display friendly error messages with console.print("[red]Error: ...[/red]")
# In API — use FastAPI exception handlers to return proper HTTP status codes
```

---

## File Naming Conventions

- All Python files: `snake_case.py`
- All test files: `test_<module_name>.py`
- Config files: `.env`, `.env.example`
- Output reports: `{topic_slug}_{job_id}_{timestamp}.md`
- Export files: `{job_id}_posts.json`, `{job_id}_posts.csv`, `{job_id}_comments.json`, `{job_id}_comments.csv`

---

## What NOT to Build (v1 Scope)

- No Docker / containerization
- No web UI / dashboard
- No real-time streaming / monitoring
- No Reddit write operations (posting, commenting)
- No multi-user auth
- No Masumi/Sokosumi integration (just keep the architecture clean for it)
- No async task queue (Celery, etc.) — jobs run synchronously in CLI, async in API mode with simple in-memory tracking
- No external database (Postgres, etc.) — SQLite only

---

## Dependencies Quick Reference

```
# Core (always installed)
asyncpraw, typer, pydantic, pydantic-settings, vaderSentiment, textblob
diskcache, tenacity, httpx, rich, python-dotenv

# Optional: API mode
fastapi, uvicorn[standard]

# Optional: LLM - Ollama
ollama

# Optional: LLM - Claude
anthropic

# Dev
pytest, pytest-asyncio, ruff, mypy
```

---

## Pre-Flight Checklist (before starting)

- [ ] `.env` file exists with Reddit API credentials filled in
- [ ] Python 3.11+ installed
- [ ] (Optional) Ollama installed and running if using local LLM
- [ ] (Optional) Claude API key if using Claude for analysis

---

## Success Criteria

The agent is done when:

1. `reddit-research research --topic "any topic" --depth standard` produces a complete markdown report + JSON/CSV exports
2. `reddit-research serve --port 8000` starts a working API with all endpoints from the PRD
3. All services have unit tests passing
4. The agent works with zero LLM configuration (VADER + templates only)
5. Adding `--llm-provider ollama` or `--llm-provider claude` enhances report quality without breaking anything
