"""Tests for configuration module."""

from src.config import Config


def test_required_columns_are_defined() -> None:
    """Configuration should define required schema columns."""
    assert isinstance(Config.REQUIRED_COLUMNS, list)
    assert "response_id" in Config.REQUIRED_COLUMNS
    assert "response_text" in Config.REQUIRED_COLUMNS


def test_get_data_file_path_raw() -> None:
    """Raw data path resolution should include data/raw segment."""
    path = Config.get_data_file_path("survey_data.csv", "raw")
    assert path.name == "survey_data.csv"
    assert "data" in str(path)
    assert "raw" in str(path)


def test_get_output_file_path_reports() -> None:
    """Report output path should resolve under outputs/reports."""
    path = Config.get_output_file_path("summary.txt", "reports")
    assert path.name == "summary.txt"
    assert "outputs" in str(path)
    assert "reports" in str(path)
