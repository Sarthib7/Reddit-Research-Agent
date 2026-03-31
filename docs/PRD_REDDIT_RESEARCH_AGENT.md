# Reddit Research Agent — Product Requirements Document

**The most cost-effective, implementation-ready blueprint for a standalone Reddit research agent with future Sokosumi marketplace integration.**

This PRD provides everything needed to hand off directly to an AI coding agent (Claude Code) and begin building. The Reddit Research Agent scrapes, analyzes, and generates structured research reports from Reddit data — using free tools wherever possible. It starts as a CLI tool, supports an optional API mode via FastAPI, and is architected for future listing on the Sokosumi AI Agent Marketplace (Masumi protocol). **Total cost to build and run: $0/month** using the free Reddit API tier and local LLM via Ollama, with optional Claude API integration for premium analysis quality.

---

## 1. Product Overview and Goals

The Reddit Research Agent is a Python CLI tool that, given a topic or keyword, searches Reddit across multiple subreddits, collects posts and comments, performs sentiment analysis, detects trends, and generates a structured markdown research report. It is designed with a clean service-layer architecture so the same core logic can be exposed via a FastAPI REST API and later wrapped with Masumi MIP-003 endpoints for Sokosumi marketplace listing.

**Primary goals:**

- Search Reddit by keyword/topic across multiple subreddits and collect posts, comments, metadata
- Perform sentiment analysis and trend detection without requiring any paid API
- Generate structured research reports in markdown, with JSON/CSV data export
- Run entirely for free using Reddit's free API tier (100 queries/minute) and local LLM (Ollama)
- Support optional Claude API integration for higher-quality analysis when budget allows
- Architect for seamless Sokosumi/Masumi integration without refactoring core logic

**Non-goals (v1):**

- Real-time streaming/monitoring (future feature)
- Reddit write operations (posting, commenting, voting)
- NSFW content access (blocked by Reddit API since July 2023)
- Multi-user authentication or SaaS deployment

---

## 2. Reddit API — Pricing, Rate Limits, and Access Model

### Current Pricing Tiers

Reddit restructured its API pricing in July 2023, shifting from completely free to a tiered model. The free tier remains available for non-commercial use.

| Tier | Cost | Rate Limit | Use Case |
|------|------|-----------|----------|
| **Free** | $0 | **100 QPM** per OAuth client | Personal projects, academic research, open-source tools, hobbyist bots |
| **Commercial** | ~$0.24 per 1,000 calls (negotiated) | 100–1,000+ QPM | Monetized apps, for-profit products |
| **Enterprise** | Custom negotiated | Unlimited (within reason) | Large organizations, AI training |
| **Research** | Free (case-by-case) | Varies | Academic research via r/reddit4researchers |

**Key constraints:** The free tier is limited to **non-commercial use**. Commercial use requires Reddit's explicit written approval and a contract. Reddit prohibits using its data for AI model training without a license. Failed/error requests still count toward rate limits. The 100 QPM limit is averaged over a **10-minute sliding window**, allowing burst requests.

### OAuth2 Application Setup

Register at `https://www.reddit.com/prefs/apps`. For a research agent running on your own hardware, choose **"script"** app type. This provides a `client_id` and `client_secret`, and uses the Password Grant OAuth2 flow (simplest — sends username + password directly to the token endpoint).

**Required credentials:** `client_id`, `client_secret`, Reddit `username`, Reddit `password`, and a descriptive `user_agent` string in format `<platform>:<app_id>:<version> (by /u/<username>)`. Generic user agents are severely throttled. Access tokens expire after **1 hour**; refresh tokens available for permanent authorization.

### Data Access Capabilities and Limitations

| Data Type | Available | Notes |
|-----------|-----------|-------|
| Posts (submissions) | Yes | Hot, new, top, rising, controversial listings |
| Comments | Yes | Nested thread structure, `/api/morechildren` for deep threads |
| Subreddit metadata | Yes | Subscribers, description, rules, active users |
| User profiles | Yes | Karma, account age, submission/comment history |
| Search | Yes | Keyword search with sort (relevance, hot, top, new) and time filters |
| Subreddit discovery | Yes | `/subreddits/search`, `/api/search_reddit_names` |
| NSFW content | No | Blocked since July 2023 |
| Custom date ranges | No | Only predefined windows: hour, day, week, month, year, all |
| Comment search | No | Must fetch posts first, then retrieve comments per post |

**Critical pagination limit:** All listing endpoints have a **hard cap of ~1,000 items** regardless of sorting or pagination. Each request returns up to **100 items** via the `limit` parameter. For historical data beyond this ceiling, third-party archives like **Arctic Shift** or **PullPush** (Pushshift successors) are required.

