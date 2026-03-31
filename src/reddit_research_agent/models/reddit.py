"""Pydantic models for Reddit data structures."""

from datetime import datetime

from pydantic import BaseModel, Field


class RedditPost(BaseModel):
    """A Reddit submission/post."""

    id: str = Field(..., description="Reddit post ID (without prefix)")
    title: str = Field(..., description="Post title")
    selftext: str | None = Field(None, description="Post body text (for self posts)")
    author: str = Field(..., description="Author username")
    subreddit: str = Field(..., description="Subreddit name (without r/ prefix)")
    score: int = Field(..., description="Post score (upvotes - downvotes)")
    upvote_ratio: float = Field(..., description="Ratio of upvotes to total votes")
    num_comments: int = Field(..., description="Number of comments")
    created_utc: datetime = Field(..., description="Post creation timestamp (UTC)")
    url: str = Field(..., description="URL of the post content")
    permalink: str = Field(..., description="Permalink to the post on Reddit")
    is_self: bool = Field(..., description="Whether this is a self post (text post)")
    link_flair_text: str | None = Field(None, description="Post flair text")
    awards_count: int = Field(default=0, description="Total number of awards received")

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "id": "abc123",
                "title": "Best mechanical keyboards in 2026",
                "selftext": "I'm looking for recommendations...",
                "author": "keyboard_enthusiast",
                "subreddit": "MechanicalKeyboards",
                "score": 142,
                "upvote_ratio": 0.95,
                "num_comments": 87,
                "created_utc": "2026-03-15T10:30:00Z",
                "url": "https://reddit.com/r/MechanicalKeyboards/comments/abc123",
                "permalink": "/r/MechanicalKeyboards/comments/abc123",
                "is_self": True,
                "link_flair_text": "Question",
                "awards_count": 3,
            }
        }


class RedditComment(BaseModel):
    """A Reddit comment."""

    id: str = Field(..., description="Reddit comment ID (without prefix)")
    body: str = Field(..., description="Comment text content")
    author: str = Field(..., description="Author username")
    score: int = Field(..., description="Comment score (upvotes - downvotes)")
    created_utc: datetime = Field(..., description="Comment creation timestamp (UTC)")
    parent_id: str = Field(
        ..., description="ID of parent comment or post (with t1_/t3_ prefix)"
    )
    post_id: str = Field(..., description="ID of the parent post (without prefix)")
    depth: int = Field(default=0, description="Comment depth in thread (0 = top-level)")
    is_submitter: bool = Field(
        default=False, description="Whether comment author is the post author"
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "id": "def456",
                "body": "I recommend the Keychron Q1, it's excellent value.",
                "author": "another_user",
                "score": 23,
                "created_utc": "2026-03-15T11:00:00Z",
                "parent_id": "t3_abc123",
                "post_id": "abc123",
                "depth": 0,
                "is_submitter": False,
            }
        }


class SubredditInfo(BaseModel):
    """Metadata about a subreddit."""

    name: str = Field(..., description="Subreddit full name (with r/ prefix)")
    display_name: str = Field(..., description="Subreddit display name (without r/)")
    title: str = Field(..., description="Subreddit title")
    description: str | None = Field(None, description="Subreddit description")
    subscribers: int = Field(..., description="Number of subscribers")
    active_users: int | None = Field(None, description="Number of active users (online)")
    created_utc: datetime = Field(..., description="Subreddit creation timestamp (UTC)")
    over18: bool = Field(default=False, description="Whether subreddit is NSFW")

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "name": "r/MechanicalKeyboards",
                "display_name": "MechanicalKeyboards",
                "title": "Mechanical Keyboards",
                "description": "A community for mechanical keyboard enthusiasts",
                "subscribers": 1250000,
                "active_users": 3500,
                "created_utc": "2010-09-15T00:00:00Z",
                "over18": False,
            }
        }
