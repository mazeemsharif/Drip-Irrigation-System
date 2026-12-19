"""Persistence layer for Rural Smart Drip AI.
Writes farm state to Supabase (if SUPABASE_URL is set) AND saves a local JSON backup
so the app never loses data even without internet or Supabase.
"""
import os, json, time
from datetime import datetime

LOCAL_FILE = "farm_data.json"

def _default_state():
    return {
        "farm_id": "farm1",
        "farm_name": "Demo Rooftop Farm",
        "beds": [],
        "tank": 500.0,
        "tank_litres": 500.0,
        "history": [],
        "recommendations": [],
        "alerts": [],
        "chat": [],
        "updated_at": datetime.utcnow().isoformat(),
    }

def load_local() -> dict:
    if not os.path.exists(LOCAL_FILE):
        return _default_state()
    try:
        with open(LOCAL_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return _default_state()

def save_local(state: dict):
    state["updated_at"] = datetime.utcnow().isoformat()
    with open(LOCAL_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, default=str)

def sync_supabase(state: dict) -> bool:
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip() or os.getenv("SUPABASE_ANON_KEY", "").strip()
    if not url or not key:
        return False
    try:
        import requests
        headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates",
        }
        payload = {
            "farm_id": state.get("farm_id", "farm1"),
            "farm_name": state.get("farm_name", "Demo Rooftop Farm"),
            "state_json": state,
            "updated_at": datetime.utcnow().isoformat(),
        }
        r = requests.post(f"{url.rstrip('/')}/rest/v1/farm_state_snapshots",
                          headers=headers, json=payload, timeout=10)
        return r.status_code in (200, 201, 204)
    except Exception:
        return False

def save_state(state: dict) -> dict:
    save_local(state)
    state["synced_to_cloud"] = sync_supabase(state)
    return state

def append_irrigation_event(state: dict, plot_name: str, litres: float, source: str = "simulated"):
    event = {
        "id": f"evt_{int(time.time()*1000)}",
        "plot_name": plot_name,
        "litres": round(float(litres), 2),
        "source": source,
        "timestamp": datetime.utcnow().isoformat(),
    }
    state.setdefault("history", []).insert(0, event)
    state["history"] = state["history"][:500]
    return save_state(state)