---

## 3. Existing Open-Source Tools Worth Knowing

### The Landscape Has a Clear Gap

No single existing tool combines Reddit scraping, LLM-powered analysis, structured data storage, and research report generation into a standalone agent. The closest projects address individual pieces. Here are the most relevant:

| Tool | Stars | Key Value | Limitation |
|------|-------|-----------|------------|
| **PRAW** | ~4,000 | Gold-standard Reddit API wrapper, auto rate limiting, BSD license | Synchronous only |
| **Async PRAW** | ~700 | Official async version, same features as PRAW | Less community content |
| **YARS** | ~167 | No API keys needed, uses Reddit `.json` endpoints | No analysis features |
| **reddit-research-mcp** | New | AI-powered MCP server, semantic search across 20K+ subreddits | MCP-only, no standalone CLI |
| **reddit-scraper-LLM** | Small | PRAW + Gemini LLM + HuggingFace sentiment + Streamlit dashboard | Tied to Google Gemini |
| **last30days-skill** | Small | Multi-platform research (Reddit + X + YouTube + HN), SQLite, watchlist | Broad focus, not Reddit-deep |
| **GPT Researcher** | ~15,000 | Most mature general research agent, extensible | Not Reddit-specific |
| **Arctic Shift** | Active | Pushshift successor for historical Reddit data | Data archive, not an agent |
| **RedditHarbor** | Active | Ethical data collection to Supabase, PII anonymization, temporal tracking | No analysis layer |

**Recommendation:** Do not fork an existing project. Instead, build from scratch using **Async PRAW** as the Reddit API layer, borrowing architectural patterns from `reddit-scraper-LLM` (modular scraper → analyzer → reporter pipeline) and `last30days-skill` (SQLite research database, watchlist concept). The `reddit-research-mcp` project demonstrates the value of semantic subreddit search, which could be added later.

---

## 4. Recommended Tech Stack

### Core Technology Choices

Every technology choice optimizes for three things: **async-first design** (non-blocking throughout), **shared Pydantic models** (single source of truth across CLI, API, and storage), and **$0 operating cost** by default.

| Component | Choice | Rationale |
|-----------|--------|-----------|
| **Reddit API** | Async PRAW | Async + automatic rate limiting + full API coverage |
| **CLI framework** | Typer | Same creator as FastAPI, type-hint driven, built on Click |
| **API framework** | FastAPI | Async native, Pydantic integration, auto OpenAPI docs |
| **Sentiment analysis** | VADER (primary) + TextBlob (secondary) | VADER purpose-built for social media; fast, free, no model loading |
| **Local LLM** | Ollama + `ollama` Python package | Free, private, async client, good enough for summarization |
| **Cloud LLM (optional)** | Claude API (Haiku / Sonnet) | Premium quality for deep analysis, pluggable |
| **Data models** | Pydantic v2 | Shared between FastAPI, Typer, SQLite, and export layers |
| **Storage** | SQLite via `sqlite3` + `sqlite-utils` | Stdlib, ACID, queryable, zero-config |
| **Caching** | diskcache | SQLite-backed, persistent, TTL support, dictionary-like API |
| **HTTP client** | httpx | Async-compatible, modern, for any raw API calls |
| **Retry logic** | Tenacity | Exponential backoff with jitter, decorator-based |
| **Configuration** | pydantic-settings + `.env` | Type-safe, cascading sources, SecretStr for secrets |
| **Build system** | pyproject.toml (with Hatch or Poetry) | Single source of truth for deps, scripts, tool config |

### Why VADER Over an LLM for Sentiment

**VADER** (Valence Aware Dictionary and sEntiment Reasoner) was specifically designed for social media text. It handles emojis, slang, capitalization emphasis, punctuation, and repeated characters — all common on Reddit. Its lexicon of **7,052+ rated terms** plus rule-based heuristics (negation, intensifiers, degree modifiers) returns a compound score from -1 to +1 in microseconds with no model loading.

An academic study on 559 Reddit comments found VADER detected **23% negative, 22% neutral, 55% positive** sentiment, while TextBlob skewed toward neutral (**37% neutral**). VADER catches more extreme sentiments, which is valuable for identifying strong opinions. For nuanced analysis (sarcasm detection, complex reasoning about sentiment), the optional LLM layer fills the gap.

### Ollama vs Claude API — When to Use Each

**Ollama with Llama 3.2 8B or Mistral 7B** handles **70–80% of routine summarization tasks** at acceptable quality — enough for generating post summaries, extracting key points, and structuring raw data into readable sections. The quality gap widens for complex multi-step reasoning, long-context synthesis, and nuanced analysis.

