"""SQLite database operations for Reddit research data."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from ..core.config import Settings
from ..core.exceptions import DatabaseError, JobNotFoundError
from ..models.analysis import SentimentResult
from ..models.reddit import RedditComment, RedditPost
from ..models.research import ResearchJob, ResearchQuery, ResearchStatus


class Database:
    """SQLite database manager for research data."""

    def __init__(self, db_path: Path | None = None):
        """Initialize database connection and create schema if needed."""
        if db_path is None:
            settings = Settings()
            db_path = settings.database_path

        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection with custom settings."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        """Create database schema if it doesn't exist."""
        with self._get_connection() as conn:
            conn.executescript(
                """
                -- Research jobs
                CREATE TABLE IF NOT EXISTS research_jobs (
                    job_id TEXT PRIMARY KEY,
                    topic TEXT NOT NULL,
                    subreddits TEXT,
                    time_filter TEXT DEFAULT 'month',
                    sort TEXT DEFAULT 'relevance',
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    total_posts INTEGER DEFAULT 0,
                    total_comments INTEGER DEFAULT 0,
                    error TEXT,
                    config TEXT
                );

                -- Collected posts
                CREATE TABLE IF NOT EXISTS posts (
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
                CREATE TABLE IF NOT EXISTS comments (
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
                CREATE TABLE IF NOT EXISTS sentiment_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    target_type TEXT NOT NULL,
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
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    markdown_content TEXT,
                    report_metadata TEXT,
                    llm_provider TEXT,
                    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (job_id) REFERENCES research_jobs(job_id)
                );

                -- Indexes for common queries
                CREATE INDEX IF NOT EXISTS idx_posts_job_id ON posts(job_id);
                CREATE INDEX IF NOT EXISTS idx_posts_subreddit ON posts(subreddit);
                CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created_utc);
                CREATE INDEX IF NOT EXISTS idx_comments_job_id ON comments(job_id);
                CREATE INDEX IF NOT EXISTS idx_comments_post_id ON comments(post_id);
                CREATE INDEX IF NOT EXISTS idx_sentiment_job_id ON sentiment_results(job_id);
                CREATE INDEX IF NOT EXISTS idx_sentiment_target ON sentiment_results(target_type, target_id);
                """
            )
            conn.commit()

    # === Research Jobs CRUD ===

    def create_job(self, job: ResearchJob) -> None:
        """Create a new research job."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO research_jobs
                    (job_id, topic, subreddits, time_filter, sort, status,
                     created_at, completed_at, total_posts, total_comments, error, config)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        job.job_id,
                        job.query.topic,
                        json.dumps(job.query.subreddits) if job.query.subreddits else None,
                        job.query.time_filter,
                        job.query.sort,
                        job.status.value,
                        job.created_at.isoformat(),
                        job.completed_at.isoformat() if job.completed_at else None,
                        job.total_posts,
                        job.total_comments,
                        job.error,
                        job.query.model_dump_json(),
                    ),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to create job: {e}") from e

    def get_job(self, job_id: str) -> ResearchJob:
        """Get a research job by ID."""
        try:
            with self._get_connection() as conn:
                row = conn.execute(
                    "SELECT * FROM research_jobs WHERE job_id = ?", (job_id,)
                ).fetchone()
                if not row:
                    raise JobNotFoundError(f"Job {job_id} not found")

                query = ResearchQuery.model_validate_json(row["config"])
                return ResearchJob(
                    job_id=row["job_id"],
                    query=query,
                    status=ResearchStatus(row["status"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    completed_at=(
                        datetime.fromisoformat(row["completed_at"])
                        if row["completed_at"]
                        else None
                    ),
                    total_posts=row["total_posts"],
                    total_comments=row["total_comments"],
                    error=row["error"],
                )
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get job: {e}") from e

    def update_job_status(
        self,
        job_id: str,
        status: ResearchStatus,
        error: str | None = None,
        completed_at: datetime | None = None,
    ) -> None:
        """Update job status and optionally set completion time and error."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    UPDATE research_jobs
                    SET status = ?, error = ?, completed_at = ?
                    WHERE job_id = ?
                    """,
                    (
                        status.value,
                        error,
                        completed_at.isoformat() if completed_at else None,
                        job_id,
                    ),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update job status: {e}") from e

    def update_job_counts(
        self, job_id: str, total_posts: int, total_comments: int
    ) -> None:
        """Update post and comment counts for a job."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    UPDATE research_jobs
                    SET total_posts = ?, total_comments = ?
                    WHERE job_id = ?
                    """,
                    (total_posts, total_comments, job_id),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update job counts: {e}") from e

    def list_jobs(self, limit: int = 50) -> list[ResearchJob]:
        """List recent research jobs."""
        try:
            with self._get_connection() as conn:
                rows = conn.execute(
                    """
                    SELECT * FROM research_jobs
                    ORDER BY created_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()

                jobs = []
                for row in rows:
                    query = ResearchQuery.model_validate_json(row["config"])
                    jobs.append(
                        ResearchJob(
                            job_id=row["job_id"],
                            query=query,
                            status=ResearchStatus(row["status"]),
                            created_at=datetime.fromisoformat(row["created_at"]),
                            completed_at=(
                                datetime.fromisoformat(row["completed_at"])
                                if row["completed_at"]
                                else None
                            ),
                            total_posts=row["total_posts"],
                            total_comments=row["total_comments"],
                            error=row["error"],
                        )
                    )
                return jobs
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to list jobs: {e}") from e

    # === Posts CRUD ===

    def save_post(self, job_id: str, post: RedditPost) -> None:
        """Save a Reddit post."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO posts
                    (id, job_id, title, selftext, author, subreddit, score,
                     upvote_ratio, num_comments, created_utc, url, permalink,
                     is_self, link_flair_text, awards_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        post.id,
                        job_id,
                        post.title,
                        post.selftext,
                        post.author,
                        post.subreddit,
                        post.score,
                        post.upvote_ratio,
                        post.num_comments,
                        post.created_utc.isoformat(),
                        post.url,
                        post.permalink,
                        post.is_self,
                        post.link_flair_text,
                        post.awards_count,
                    ),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save post: {e}") from e

    def get_posts_by_job(self, job_id: str) -> list[RedditPost]:
        """Get all posts for a job."""
        try:
            with self._get_connection() as conn:
                rows = conn.execute(
                    "SELECT * FROM posts WHERE job_id = ? ORDER BY created_utc DESC",
                    (job_id,),
                ).fetchall()

                return [
                    RedditPost(
                        id=row["id"],
                        title=row["title"],
                        selftext=row["selftext"],
                        author=row["author"],
                        subreddit=row["subreddit"],
                        score=row["score"],
                        upvote_ratio=row["upvote_ratio"],
                        num_comments=row["num_comments"],
                        created_utc=datetime.fromisoformat(row["created_utc"]),
                        url=row["url"],
                        permalink=row["permalink"],
                        is_self=bool(row["is_self"]),
                        link_flair_text=row["link_flair_text"],
                        awards_count=row["awards_count"],
                    )
                    for row in rows
                ]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get posts: {e}") from e

    # === Comments CRUD ===

    def save_comment(self, job_id: str, comment: RedditComment) -> None:
        """Save a Reddit comment."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO comments
                    (id, job_id, post_id, body, author, score, created_utc,
                     parent_id, depth, is_submitter)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        comment.id,
                        job_id,
                        comment.post_id,
                        comment.body,
                        comment.author,
                        comment.score,
                        comment.created_utc.isoformat(),
                        comment.parent_id,
                        comment.depth,
                        comment.is_submitter,
                    ),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save comment: {e}") from e

    def get_comments_by_post(self, post_id: str) -> list[RedditComment]:
        """Get all comments for a post."""
        try:
            with self._get_connection() as conn:
                rows = conn.execute(
                    """
                    SELECT * FROM comments
                    WHERE post_id = ?
                    ORDER BY score DESC, created_utc ASC
                    """,
                    (post_id,),
                ).fetchall()

                return [
                    RedditComment(
                        id=row["id"],
                        body=row["body"],
                        author=row["author"],
                        score=row["score"],
                        created_utc=datetime.fromisoformat(row["created_utc"]),
                        parent_id=row["parent_id"],
                        post_id=row["post_id"],
                        depth=row["depth"],
                        is_submitter=bool(row["is_submitter"]),
                    )
                    for row in rows
                ]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get comments: {e}") from e

    def get_comments_by_job(self, job_id: str) -> list[RedditComment]:
        """Get all comments for a job."""
        try:
            with self._get_connection() as conn:
                rows = conn.execute(
                    "SELECT * FROM comments WHERE job_id = ? ORDER BY created_utc DESC",
                    (job_id,),
                ).fetchall()

                return [
                    RedditComment(
                        id=row["id"],
                        body=row["body"],
                        author=row["author"],
                        score=row["score"],
                        created_utc=datetime.fromisoformat(row["created_utc"]),
                        parent_id=row["parent_id"],
                        post_id=row["post_id"],
                        depth=row["depth"],
                        is_submitter=bool(row["is_submitter"]),
                    )
                    for row in rows
                ]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get comments: {e}") from e

    # === Sentiment Results CRUD ===

    def save_sentiment(
        self, job_id: str, target_type: str, target_id: str, sentiment: SentimentResult
    ) -> None:
        """Save sentiment analysis result."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO sentiment_results
                    (job_id, target_type, target_id, compound, positive,
                     negative, neutral_score, label)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        job_id,
                        target_type,
                        target_id,
                        sentiment.compound,
                        sentiment.positive,
                        sentiment.negative,
                        sentiment.neutral,
                        sentiment.label,
                    ),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save sentiment: {e}") from e

    def get_sentiment(self, target_type: str, target_id: str) -> SentimentResult | None:
        """Get sentiment for a specific target."""
        try:
            with self._get_connection() as conn:
                row = conn.execute(
                    """
                    SELECT * FROM sentiment_results
                    WHERE target_type = ? AND target_id = ?
                    ORDER BY analyzed_at DESC
                    LIMIT 1
                    """,
                    (target_type, target_id),
                ).fetchone()

                if not row:
                    return None

                return SentimentResult(
                    compound=row["compound"],
                    positive=row["positive"],
                    negative=row["negative"],
                    neutral=row["neutral_score"],
                    label=row["label"],
                )
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get sentiment: {e}") from e

    # === Reports CRUD ===

    def save_report(
        self,
        job_id: str,
        markdown_content: str,
        metadata: dict[str, Any],
        llm_provider: str | None = None,
    ) -> None:
        """Save a generated report."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO reports
                    (job_id, markdown_content, report_metadata, llm_provider)
                    VALUES (?, ?, ?, ?)
                    """,
                    (job_id, markdown_content, json.dumps(metadata), llm_provider),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save report: {e}") from e

    def get_latest_report(self, job_id: str) -> tuple[str, dict] | None:
        """Get the latest report for a job."""
        try:
            with self._get_connection() as conn:
                row = conn.execute(
                    """
                    SELECT markdown_content, report_metadata
                    FROM reports
                    WHERE job_id = ?
                    ORDER BY generated_at DESC
                    LIMIT 1
                    """,
                    (job_id,),
                ).fetchone()

                if not row:
                    return None

                return (row["markdown_content"], json.loads(row["report_metadata"]))
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to get report: {e}") from e
