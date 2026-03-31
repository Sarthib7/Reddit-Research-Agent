"""Shared pytest fixtures for all tests."""

import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from reddit_research_agent.models.analysis import SentimentResult
from reddit_research_agent.models.reddit import RedditComment, RedditPost, SubredditInfo
from reddit_research_agent.models.research import ResearchJob, ResearchQuery
from reddit_research_agent.storage.database import Database


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        db = Database(db_path=db_path)
        yield db


@pytest.fixture
def sample_post():
    """Sample Reddit post for testing."""
    return RedditPost(
        id="abc123",
        title="Best mechanical keyboards in 2026",
        selftext="I'm looking for recommendations for mechanical keyboards...",
        author="keyboard_enthusiast",
        subreddit="MechanicalKeyboards",
        score=142,
        upvote_ratio=0.95,
        num_comments=87,
        created_utc=datetime(2026, 3, 15, 10, 30, 0),
        url="https://reddit.com/r/MechanicalKeyboards/comments/abc123",
        permalink="/r/MechanicalKeyboards/comments/abc123",
        is_self=True,
        link_flair_text="Question",
        awards_count=3,
    )


@pytest.fixture
def sample_comment():
    """Sample Reddit comment for testing."""
    return RedditComment(
        id="def456",
        body="I recommend the Keychron Q1, it's excellent value for money.",
        author="another_user",
        score=23,
        created_utc=datetime(2026, 3, 15, 11, 0, 0),
        parent_id="t3_abc123",
        post_id="abc123",
        depth=0,
        is_submitter=False,
    )


@pytest.fixture
def sample_subreddit_info():
    """Sample subreddit info for testing."""
    return SubredditInfo(
        name="r/MechanicalKeyboards",
        display_name="MechanicalKeyboards",
        title="Mechanical Keyboards",
        description="A community for mechanical keyboard enthusiasts",
        subscribers=1250000,
        active_users=3500,
        created_utc=datetime(2010, 9, 15, 0, 0, 0),
        over18=False,
    )


@pytest.fixture
def sample_sentiment():
    """Sample sentiment result for testing."""
    return SentimentResult(
        compound=0.6249,
        positive=0.312,
        negative=0.0,
        neutral=0.688,
        label="positive",
    )


@pytest.fixture
def sample_research_query():
    """Sample research query for testing."""
    return ResearchQuery(
        topic="mechanical keyboards 2026",
        subreddits=["MechanicalKeyboards", "keyboards"],
        time_filter="month",
        sort="relevance",
        max_posts=100,
        max_comments_per_post=50,
        include_sentiment=True,
        include_trends=True,
        llm_analysis=False,
    )


@pytest.fixture
def sample_research_job(sample_research_query):
    """Sample research job for testing."""
    return ResearchJob(
        job_id="test123",
        query=sample_research_query,
        status="pending",
        created_at=datetime(2026, 3, 15, 10, 0, 0),
    )