| Task | Recommended | Cost |
|------|-------------|------|
| Sentiment scoring | VADER | $0 |
| Post/comment summarization | Ollama (Llama 3.2 8B) | $0 |
| Trend narrative generation | Ollama (Mistral 7B) | $0 |
| Deep analysis & research report | Claude Haiku 4.5 | ~$0.01/report |
| Premium comprehensive analysis | Claude Sonnet 4.6 | ~$0.10–0.25/report |

**Design principle:** The LLM backend is pluggable. Users configure their preferred provider via environment variables. The system works fully without any LLM — VADER handles sentiment, and structured templates handle report generation. LLM integration enhances quality but is never required.

---

## 5. Architecture and File Structure

### Service-Layer Architecture

The core design pattern is **Service Layer Architecture** (hexagonal architecture). All business logic lives in a `services/` layer that knows nothing about HTTP or CLI concerns. Both the Typer CLI and FastAPI API are thin entry points calling the same services.

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────────┐
│  Typer CLI   │────>│              │────>│  Async PRAW          │
│  (commands)  │     │   Service    │     │  (Reddit API)        │
└─────────────┘     │   Layer      │     └─────────────────────┘
                     │              │────>│  VADER / TextBlob     │
┌─────────────┐     │  - reddit.py │     │  (Sentiment)          │
│  FastAPI     │────>│  - analysis  │     └─────────────────────┘
│  (routes)    │     │  - export    │────>│  Ollama / Claude API  │
└─────────────┘     │  - report    │     │  (LLM, optional)      │
                     │              │     └─────────────────────┘
┌─────────────┐     │              │────>│  SQLite + diskcache   │
│  Masumi      │────>│              │     │  (Storage + Cache)    │
│  MIP-003     │     └──────────────┘     └─────────────────────┘
│  (future)    │
└─────────────┘
```

### Project File Structure

```
reddit-research-agent/
├── src/
│   └── reddit_research_agent/
│       ├── __init__.py
│       ├── __main__.py                 # python -m reddit_research_agent
│       │
│       ├── cli/
│       │   ├── __init__.py
│       │   ├── app.py                  # Typer app definition
│       │   └── commands.py             # CLI command implementations
│       │
│       ├── api/
│       │   ├── __init__.py
│       │   ├── app.py                  # FastAPI app factory
│       │   └── routes.py              # REST API endpoints
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── reddit.py              # Reddit data fetching (Async PRAW)
│       │   ├── analysis.py            # Sentiment, trends, statistics
│       │   ├── llm.py                 # LLM abstraction (Ollama/Claude)
│       │   ├── report.py             # Report generation (markdown)
│       │   └── discovery.py           # Subreddit discovery
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── reddit.py              # RedditPost, RedditComment, etc.
│       │   ├── analysis.py            # SentimentResult, TrendData, etc.
│       │   └── research.py            # ResearchJob, ResearchReport
│       │
│       ├── storage/
│       │   ├── __init__.py
│       │   ├── database.py            # SQLite operations
│       │   ├── cache.py               # diskcache wrapper
│       │   └── export.py              # JSON/CSV export utilities
│       │
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py              # pydantic-settings configuration
│       │   └── exceptions.py          # Custom exception classes
│       │
│       └── integrations/
│           ├── __init__.py
│           └── masumi.py              # Future: MIP-003 endpoint wrappers
│
├── tests/
│   ├── unit/
│   │   ├── test_services_reddit.py
│   │   ├── test_services_analysis.py
│   │   └── test_models.py
│   ├── integration/
│   │   └── test_reddit_api.py
│   └── conftest.py
│
├── CLAUDE.md
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── LICENSE
```

---

## 6. Data Models (Pydantic Schemas)

These Pydantic models are the single source of truth shared across CLI, API, storage, and export layers.

```python
# models/reddit.py
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class RedditPost(BaseModel):
    id: str
    title: str
    selftext: str | None = None
    author: str
    subreddit: str
    score: int
    upvote_ratio: float
    num_comments: int
    created_utc: datetime
    url: str
    permalink: str
    is_self: bool
    link_flair_text: str | None = None
    awards_count: int = 0

class RedditComment(BaseModel):
    id: str
    body: str
    author: str
    score: int
    created_utc: datetime
    parent_id: str
    post_id: str
    depth: int = 0
    is_submitter: bool = False

class SubredditInfo(BaseModel):
    name: str
    display_name: str
    title: str
    description: str | None = None
    subscribers: int
    active_users: int | None = None
    created_utc: datetime
    over18: bool = False

