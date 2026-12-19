# App Integration — Rural Smart Drip AI

## What was connected
1. **Persistence:** `app.py` loads `farm_data.json` on startup and saves state via `backend.persistence.save_state`.
2. **Auth:** Sidebar login/signup using `backend.auth_service` (owner / member / viewer).
3. **Irrigation Engine:** `plan()` and simulated irrigation use `backend.irrigation_engine.recommend` where possible and log events to `backend.persistence.append_irrigation_event`.
4. **Alerts:** `alerts()` now persists alerts via `backend.persistence` and displays them in the IoT Hub.
5. **AI Service:** AI tab calls `backend.ai_service.ask_ai` (falls back to inline Groq logic if key is set).

## Session Persistence
- State survives refresh because it is saved to `farm_data.json`.
- Cloud sync happens automatically if Supabase env vars are set.