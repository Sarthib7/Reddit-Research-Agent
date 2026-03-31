# Reddit Research Agent

A CLI tool for Reddit research with sentiment analysis, trend detection, and structured report generation. Built for the Masumi/Sokosumi AI agent marketplace.

## Features

- 🔍 Search Reddit across multiple subreddits
- 📊 Sentiment analysis using VADER (optimized for social media)
- 📈 Trend detection over time
- 📝 Structured markdown research reports
- 💾 SQLite database for data persistence
- ⚡ Disk-based caching with TTL
- 📤 Export to JSON/CSV
- 🤖 Optional LLM enhancement (Ollama/Claude)
- 🌐 FastAPI REST API mode (Phase 4)

## Tech Stack

- **Reddit API**: Async PRAW
- **CLI**: Typer + Rich
- **Sentiment**: VADER + TextBlob
- **LLM**: Ollama (local) or Claude API (optional)
- **Storage**: SQLite + diskcache
- **Data Models**: Pydantic v2
- **API**: FastAPI (optional)

## Documentation

- **[docs/PRD_REDDIT_RESEARCH_AGENT.md](docs/PRD_REDDIT_RESEARCH_AGENT.md)** - Complete product requirements and specifications
- **[docs/CLAUDE.md](docs/CLAUDE.md)** - Implementation guide for AI coding agents
- **[docs/README.md](docs/README.md)** - Documentation index

## Installation

### Prerequisites

- Python 3.11 or higher
- Reddit API credentials (free tier)
- (Optional) Ollama for local LLM

### Setup

1. Clone the repository:
```bash
git clone https://github.com/SarthiBorkar/reddit-research-agent.git
cd reddit-research-agent
```

2. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install in development mode:
```bash
pip install -e ".[dev]"
```

4. Set up Reddit API credentials:
   - Go to https://www.reddit.com/prefs/apps
   - Click "Create App" → Choose "script"
   - Copy the client_id and client_secret

5. Create `.env` file from template:
```bash
cp .env.example .env
```

6. Edit `.env` and fill in your Reddit credentials:
```
REDDIT_AGENT_REDDIT_CLIENT_ID=your_client_id
REDDIT_AGENT_REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_AGENT_REDDIT_USERNAME=your_username
REDDIT_AGENT_REDDIT_PASSWORD=your_password
REDDIT_AGENT_REDDIT_USER_AGENT=RedditResearchAgent/0.1.0 (by /u/your_username)
```

## Usage

### Phase 1: Foundation (Current)

The foundation is complete with:
- ✅ Project structure and configuration
- ✅ Pydantic data models
- ✅ SQLite database with schema
- ✅ Disk-based caching
- ✅ JSON/CSV export utilities
- ✅ Unit tests

### Coming in Phase 2: Reddit Data Collection

- Reddit search and data collection
- Subreddit discovery
- Post and comment fetching
- CLI commands: `search`, `discover`, `export`

### Coming in Phase 3: Analysis & Reports

- VADER sentiment analysis
- Trend detection
- Markdown report generation
- CLI commands: `analyze`, `report`, `research`

### Coming in Phase 4: LLM & API

- Optional Ollama/Claude integration
- FastAPI REST API
- CLI command: `serve`

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=reddit_research_agent

# Run only unit tests
pytest tests/unit/

# Run only integration tests (requires Reddit API credentials)
pytest tests/integration/ -m integration
```

### Code Quality

```bash
# Format code
ruff format .

# Lint code
ruff check .

# Type checking
mypy src/
```

## Project Structure

```
reddit-research-agent/
├── src/reddit_research_agent/
│   ├── cli/           # Typer CLI commands
│   ├── api/           # FastAPI REST API
│   ├── services/      # Business logic
│   ├── models/        # Pydantic data models
│   ├── storage/       # SQLite + cache + export
│   ├── core/          # Config + exceptions
│   └── integrations/  # Masumi/Sokosumi (future)
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── pyproject.toml
└── README.md
```

## Cost

The agent runs completely **free** using:
- Reddit's free API tier (100 queries/min)
- VADER sentiment analysis (no LLM needed)
- Local SQLite storage
- Optional Ollama (free local LLM)

**Upgrade options:**
- Claude Haiku: ~$0.01/report for better analysis
- Claude Sonnet: ~$0.10/report for premium analysis

## Roadmap

- [x] **Phase 1**: Foundation (models, storage, config)
- [ ] **Phase 2**: Reddit data collection
- [ ] **Phase 3**: Analysis & reports
- [ ] **Phase 4**: LLM enhancement & API mode
- [ ] **Phase 5**: Masumi/Sokosumi marketplace integration

## License

MIT

## Contributing

Contributions welcome! This is an open-source project designed for the Masumi decentralized AI agent ecosystem.

## Links

- [Masumi Protocol](https://masumi.network)
- [Sokosumi Marketplace](https://sokosumi.com)
- [Reddit API Documentation](https://www.reddit.com/dev/api)