# models/analysis.py
class SentimentResult(BaseModel):
    compound: float = Field(ge=-1, le=1)
    positive: float = Field(ge=0, le=1)
    negative: float = Field(ge=0, le=1)
    neutral: float = Field(ge=0, le=1)
    label: str  # "positive", "negative", "neutral"

class PostAnalysis(BaseModel):
    post: RedditPost
    comments: list[RedditComment]
    post_sentiment: SentimentResult
    comment_sentiments: list[SentimentResult]
    avg_comment_sentiment: float
    top_comments: list[RedditComment]
    summary: str | None = None

class TrendDataPoint(BaseModel):
    date: datetime
    post_count: int
    avg_score: float
    avg_sentiment: float
    top_post_id: str | None = None

# models/research.py
class ResearchQuery(BaseModel):
    topic: str
    subreddits: list[str] | None = None
    time_filter: str = "month"  # hour, day, week, month, year, all
    sort: str = "relevance"     # relevance, hot, top, new, comments
    max_posts: int = 100
    max_comments_per_post: int = 50
    include_sentiment: bool = True
    include_trends: bool = True
    llm_analysis: bool = False

class ResearchStatus(str, Enum):
    PENDING = "pending"
    COLLECTING = "collecting"
    ANALYZING = "analyzing"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"

class ResearchJob(BaseModel):
    job_id: str
    query: ResearchQuery
    status: ResearchStatus = ResearchStatus.PENDING
    created_at: datetime
    completed_at: datetime | None = None
    total_posts: int = 0
    total_comments: int = 0
    error: str | None = None

class ResearchReport(BaseModel):
    job: ResearchJob
    subreddits_searched: list[str]
    posts_analyzed: list[PostAnalysis]
    overall_sentiment: SentimentResult
    trend_data: list[TrendDataPoint]
    top_posts: list[RedditPost]
    key_opinions: list[str]
    subreddit_breakdown: dict[str, dict]
    markdown_report: str
    generated_at: datetime
```

---

## 7. CLI Commands Specification

The CLI is built with Typer. All commands call into the service layer.

```
reddit-research <command> [options]
```

| Command | Description | Key Options |
|---------|-------------|-------------|
| `search` | Search Reddit for a topic and collect data | `--topic`, `--subreddits`, `--time`, `--sort`, `--limit`, `--output` |
| `analyze` | Run sentiment/trend analysis on collected data | `--job-id`, `--sentiment`, `--trends`, `--llm` |
| `report` | Generate a markdown research report | `--job-id`, `--output`, `--format (md/json/csv)`, `--llm-provider` |
| `discover` | Find relevant subreddits for a topic | `--topic`, `--limit` |
| `research` | Full pipeline: search → analyze → report | `--topic`, `--subreddits`, `--depth (quick/standard/deep)` |
| `export` | Export collected data to JSON/CSV | `--job-id`, `--format`, `--output-dir` |
| `serve` | Start FastAPI server (API mode) | `--host`, `--port` |
| `cache` | Manage cache (clear, stats) | `clear`, `stats` |
| `config` | Show/validate configuration | `show`, `validate` |

### Example Usage

```bash
# Full research pipeline — searches, analyzes, generates report
reddit-research research --topic "best mechanical keyboards 2026" --depth standard

# Search only — collect data
reddit-research search --topic "rust vs go" --subreddits "programming,rust,golang" --time year --limit 200

# Analyze previously collected data
reddit-research analyze --job-id abc123 --sentiment --trends

# Generate report with LLM enhancement
reddit-research report --job-id abc123 --llm-provider ollama --output report.md

# Discover subreddits
reddit-research discover --topic "home automation" --limit 20

# Export raw data
reddit-research export --job-id abc123 --format csv --output-dir ./data

# Start API server
reddit-research serve --port 8000
```

---

## 8. API Endpoints Specification

FastAPI endpoints mirror CLI commands and follow REST conventions. These also map directly to future Masumi MIP-003 integration.

### Core Endpoints

```
POST   /api/v1/research          # Start a full research job (async)
GET    /api/v1/research/{job_id} # Get job status and results
GET    /api/v1/research          # List all research jobs

POST   /api/v1/search            # Search Reddit (returns raw data)
POST   /api/v1/analyze           # Analyze collected data
POST   /api/v1/report/{job_id}   # Generate report for a job

