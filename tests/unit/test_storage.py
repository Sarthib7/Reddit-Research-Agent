"""Unit tests for storage layer."""

import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from reddit_research_agent.core.exceptions import JobNotFoundError
from reddit_research_agent.models.research import ResearchStatus
from reddit_research_agent.storage.cache import CacheService
from reddit_research_agent.storage.database import Database
from reddit_research_agent.storage.export import ExportService


class TestDatabase:
    """Test database operations."""

    def test_database_initialization(self, temp_db):
        """Test database schema creation."""
        assert temp_db.db_path.exists()

    def test_create_and_get_job(self, temp_db, sample_research_job):
        """Test creating and retrieving a job."""
        # Create job
        temp_db.create_job(sample_research_job)

        # Retrieve job
        job = temp_db.get_job(sample_research_job.job_id)
        assert job.job_id == sample_research_job.job_id
        assert job.query.topic == sample_research_job.query.topic
        assert job.status == ResearchStatus.PENDING

    def test_get_nonexistent_job(self, temp_db):
        """Test getting a job that doesn't exist."""
        with pytest.raises(JobNotFoundError):
            temp_db.get_job("nonexistent_id")

    def test_update_job_status(self, temp_db, sample_research_job):
        """Test updating job status."""
        temp_db.create_job(sample_research_job)

        # Update status
        completed_at = datetime.utcnow()
        temp_db.update_job_status(
            sample_research_job.job_id,
            ResearchStatus.COMPLETED,
            completed_at=completed_at,
        )

        # Verify update
        job = temp_db.get_job(sample_research_job.job_id)
        assert job.status == ResearchStatus.COMPLETED
        assert job.completed_at is not None

    def test_update_job_counts(self, temp_db, sample_research_job):
        """Test updating job post/comment counts."""
        temp_db.create_job(sample_research_job)

        # Update counts
        temp_db.update_job_counts(sample_research_job.job_id, 50, 250)

        # Verify update
        job = temp_db.get_job(sample_research_job.job_id)
        assert job.total_posts == 50
        assert job.total_comments == 250

    def test_save_and_get_post(self, temp_db, sample_research_job, sample_post):
        """Test saving and retrieving posts."""
        temp_db.create_job(sample_research_job)
        temp_db.save_post(sample_research_job.job_id, sample_post)

        # Retrieve posts
        posts = temp_db.get_posts_by_job(sample_research_job.job_id)
        assert len(posts) == 1
        assert posts[0].id == sample_post.id
        assert posts[0].title == sample_post.title

    def test_save_and_get_comment(self, temp_db, sample_research_job, sample_comment):
        """Test saving and retrieving comments."""
        temp_db.create_job(sample_research_job)
        temp_db.save_comment(sample_research_job.job_id, sample_comment)

        # Retrieve comments by post
        comments = temp_db.get_comments_by_post(sample_comment.post_id)
        assert len(comments) == 1
        assert comments[0].id == sample_comment.id
        assert comments[0].body == sample_comment.body

    def test_save_and_get_sentiment(self, temp_db, sample_research_job, sample_sentiment):
        """Test saving and retrieving sentiment results."""
        temp_db.create_job(sample_research_job)

        # Save sentiment
        temp_db.save_sentiment(
            sample_research_job.job_id, "post", "abc123", sample_sentiment
        )

        # Retrieve sentiment
        sentiment = temp_db.get_sentiment("post", "abc123")
        assert sentiment is not None
        assert sentiment.compound == sample_sentiment.compound
        assert sentiment.label == sample_sentiment.label

    def test_list_jobs(self, temp_db, sample_research_job):
        """Test listing jobs."""
        # Create multiple jobs
        for i in range(3):
            job = sample_research_job.model_copy(update={"job_id": f"job_{i}"})
            temp_db.create_job(job)

        # List jobs
        jobs = temp_db.list_jobs(limit=10)
        assert len(jobs) == 3


