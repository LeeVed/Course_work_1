from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
PATH_TO_EXCEL = DATA_DIR / "operations.xlsx"
PATH_TO_JSON = DATA_DIR / "user_settings.json"
PATH_TO_REPORT = DATA_DIR / "report.txt"