GET    /api/v1/discover          # Discover subreddits for a topic
GET    /api/v1/export/{job_id}   # Export data (JSON/CSV)
GET    /api/v1/health            # Health check
```

### Masumi MIP-003 Compatibility Endpoints (Future)

These five endpoints are required for Sokosumi marketplace listing and map cleanly to the existing API:

| MIP-003 Endpoint | Maps To | Behavior |
|------------------|---------|----------|
| `POST /start_job` | `POST /api/v1/research` | Accepts `ResearchQuery`, returns `job_id` |
| `GET /status?job_id=X` | `GET /api/v1/research/{job_id}` | Returns pending/running/completed/failed |
| `GET /availability` | `GET /api/v1/health` | Returns "available" or "unavailable" |
| `GET /input_schema` | Auto-generated from Pydantic model | Returns `ResearchQuery` JSON schema |
| `GET /result?job_id=X` | `GET /api/v1/research/{job_id}` | Returns `ResearchReport` when completed |

The clean service-layer architecture means adding MIP-003 wrappers requires only a new `integrations/masumi.py` router file — zero changes to core logic.

---

## 9. Environment Variables and Configuration

```bash
# .env.example

# === Reddit API (required) ===
REDDIT_AGENT_CLIENT_ID=your_client_id_here
REDDIT_AGENT_CLIENT_SECRET=your_client_secret_here
REDDIT_AGENT_USERNAME=your_reddit_username
REDDIT_AGENT_PASSWORD=your_reddit_password
REDDIT_AGENT_USER_AGENT=RedditResearchAgent/1.0 (by /u/your_username)

# === Storage ===
REDDIT_AGENT_DATABASE_PATH=~/.reddit-research-agent/data/research.db
REDDIT_AGENT_CACHE_DIR=~/.reddit-research-agent/cache
REDDIT_AGENT_EXPORT_DIR=~/.reddit-research-agent/exports

# === Cache TTLs (seconds) ===
REDDIT_AGENT_CACHE_TTL_HOT=300          # 5 min for hot/rising
REDDIT_AGENT_CACHE_TTL_TOP=3600         # 1 hour for top posts
REDDIT_AGENT_CACHE_TTL_SUBREDDIT=86400  # 24 hours for subreddit metadata
REDDIT_AGENT_CACHE_TTL_SEARCH=900       # 15 min for search results

# === Rate Limiting ===
REDDIT_AGENT_MAX_RETRIES=3
REDDIT_AGENT_RETRY_BASE_DELAY=1.0
REDDIT_AGENT_RETRY_MAX_DELAY=60.0

# === LLM Configuration (all optional) ===
REDDIT_AGENT_LLM_PROVIDER=none          # none | ollama | claude
REDDIT_AGENT_OLLAMA_HOST=http://localhost:11434
REDDIT_AGENT_OLLAMA_MODEL=llama3.2
REDDIT_AGENT_CLAUDE_API_KEY=sk-ant-...
REDDIT_AGENT_CLAUDE_MODEL=claude-haiku-4-5-20251001

# === API Server ===
REDDIT_AGENT_API_HOST=0.0.0.0
REDDIT_AGENT_API_PORT=8000

# === Masumi Integration (future) ===
REDDIT_AGENT_MASUMI_ENABLED=false
REDDIT_AGENT_MASUMI_PAYMENT_SERVICE_URL=
REDDIT_AGENT_MASUMI_API_KEY=
```

Configuration is loaded via `pydantic-settings` with `SecretStr` for sensitive values, automatic type conversion, and cascading priority: environment variables → `.env` file → defaults.

---

## 10. SQLite Database Schema

```sql
-- Research jobs
CREATE TABLE research_jobs (
    job_id TEXT PRIMARY KEY,
    topic TEXT NOT NULL,
    subreddits TEXT,           -- JSON array
    time_filter TEXT DEFAULT 'month',
    sort TEXT DEFAULT 'relevance',
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    total_posts INTEGER DEFAULT 0,
    total_comments INTEGER DEFAULT 0,
    error TEXT,
    config TEXT                 -- JSON blob of full ResearchQuery
);

-- Collected posts
CREATE TABLE posts (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    title TEXT NOT NULL,
    selftext TEXT,
    author TEXT,
    subreddit TEXT NOT NULL,
    score INTEGER,
    upvote_ratio REAL,
    num_comments INTEGER,
    created_utc TIMESTAMP,
    url TEXT,
    permalink TEXT,
    is_self BOOLEAN,
    link_flair_text TEXT,
    awards_count INTEGER DEFAULT 0,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES research_jobs(job_id)
);

-- Collected comments
CREATE TABLE comments (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    post_id TEXT NOT NULL,
    body TEXT,
    author TEXT,
    score INTEGER,
    created_utc TIMESTAMP,
    parent_id TEXT,
    depth INTEGER DEFAULT 0,
    is_submitter BOOLEAN DEFAULT FALSE,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES research_jobs(job_id),
    FOREIGN KEY (post_id) REFERENCES posts(id)
);

