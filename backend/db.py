import requests
from backend.config import settings

class SupabaseClient:
    def __init__(self):
        self.url = settings.SUPABASE_URL.rstrip("/")
        self.key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY

    def _headers(self):
        return {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    def select(self, table, params=None):
        r = requests.get(f"{self.url}/rest/v1/{table}", headers=self._headers(), params=params or {}, timeout=15)
        r.raise_for_status()
        return r.json()

    def insert(self, table, payload):
        r = requests.post(f"{self.url}/rest/v1/{table}", headers=self._headers(), json=payload, timeout=15)
        r.raise_for_status()
        return r.json()

    def update(self, table, params, payload):
        r = requests.patch(f"{self.url}/rest/v1/{table}", headers=self._headers(), params=params, json=payload, timeout=15)
        r.raise_for_status()
        return r.json()

    def delete(self, table, params):
        r = requests.delete(f"{self.url}/rest/v1/{table}", headers=self._headers(), params=params, timeout=15)
        r.raise_for_status()
        return True

db = SupabaseClient()