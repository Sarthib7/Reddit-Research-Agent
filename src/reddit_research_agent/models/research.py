"""Pydantic models for research jobs and reports."""

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from .analysis import PostAnalysis, SubredditBreakdown, TrendDataPoint
from .reddit import RedditPost


class ResearchQuery(BaseModel):
    """Parameters for a research job."""

    topic: str = Field(..., description="Research topic or search query")
    subreddits: list[str] | None = Field(
        None,
        description="List of subreddit names to search (auto-discover if None)",
    )
    time_filter: Literal["hour", "day", "week", "month", "year", "all"] = Field(
        default="month",
        description="Time filter for search results",
    )
    sort: Literal["relevance", "hot", "top", "new", "comments"] = Field(
        default="relevance",
        description="Sort order for search results",
    )
    max_posts: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum number of posts to collect",
    )
    max_comments_per_post: int = Field(
        default=50,
        ge=0,
        le=500,
        description="Maximum number of comments to fetch per post",
    )
    include_sentiment: bool = Field(
        default=True,
        description="Whether to perform sentiment analysis",
    )
    include_trends: bool = Field(
        default=True,
        description="Whether to detect trends over time",
    )
    llm_analysis: bool = Field(
        default=False,
        description="Whether to use LLM for enhanced analysis",
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "topic": "mechanical keyboards 2026",
                "subreddits": ["MechanicalKeyboards", "keyboards"],
                "time_filter": "month",
                "sort": "relevance",
                "max_posts": 100,
                "max_comments_per_post": 50,
                "include_sentiment": True,
                "include_trends": True,
                "llm_analysis": False,
            }
        }


class ResearchStatus(str, Enum):
    """Status of a research job."""

    PENDING = "pending"
    COLLECTING = "collecting"
    ANALYZING = "analyzing"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class ResearchJob(BaseModel):
    """A research job tracking execution state."""

    job_id: str = Field(..., description="Unique job identifier")
    query: ResearchQuery = Field(..., description="Research query parameters")
    status: ResearchStatus = Field(
        default=ResearchStatus.PENDING,
        description="Current job status",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Job creation timestamp",
    )
    completed_at: datetime | None = Field(
        None,
        description="Job completion timestamp",
    )
    total_posts: int = Field(default=0, description="Total posts collected")
    total_comments: int = Field(default=0, description="Total comments collected")
    error: str | None = Field(None, description="Error message if job failed")

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "job_id": "a1b2c3d4",
                "status": "completed",
                "created_at": "2026-03-15T10:00:00Z",
                "completed_at": "2026-03-15T10:15:00Z",
                "total_posts": 95,
                "total_comments": 1247,
            }
        }


class ResearchReport(BaseModel):
    """Complete research report with analysis results."""

    job: ResearchJob = Field(..., description="Associated research job")
    subreddits_searched: list[str] = Field(
        ..., description="List of subreddits that were searched"
    )
    posts_analyzed: list[PostAnalysis] = Field(
        default_factory=list,
        description="All analyzed posts with comments and sentiment",
    )
    overall_sentiment: dict = Field(
        default_factory=dict,
        description="Overall sentiment across all posts and comments",
    )
    trend_data: list[TrendDataPoint] = Field(
        default_factory=list,
        description="Time-series trend data",
    )
    top_posts: list[RedditPost] = Field(
        default_factory=list,
        description="Top posts by score",
    )
    key_opinions: list[str] = Field(
        default_factory=list,
        description="Key opinions extracted from top comments",
    )
    subreddit_breakdown: dict[str, SubredditBreakdown] = Field(
        default_factory=dict,
        description="Per-subreddit statistics",
    )
    markdown_report: str = Field(
        default="",
        description="Generated markdown report",
    )
    generated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Report generation timestamp",
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "job": {"job_id": "a1b2c3d4", "status": "completed"},
                "subreddits_searched": ["MechanicalKeyboards", "keyboards"],
                "overall_sentiment": {
                    "compound": 0.48,
                    "positive": 0.35,
                    "negative": 0.12,
                    "neutral": 0.53,
                    "label": "positive",
                },
                "markdown_report": "# Research Report: mechanical keyboards 2026\n\n...",
                "generated_at": "2026-03-15T10:15:00Z",
            }
        }