-- Sentiment analysis results
CREATE TABLE sentiment_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL,
    target_type TEXT NOT NULL,  -- 'post' or 'comment'
    target_id TEXT NOT NULL,
    compound REAL,
    positive REAL,
    negative REAL,
    neutral_score REAL,
    label TEXT,
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES research_jobs(job_id)
);

-- Generated reports
CREATE TABLE reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL,
    markdown_content TEXT,
    report_metadata TEXT,      -- JSON blob
    llm_provider TEXT,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES research_jobs(job_id)
);

-- Indexes for common queries
CREATE INDEX idx_posts_job_id ON posts(job_id);
CREATE INDEX idx_posts_subreddit ON posts(subreddit);
CREATE INDEX idx_posts_created ON posts(created_utc);
CREATE INDEX idx_comments_job_id ON comments(job_id);
CREATE INDEX idx_comments_post_id ON comments(post_id);
CREATE INDEX idx_sentiment_job_id ON sentiment_results(job_id);
CREATE INDEX idx_sentiment_target ON sentiment_results(target_type, target_id);
```

---

## 11. Core Service Implementations (Pseudocode)

### Reddit Service (`services/reddit.py`)

```python
class RedditService:
    """Handles all Reddit API interactions via Async PRAW."""

    async def search_posts(self, query: str, subreddits: list[str] | None,
                           time_filter: str, sort: str, limit: int) -> list[RedditPost]:
        """Search Reddit for posts matching query across subreddits."""
        # 1. Check diskcache for cached results
        # 2. If subreddits not specified, use discover_subreddits() first
        # 3. For each subreddit, call reddit.subreddit(name).search(query, ...)
        # 4. Collect up to `limit` posts, convert to RedditPost models
        # 5. Cache results with appropriate TTL
        # 6. Store in SQLite

    async def fetch_comments(self, post_id: str,
                             limit: int) -> list[RedditComment]:
        """Fetch comments for a specific post."""
        # 1. Get submission by ID
        # 2. Replace "more comments" objects (up to limit)
        # 3. Flatten comment forest to list
        # 4. Convert to RedditComment models

    async def discover_subreddits(self, topic: str,
                                  limit: int) -> list[SubredditInfo]:
        """Find relevant subreddits for a topic."""
        # 1. Use reddit.subreddits.search(topic)
        # 2. Also check reddit.subreddit(topic) directly
        # 3. Sort by subscriber count
        # 4. Return SubredditInfo models
```

### Analysis Service (`services/analysis.py`)

```python
class AnalysisService:
    """Sentiment analysis and trend detection — no LLM required."""

    def analyze_sentiment(self, text: str) -> SentimentResult:
        """VADER sentiment analysis for a single text."""
        # SentimentIntensityAnalyzer().polarity_scores(text)
        # Map compound score to label: >0.05 positive, <-0.05 negative, else neutral

    def analyze_batch_sentiment(self, texts: list[str]) -> list[SentimentResult]:
        """Batch sentiment analysis."""

    def detect_trends(self, posts: list[PostAnalysis],
                      interval: str) -> list[TrendDataPoint]:
        """Group posts by time interval, compute aggregates."""
        # 1. Bin posts by day/week/month
        # 2. Calculate post_count, avg_score, avg_sentiment per bin
        # 3. Return chronological TrendDataPoint list

    def extract_key_opinions(self, posts: list[PostAnalysis],
                             top_n: int) -> list[str]:
        """Identify most significant opinions from top comments."""
        # 1. Sort comments across all posts by score
        # 2. Filter for substantive comments (length > 50 chars)
        # 3. Return top_n comment bodies

    def compute_subreddit_breakdown(self, posts: list[PostAnalysis]) -> dict:
        """Per-subreddit statistics."""
        # Group by subreddit, compute count, avg_score, avg_sentiment
```

### LLM Service (`services/llm.py`)

```python
class LLMService:
    """Pluggable LLM backend — Ollama, Claude, or none."""

    async def summarize_posts(self, posts: list[RedditPost],
                              topic: str) -> str:
        """Generate a summary of collected posts."""

    async def generate_analysis(self, data: dict, topic: str) -> str:
        """Generate analytical narrative from structured data."""

    async def generate_report_section(self, section: str,
                                      data: dict) -> str:
        """Generate a specific section of the research report."""

    # Provider-specific implementations:
    # - OllamaProvider: uses `ollama.AsyncClient`
    # - ClaudeProvider: uses `anthropic.AsyncAnthropic`
    # - NoneProvider: returns empty strings (graceful degradation)
