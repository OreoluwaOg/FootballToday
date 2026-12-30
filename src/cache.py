from pathlib import Path
import json

def cache_dir():
    return Path(__file__).parent / "cache"

def save_data(cache_path,data):
    cache_dir().mkdir(exist_ok=True)
    path = cache_dir() / f"{cache_path}.json"
    path.write_text(json.dumps(data,indent=4),encoding="UTF-8")

def load_data(cache_path):
    path = cache_dir() / f"{cache_path}.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="UTF-8"))
    except json.JSONDecodeError:
        return None