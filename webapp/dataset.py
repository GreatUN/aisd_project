import json
from pathlib import Path
import re

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
MAX_ROWS_PER_RUN = 500_000


def find_dataset():
    candidates = [
        DATA_DIR / "chicago_taxi_trips_full.csv",
        DATA_DIR / "chicago_taxi_trips_50000.csv",
        PROJECT_DIR / "first_100k.csv",
    ]
    return next((path for path in candidates if path.is_file()), None)


def dataset_rows(path):
    if path.name == "chicago_taxi_trips_50000.csv":
        return 50_000
    if path.name == "first_100k.csv":
        return 100_000
    metadata_path = DATA_DIR / "chicago_taxi_trips_full.json"
    if metadata_path.is_file():
        try:
            return json.loads(metadata_path.read_text(encoding="utf-8")).get("rows")
        except (OSError, json.JSONDecodeError):
            pass
    return None


def load_demo_frame(columns):
    path = find_dataset()
    if path is None:
        raise FileNotFoundError("Не найден файл датасета такси Чикаго")
    wanted = set(columns)

    def normalize(column):
        return re.sub(r"[^a-z0-9]+", "_", column.strip().lower()).strip("_")

    frame = pd.read_csv(
        path,
        usecols=lambda column: normalize(column) in wanted,
        nrows=MAX_ROWS_PER_RUN,
        low_memory=False,
        encoding="utf-8-sig",
    )
    frame = frame.rename(columns={column: normalize(column) for column in frame.columns})
    missing = wanted - set(frame.columns)
    if missing:
        raise ValueError(f"В датасете отсутствуют необходимые поля: {', '.join(sorted(missing))}")
    return frame, path, len(frame)