```

### Report Service (`services/report.py`)

```python
class ReportService:
    """Generates structured markdown research reports."""

    async def generate_report(self, job: ResearchJob,
                              analyses: list[PostAnalysis],
                              trends: list[TrendDataPoint],
                              llm_service: LLMService | None) -> str:
        """Generate complete markdown report."""
        # 1. Header: topic, date range, subreddits searched
        # 2. Executive summary (LLM-generated if available, else template)
        # 3. Key findings: top posts, dominant sentiment, trend direction
        # 4. Sentiment analysis section with breakdown
        # 5. Trend analysis with data points
        # 6. Subreddit breakdown table
        # 7. Top opinions/comments
        # 8. Raw data summary (post count, comment count, etc.)
        # 9. Methodology note
```

---

## 12. Caching Strategy

**diskcache** provides persistent, SQLite-backed caching with TTL support. Cache keys are deterministic hashes of request parameters.

| Data Type | TTL | Rationale |
|-----------|-----|-----------|
| Hot/rising posts | 5 minutes | Changes frequently |
| Search results | 15 minutes | Moderate churn |
| Top posts (week/month/all) | 1–6 hours | Relatively stable |
| Comment threads | 15–30 minutes | Active discussions evolve |
| Subreddit metadata | 24 hours | Rarely changes |
| User profiles | 1 hour | Karma updates slowly |

```python
# storage/cache.py
from diskcache import Cache

class CacheService:
    def __init__(self, cache_dir: str):
        self.cache = Cache(cache_dir)

    def get_or_fetch(self, key: str, fetch_fn, ttl: int):
        cached = self.cache.get(key)
        if cached is not None:
            return cached
        result = fetch_fn()
        self.cache.set(key, result, expire=ttl)
        return result

    def clear(self):
        self.cache.clear()

    def stats(self) -> dict:
        return {"size": len(self.cache), "volume": self.cache.volume()}
```

---

## 13. Rate Limit Handling and Retry Logic

Async PRAW handles Reddit's rate limits automatically by respecting `X-Ratelimit-*` response headers. For additional resilience, Tenacity provides exponential backoff with jitter on transient failures.

```python
from tenacity import (
    retry, stop_after_attempt, wait_exponential_jitter,
    retry_if_exception_type
)
from asyncpraw.exceptions import RedditAPIException

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential_jitter(initial=1, max=60, jitter=2),
    retry=retry_if_exception_type((RedditAPIException, ConnectionError, TimeoutError)),
    before_sleep=lambda retry_state: logger.warning(
        f"Retry {retry_state.attempt_number}/5 after {retry_state.outcome.exception()}"
    )
)
async def resilient_fetch(fetch_fn, *args, **kwargs):
    return await fetch_fn(*args, **kwargs)
```

**Rate budget monitoring:** Track remaining quota from response headers and proactively slow down when below **20% remaining** in the current window, rather than waiting for 429 errors.

---

## 14. Cost Analysis and Recommendations

### Can This Be Built Entirely for Free?

**Yes.** The complete agent runs at $0/month with this configuration:

| Component | Free Option | Limitation |
|-----------|------------|------------|
| Reddit API | Free tier (100 QPM, OAuth) | Non-commercial use only |
| Sentiment analysis | VADER + TextBlob | Rule-based, no nuance detection |
| Summarization | Ollama (local) | Requires decent hardware; quality below Claude |
| Report generation | Template-based (no LLM) | Less narrative, more structured tables |
| Storage | SQLite (stdlib) | No limitations for this use case |
| Caching | diskcache | No limitations |

### When You Would Need to Pay

| Trigger | Cost | Solution |
|---------|------|----------|
| Commercial use of Reddit data | ~$0.24/1K calls or negotiated contract | Required if monetizing the agent or its output |
| Higher-quality LLM analysis | $10–60/month (Claude Haiku) | Optional — set `LLM_PROVIDER=claude` |
| Premium deep analysis | $50–200/month (Claude Sonnet) | Only for power users needing top-tier reports |
| Historical data beyond 1K posts | Arctic Shift / PullPush (free) | Use third-party archives |

### Claude API Estimated Costs for Typical Usage

| Usage Level | Tasks/Month | Monthly Cost (Haiku 4.5) | Monthly Cost (Sonnet 4.6) |
|-------------|-------------|-------------------------|--------------------------|
| Light | 50 research reports | ~$0.50 | ~$5 |
| Moderate | 200 research reports | ~$2 | ~$20 |
| Heavy | 1,000 research reports | ~$10 | ~$100 |

**Bottom line recommendation:** Start with the entirely free stack (VADER + Ollama + free Reddit API). Add Claude Haiku when report quality needs to improve — it costs pennies per report. Reserve Claude Sonnet for premium/deep analysis mode. This tiered approach keeps the default experience free while offering quality upgrades for users willing to pay.

---

## 15. Setup Instructions for Development

```bash
# 1. Clone the repository
git clone https://github.com/your-org/reddit-research-agent.git
cd reddit-research-agent

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# 3. Install in development mode
pip install -e ".[dev,api]"