class TestCacheService:
    """Test cache service."""

    def test_cache_initialization(self):
        """Test cache initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))
            assert cache.cache is not None

    def test_cache_get_set(self):
        """Test cache get and set operations."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))

            # Set value
            cache.set("test_key", "test_value")

            # Get value
            value = cache.get("test_key")
            assert value == "test_value"

    def test_cache_get_nonexistent(self):
        """Test getting a non-existent cache key."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))
            value = cache.get("nonexistent")
            assert value is None

    def test_cache_delete(self):
        """Test cache deletion."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))

            # Set and delete
            cache.set("test_key", "test_value")
            cache.delete("test_key")

            # Verify deleted
            value = cache.get("test_key")
            assert value is None

    def test_cache_clear(self):
        """Test cache clear operation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))

            # Set multiple values
            cache.set("key1", "value1")
            cache.set("key2", "value2")

            # Clear cache
            cache.clear()

            # Verify all cleared
            assert cache.get("key1") is None
            assert cache.get("key2") is None

    def test_cache_get_or_fetch(self):
        """Test get_or_fetch pattern."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))

            call_count = 0

            def fetch_fn():
                nonlocal call_count
                call_count += 1
                return "fetched_value"

            # First call should fetch
            value1 = cache.get_or_fetch("test_key", fetch_fn)
            assert value1 == "fetched_value"
            assert call_count == 1

            # Second call should use cache
            value2 = cache.get_or_fetch("test_key", fetch_fn)
            assert value2 == "fetched_value"
            assert call_count == 1  # Not incremented

    def test_cache_stats(self):
        """Test cache statistics."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = CacheService(cache_dir=Path(tmpdir))

            # Add some data
            cache.set("key1", "value1")
            cache.set("key2", "value2")

            # Get stats
            stats = cache.stats()
            assert "size" in stats
            assert "volume" in stats
            assert stats["size"] >= 0


class TestExportService:
    """Test export service."""

    def test_export_json(self, sample_post):
        """Test JSON export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_service = ExportService(export_dir=Path(tmpdir))

            # Export single post
            output_path = export_service.export_json(sample_post, "test.json")
            assert output_path.exists()
            assert output_path.suffix == ".json"

            # Verify content
            import json

            with open(output_path, "r") as f:
                data = json.load(f)
                assert data["id"] == sample_post.id

    def test_export_json_list(self, sample_post):
        """Test JSON export with list of models."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_service = ExportService(export_dir=Path(tmpdir))

            # Export list
            posts = [sample_post, sample_post.model_copy(update={"id": "xyz789"})]
            output_path = export_service.export_json(posts, "posts.json")
            assert output_path.exists()

            # Verify content
            import json

            with open(output_path, "r") as f:
                data = json.load(f)
                assert isinstance(data, list)
                assert len(data) == 2

    def test_export_csv(self, sample_post):
        """Test CSV export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_service = ExportService(export_dir=Path(tmpdir))

            # Export posts
            posts = [sample_post]
            output_path = export_service.export_csv(posts, "test.csv")
            assert output_path.exists()
            assert output_path.suffix == ".csv"

            # Verify CSV has content
            with open(output_path, "r") as f:
                content = f.read()
                assert "abc123" in content
                assert "keyboard_enthusiast" in content

    def test_export_markdown(self):
        """Test markdown export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_service = ExportService(export_dir=Path(tmpdir))

            # Export markdown
            markdown_content = "# Test Report\n\nThis is a test."
            output_path = export_service.export_markdown(markdown_content, "report.md")
            assert output_path.exists()
            assert output_path.suffix == ".md"

            # Verify content
            with open(output_path, "r") as f:
                content = f.read()
                assert "# Test Report" in content

    def test_export_posts_helper(self, sample_post):
        """Test export_posts helper method."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_service = ExportService(export_dir=Path(tmpdir))

            posts = [sample_post]

            # Export as JSON
            json_path = export_service.export_posts(posts, "job123", format="json")
            assert json_path.name == "job123_posts.json"
            assert json_path.exists()

            # Export as CSV
            csv_path = export_service.export_posts(posts, "job123", format="csv")
            assert csv_path.name == "job123_posts.csv"
            assert csv_path.exists()
