"""Export utilities for converting Pydantic models to JSON and CSV."""

import csv
import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from ..core.config import Settings
from ..core.exceptions import ExportError
from ..models.reddit import RedditComment, RedditPost


class ExportService:
    """Service for exporting data to various formats."""

    def __init__(self, export_dir: Path | None = None):
        """Initialize export service."""
        if export_dir is None:
            settings = Settings()
            export_dir = settings.export_dir

        self.export_dir = export_dir
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export_json(
        self, data: list[BaseModel] | BaseModel, output_path: Path | str
    ) -> Path:
        """Export Pydantic models to JSON file."""
        try:
            output_path = Path(output_path)
            if not output_path.is_absolute():
                output_path = self.export_dir / output_path

            # Ensure parent directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Convert to dict
            if isinstance(data, list):
                json_data = [item.model_dump(mode="json") for item in data]
            else:
                json_data = data.model_dump(mode="json")

            # Write JSON file
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False, default=str)

            return output_path
        except Exception as e:
            raise ExportError(f"Failed to export to JSON: {e}") from e

    def export_csv(self, data: list[BaseModel], output_path: Path | str) -> Path:
        """Export Pydantic models to CSV file."""
        try:
            if not data:
                raise ExportError("Cannot export empty data to CSV")

            output_path = Path(output_path)
            if not output_path.is_absolute():
                output_path = self.export_dir / output_path

            # Ensure parent directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Convert to dicts
            rows = [item.model_dump(mode="json") for item in data]

            # Get all unique fields from all rows
            fieldnames = set()
            for row in rows:
                fieldnames.update(self._flatten_dict(row).keys())
            fieldnames = sorted(fieldnames)

            # Write CSV file
            with open(output_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for row in rows:
                    flat_row = self._flatten_dict(row)
                    writer.writerow(flat_row)

            return output_path
        except Exception as e:
            raise ExportError(f"Failed to export to CSV: {e}") from e

    def _flatten_dict(self, d: dict[str, Any], parent_key: str = "") -> dict[str, Any]:
        """Flatten nested dictionary for CSV export."""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}.{k}" if parent_key else k

            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key).items())
            elif isinstance(v, list):
                # Convert lists to JSON strings for CSV
                items.append((new_key, json.dumps(v)))
            else:
                items.append((new_key, v))

        return dict(items)

    def export_posts(
        self, posts: list[RedditPost], job_id: str, format: str = "json"
    ) -> Path:
        """Export posts to JSON or CSV."""
        filename = f"{job_id}_posts.{format}"

        if format == "json":
            return self.export_json(posts, filename)
        elif format == "csv":
            return self.export_csv(posts, filename)
        else:
            raise ExportError(f"Unsupported format: {format}")

    def export_comments(
        self, comments: list[RedditComment], job_id: str, format: str = "json"
    ) -> Path:
        """Export comments to JSON or CSV."""
        filename = f"{job_id}_comments.{format}"

        if format == "json":
            return self.export_json(comments, filename)
        elif format == "csv":
            return self.export_csv(comments, filename)
        else:
            raise ExportError(f"Unsupported format: {format}")

    def export_markdown(self, content: str, output_path: Path | str) -> Path:
        """Export markdown content to file."""
        try:
            output_path = Path(output_path)
            if not output_path.is_absolute():
                output_path = self.export_dir / output_path

            # Ensure parent directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Write markdown file
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)

            return output_path
        except Exception as e:
            raise ExportError(f"Failed to export markdown: {e}") from e


# Global export service instance
_export_service: ExportService | None = None


def get_export_service() -> ExportService:
    """Get the global export service instance (singleton pattern)."""
    global _export_service
    if _export_service is None:
        _export_service = ExportService()
    return _export_service