# 4. Copy environment template and fill in Reddit credentials
cp .env.example .env
# Edit .env with your Reddit API credentials

# 5. Register a Reddit API application
# Go to https://www.reddit.com/prefs/apps
# Click "Create App" -> Choose "script" -> Set redirect URI to http://localhost:8080
# Copy client_id and client_secret to .env

# 6. (Optional) Install Ollama for local LLM
# Visit https://ollama.com and install for your OS
ollama pull llama3.2
# Set REDDIT_AGENT_LLM_PROVIDER=ollama in .env

# 7. Verify installation
reddit-research config validate

# 8. Run your first research
reddit-research research --topic "best Python frameworks 2026" --depth quick

# 9. (Optional) Start API server
reddit-research serve --port 8000
# API docs at http://localhost:8000/docs
```

### pyproject.toml Dependencies

```toml
[project]
name = "reddit-research-agent"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "asyncpraw>=7.8.0",
    "typer>=0.12.0",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "vaderSentiment>=3.3.2",
    "textblob>=0.18.0",
    "diskcache>=5.6.0",
    "tenacity>=8.2.0",
    "httpx>=0.27.0",
    "rich>=13.7.0",            # Pretty CLI output
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
api = [
    "fastapi>=0.110.0",
    "uvicorn[standard]>=0.27.0",
]
llm-ollama = [
    "ollama>=0.4.0",
]
llm-claude = [
    "anthropic>=0.40.0",
]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "ruff>=0.3.0",
    "mypy>=1.8.0",
]

[project.scripts]
reddit-research = "reddit_research_agent.cli.app:app"
```

---

## 16. Future Sokosumi/Masumi Integration Path

**Masumi** is a Cardano-based decentralized protocol for AI agent transactions. **Sokosumi** is its marketplace (like "Fiverr for AI agents"). To list the Reddit Research Agent on Sokosumi, it must implement the **MIP-003 Agentic Service API Standard** — five required endpoints that map directly to the existing FastAPI architecture.

### Integration Requires Three Additions:

1. **A new `integrations/masumi.py` FastAPI router** implementing the five MIP-003 endpoints as thin wrappers around existing service methods
2. **A running Masumi Node** (Payment Service + Registry Service) on the host machine, with wallets funded with USDM stablecoin on Cardano
3. **On-chain agent registration** via the Masumi Registry Service API, publishing the agent's capabilities and pricing

### What to Build Now to Prepare:

- **Async job pattern** is already designed (the `ResearchJob` model with status polling matches MIP-003's `/start_job` → `/status` → `/result` flow)
- **Structured Pydantic output** means results can be hashed for Masumi's MIP-004 decision logging
- **`/input_schema` endpoint** is auto-generated by FastAPI from the `ResearchQuery` Pydantic model
- **No changes to `services/`** will be needed — Masumi integration is purely a new interface layer

The architecture is designed so marketplace integration is a ~1 day add-on, not a refactor.

---

## Conclusion

The market gap is clear: no existing tool combines Reddit data collection, automated sentiment analysis, trend detection, and structured report generation into a single standalone agent. The closest projects handle only one piece — PRAW wraps the API, VADER scores sentiment, individual scripts generate reports — but nothing ties them together with a clean CLI, optional API mode, and pluggable LLM backend.

**Three key decisions drive the design.** First, the tiered LLM approach (VADER → Ollama → Claude) means the agent works at $0/month but scales in quality when budget allows. Second, the service-layer architecture means CLI, API, and Masumi marketplace interfaces all share identical core logic with zero duplication. Third, using Async PRAW with diskcache and Tenacity means the agent maximizes throughput within Reddit's 100 QPM free limit while gracefully handling failures.

**For Claude Code implementation**, start with the `services/reddit.py` and `models/` layer, then build `services/analysis.py` with VADER integration, then wire up the Typer CLI commands, and finally add the report generation service. The FastAPI layer and Ollama/Claude integration can follow as the second phase. Every component is independently testable because the service layer has no framework dependencies.
