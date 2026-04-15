"""Generate synthetic employee engagement survey data for local development."""

from __future__ import annotations

from datetime import datetime
import random
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import Config


def _build_response_text(is_dissatisfied: bool) -> str:
    """Create a realistic response sentence using configured theme phrases."""
    if is_dissatisfied:
        theme = random.choice(list(Config.DISSATISFACTION_THEMES.keys()))
        phrase = random.choice(Config.DISSATISFACTION_THEMES[theme])
        return f"I am concerned about {phrase}."

    satisfied_phrases = [
        "the team collaboration",
        "clear goals and communication",
        "my learning opportunities",
        "support from my manager",
        "the flexibility and work environment",
    ]
    return f"I appreciate {random.choice(satisfied_phrases)}."


def generate_sample_dataframe(num_rows: int = 750) -> pd.DataFrame:
    """Generate a synthetic survey dataset with required columns."""
    random.seed(42)
    survey_dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")

    rows = []
    for idx in range(1, num_rows + 1):
        satisfaction = random.randint(Config.SATISFACTION_MIN, Config.SATISFACTION_MAX)
        is_dissatisfied = satisfaction <= Config.SATISFACTION_THRESHOLD
        rows.append(
            {
                "response_id": f"R{idx:05d}",
                "employee_id": f"E{random.randint(1, Config.SAMPLE_NUM_EMPLOYEES):04d}",
                "department": random.choice(Config.DEPARTMENTS),
                "survey_date": random.choice(survey_dates).strftime(Config.DATE_FORMAT),
                "satisfaction_score": satisfaction,
                "response_text": _build_response_text(is_dissatisfied),
                "survey_round": random.randint(1, Config.SAMPLE_SURVEY_ROUNDS),
                "age_group": random.choice(Config.AGE_GROUPS),
                "tenure_years": round(random.uniform(0.5, 12.0), 1),
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    """Generate and save sample dataset to data/sample and data/raw."""
    Config.ensure_directories()
    df = generate_sample_dataframe()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sample_output = Config.get_data_file_path(f"survey_data_sample_{timestamp}.csv", "sample")
    raw_output = Config.get_data_file_path("survey_data.csv", "raw")

    df.to_csv(sample_output, index=False)
    df.to_csv(raw_output, index=False)

    print(f"Generated {len(df)} rows")
    print(f"Sample file: {sample_output}")
    print(f"Raw file: {raw_output}")


if __name__ == "__main__":
    main()
