"""Pydantic models for sentiment analysis and trend data."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from .reddit import RedditComment, RedditPost


class SentimentResult(BaseModel):
    """Sentiment analysis result from VADER."""

    compound: float = Field(
        ...,
        ge=-1.0,
        le=1.0,
        description="Compound sentiment score (-1 to +1)",
    )
    positive: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Positive sentiment component (0 to 1)",
    )
    negative: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Negative sentiment component (0 to 1)",
    )
    neutral: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Neutral sentiment component (0 to 1)",
    )
    label: Literal["positive", "negative", "neutral"] = Field(
        ...,
        description="Categorical sentiment label",
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "compound": 0.6249,
                "positive": 0.312,
                "negative": 0.0,
                "neutral": 0.688,
                "label": "positive",
            }
        }


class PostAnalysis(BaseModel):
    """Complete analysis of a Reddit post with comments."""

    post: RedditPost = Field(..., description="The analyzed post")
    comments: list[RedditComment] = Field(
        default_factory=list, description="Comments on the post"
    )
    post_sentiment: SentimentResult = Field(..., description="Sentiment of the post")
    comment_sentiments: list[SentimentResult] = Field(
        default_factory=list, description="Sentiments of all comments"
    )
    avg_comment_sentiment: float = Field(
        default=0.0,
        description="Average compound sentiment across all comments",
    )
    top_comments: list[RedditComment] = Field(
        default_factory=list, description="Top comments by score"
    )
    summary: str | None = Field(
        None, description="LLM-generated summary of the post and discussion"
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "post": {
                    "id": "abc123",
                    "title": "Best mechanical keyboards in 2026",
                    "author": "user1",
                    "subreddit": "MechanicalKeyboards",
                    "score": 142,
                },
                "post_sentiment": {
                    "compound": 0.5,
                    "positive": 0.3,
                    "negative": 0.0,
                    "neutral": 0.7,
                    "label": "positive",
                },
                "avg_comment_sentiment": 0.42,
                "summary": "Users generally recommend Keychron Q series...",
            }
        }


class TrendDataPoint(BaseModel):
    """A single data point in trend analysis."""

    date: datetime = Field(..., description="Date/time of this data point")
    post_count: int = Field(..., description="Number of posts in this time interval")
    avg_score: float = Field(..., description="Average post score in this interval")
    avg_sentiment: float = Field(
        ..., description="Average sentiment compound score in this interval"
    )
    top_post_id: str | None = Field(
        None, description="ID of the highest-scoring post in this interval"
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "date": "2026-03-15T00:00:00Z",
                "post_count": 23,
                "avg_score": 87.5,
                "avg_sentiment": 0.45,
                "top_post_id": "abc123",
            }
        }


class SubredditBreakdown(BaseModel):
    """Statistics breakdown for a single subreddit."""

    subreddit: str = Field(..., description="Subreddit name")
    post_count: int = Field(..., description="Number of posts collected")
    avg_score: float = Field(..., description="Average post score")
    avg_sentiment: float = Field(..., description="Average sentiment")
    total_comments: int = Field(..., description="Total comments across all posts")
    top_post_id: str | None = Field(None, description="ID of top post by score")

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "subreddit": "MechanicalKeyboards",
                "post_count": 45,
                "avg_score": 112.3,
                "avg_sentiment": 0.52,
                "total_comments": 1289,
                "top_post_id": "xyz789",
            }
        }
