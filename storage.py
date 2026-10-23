
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone


DB_DIR = Path(__file__).resolve().parent / "db"


def get_time():
    return datetime.now(timezone.utc).isoformat()


def generate_id():
    return str(uuid.uuid4())


def read_data(file_name):
    DB_DIR.mkdir(exist_ok=True)

    file_path = DB_DIR / file_name

    if not file_path.exists():
        return {}

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(file_name, data):
    DB_DIR.mkdir(exist_ok=True)

    file_path = DB_DIR / file_name

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def read_request(request):
    try:
        data = json.loads(request)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("Invalid JSON request")

    if not isinstance(data, dict):
        raise ValueError("Request must be a JSON object")

    return data
