"""Unit tests for Pydantic models."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from reddit_research_agent.models.analysis import SentimentResult
from reddit_research_agent.models.reddit import RedditComment, RedditPost, SubredditInfo
from reddit_research_agent.models.research import ResearchJob, ResearchQuery, ResearchStatus


class TestRedditModels:
    """Test Reddit data models."""

    def test_reddit_post_validation(self, sample_post):
        """Test RedditPost model validation."""
        assert sample_post.id == "abc123"
        assert sample_post.title == "Best mechanical keyboards in 2026"
        assert sample_post.score == 142
        assert sample_post.is_self is True

    def test_reddit_post_json_serialization(self, sample_post):
        """Test RedditPost JSON serialization."""
        json_data = sample_post.model_dump_json()
        assert "abc123" in json_data
        assert "keyboard_enthusiast" in json_data

        # Test deserialization
        restored = RedditPost.model_validate_json(json_data)
        assert restored.id == sample_post.id
        assert restored.title == sample_post.title

    def test_reddit_comment_validation(self, sample_comment):
        """Test RedditComment model validation."""
        assert sample_comment.id == "def456"
        assert sample_comment.post_id == "abc123"
        assert sample_comment.depth == 0
        assert sample_comment.is_submitter is False

    def test_subreddit_info_validation(self, sample_subreddit_info):
        """Test SubredditInfo model validation."""
        assert sample_subreddit_info.display_name == "MechanicalKeyboards"
        assert sample_subreddit_info.subscribers == 1250000
        assert sample_subreddit_info.over18 is False


class TestAnalysisModels:
    """Test analysis data models."""

    def test_sentiment_result_validation(self, sample_sentiment):
        """Test SentimentResult model validation."""
        assert sample_sentiment.compound == 0.6249
        assert sample_sentiment.label == "positive"
        assert 0 <= sample_sentiment.positive <= 1
        assert 0 <= sample_sentiment.negative <= 1
        assert 0 <= sample_sentiment.neutral <= 1

    def test_sentiment_result_bounds(self):
        """Test SentimentResult boundary validation."""
        # Valid values
        valid = SentimentResult(
            compound=0.5, positive=0.3, negative=0.1, neutral=0.6, label="positive"
        )
        assert valid.compound == 0.5

        # Invalid compound score (out of range)
        with pytest.raises(ValidationError):
            SentimentResult(
                compound=1.5, positive=0.3, negative=0.1, neutral=0.6, label="positive"
            )

        # Invalid compound score (out of range)
        with pytest.raises(ValidationError):
            SentimentResult(
                compound=-1.5, positive=0.3, negative=0.1, neutral=0.6, label="positive"
            )


class TestResearchModels:
    """Test research data models."""

    def test_research_query_defaults(self):
        """Test ResearchQuery default values."""
        query = ResearchQuery(topic="test topic")
        assert query.time_filter == "month"
        assert query.sort == "relevance"
        assert query.max_posts == 100
        assert query.max_comments_per_post == 50
        assert query.include_sentiment is True
        assert query.include_trends is True
        assert query.llm_analysis is False

    def test_research_query_validation(self, sample_research_query):
        """Test ResearchQuery validation."""
        assert sample_research_query.topic == "mechanical keyboards 2026"
        assert len(sample_research_query.subreddits) == 2
        assert "MechanicalKeyboards" in sample_research_query.subreddits

    def test_research_job_status_enum(self, sample_research_job):
        """Test ResearchJob status enum."""
        assert sample_research_job.status == ResearchStatus.PENDING

        # Test all status values
        statuses = [
            ResearchStatus.PENDING,
            ResearchStatus.COLLECTING,
            ResearchStatus.ANALYZING,
            ResearchStatus.GENERATING,
            ResearchStatus.COMPLETED,
            ResearchStatus.FAILED,
        ]
        for status in statuses:
            assert isinstance(status.value, str)

    def test_research_job_json_roundtrip(self, sample_research_job):
        """Test ResearchJob JSON serialization roundtrip."""
        json_data = sample_research_job.model_dump_json()
        restored = ResearchJob.model_validate_json(json_data)

        assert restored.job_id == sample_research_job.job_id
        assert restored.query.topic == sample_research_job.query.topic
        assert restored.status == sample_research_job.status
