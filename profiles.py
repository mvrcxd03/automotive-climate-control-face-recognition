import json
import os
import uuid
from typing import Dict, Tuple, List

PROFILES_PATH = "profiles.json"


def load_profiles(path: str = PROFILES_PATH) -> Dict[str, dict]:
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_profiles(profiles: Dict[str, dict], path: str = PROFILES_PATH) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2, ensure_ascii=False)


def create_driver_profile(display_name: str, setpoint: float) -> Tuple[str, dict]:
    driver_id = str(uuid.uuid4())[:8]  # ID scurt, suficient pentru proiect
    profile = {
        "name": display_name,
        "setpoint": float(setpoint)
    }
    return driver_id, profile


def get_driver_setpoint(driver_id: str, default: float = 22.0) -> float:
    profiles = load_profiles()
    return float(profiles.get(driver_id, {}).get("setpoint", default))


def list_drivers_for_dropdown() -> List[Tuple[str, str]]:
    """
    Returnează listă de tuple (driver_id, display_name)
    pentru dropdown.
    """
    profiles = load_profiles()
    items = [(did, profiles[did]["name"]) for did in profiles.keys()]
    items.sort(key=lambda x: x[1].lower())
    return items