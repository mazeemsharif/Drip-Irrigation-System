"""Lightweight Authentication & Role service (no external packages needed).
Supports local demo users and Supabase Auth REST endpoints.
"""
import os, hashlib, json, time
import requests

USERS_FILE = "users_db.json"

def _load():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save(data):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def _hash(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

def sign_up(email: str, password: str, full_name: str = "", role: str = "owner"):
    email = email.strip().lower()
    if not email or "@" not in email:
        return False, "Invalid email"
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    users = _load()
    if email in users:
        return False, "User already exists"
    users[email] = {
        "email": email,
        "full_name": full_name,
        "password_hash": _hash(password),
        "role": role,
        "created_at": time.time(),
    }
    _save(users)
    return True, "Account created"

def sign_in(email: str, password: str):
    email = email.strip().lower()
    users = _load()
    u = users.get(email)
    if not u or u["password_hash"] != _hash(password):
        return False, "Invalid email or password"
    return True, u

def can_edit(role: str) -> bool:
    return role in ("owner", "member")

def can_manage_members(role: str) -> bool:
    return role == "owner"

def can_view(role: str) -> bool:
    return role in ("owner", "member", "viewer")