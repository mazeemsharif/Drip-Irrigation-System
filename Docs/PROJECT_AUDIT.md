# Project Audit — Rural Smart Drip AI (RoofDrip AI)

## 1. Scope & Method
Audit of current repository (`app.py`, `requirements.txt`, `README.md`). No source code was modified. Findings reflect only what exists in the repository as of this audit.

## 2. Current State Summary
- Framework: Streamlit (Python), single-file app (`app.py`, ~900+ lines).
- Dependencies: streamlit, groq, plotly, pandas, numpy, requests.
- Features implemented: 11-tab dashboard, 3D rooftop visualization, 3D animated weather scene (Three.js), Open-Meteo weather + 4-model ensemble, Groq AI assistant, virtual MQTT simulator, ESP32 HTTP polling (live mode), predictions, crop genomics, alerts.
- Persistence: **None** — all data lives in `st.session_state` and is lost on refresh.
- Authentication: **None**.
- Database: **None**.
- Backend APIs: **None**.
- Tests: **None**.

## 3. Findings (Classified)

### Critical
1. **No database.** All data (beds, tank, irrigation history, sensor readings, alerts, chat, MQTT log, faults) is stored in `st.session_state`. Lost on page refresh.
2. **No authentication.** No login, no user accounts, no user profiles.
3. **No multi-tenant isolation.** No farms, plots, members, or roles. `farm_id` in sidebar is only an MQTT topic string, not a real tenant.
4. **No backend modules or APIs.** All logic inline in `app.py`. No service/repository layers. No validation. No server-side authorization.

### High
5. No request validation (no Pydantic schemas).
6. No tests (unit, integration, backend).
7. Single-file monolith — hard to maintain, no separation of concerns.
8. No `sensor_devices` or `sensor_readings` tables; manual vs simulated vs device readings not separated in storage.
9. No `irrigation_recommendations` or `irrigation_events` tables; recommendation reasons and rule-engine version not stored.
10. No persistent irrigation history.

### Medium
11. No `audit_logs`.
12. No persistent AI chat history (`st.session_state.chat` only).
13. No `weather_observations` table; weather source not stored per observation.
14. No `alerts` table; alerts computed on the fly and lost.
15. Inline CSS and embedded Three.js HTML/JS inside `app.py`; no design system docs.
16. No WCAG 2.2 accessibility audit or responsive layout spec.
17. Virtual MQTT is a simulator, not real ingestion; no device authentication.
18. Hardcoded crop thresholds and Kc values — not in DB, not configurable per farm.

### Low
19. Groq API key fallback pattern (secrets → env var) is acceptable but model name (`llama-3.3-70b-versatile`) is hardcoded.
20. No documented environment variables beyond `GROQ_API_KEY`.
21. No CI/CD, no deployment configuration docs.
22. No logging beyond `st.sidebar.error` on device failure.

## 4. Implemented vs Planned (Strict Separation)

**Implemented (exists in code):**
- 11 tabs: 3D Weather Live, 3D Rooftop, Analytics, Weather & Plan, AI Advisor, IoT Hub, Virtual MQTT, Weather AI, Predictions, Crop Genomics, Setup guide.
- Crops dictionary (7 crops: Tomato, Chilli, Spinach, Okra, Brinjal, Cucumber, Mint) with `low` and `kc`.
- Rule-based `plan()` using ET₀ × Kc × area ÷ 0.9, rain skip (rain_p ≥ 70, rain_mm ≥ 3), moisture thresholds.
- Open-Meteo 7-day forecast + 4-model hourly ensemble (best_match, ECMWF, GFS, ICON) + geocoding.
- Groq `llama-3.3-70b-versatile` AI chat with live context.
- Plotly 3D rooftop (Mesh3d), gauges, line/bar/surface/radar/heatmap charts.
- Three.js animated weather scene via `streamlit.components.v1` with 10 weather modes.
- Virtual MQTT simulator (QoS 0/1, packet loss, fault injection).
- ESP32 HTTP polling in `tick()` when live mode enabled.
- Predictions: drying-rate forecast, 7-day tank budget, FAO-33 yield model.
- Genomics: 7 markers (DREB2A, NCED, P5CS, ERECTA, HSFA1, SOS1, HKT1), 4 genotype profiles, trait scores, stress risk, radar chart, CSV upload.
- Alerts: offline, low battery, weak WiFi, salty soil, pH out of range, stuck sensor, sudden drop, clogged emitter, tank low.

**Planned (does not exist):**
- PostgreSQL/Supabase database with 14 tables (`profiles`, `farms`, `farm_members`, `plots`, `crop_cycles`, `sensor_devices`, `sensor_readings`, `weather_observations`, `irrigation_recommendations`, `irrigation_events`, `alerts`, `ai_conversations`, `ai_messages`, `audit_logs`).
- Authentication (Supabase Auth), user profiles, farm memberships, roles/permissions.
- Backend modules (13): Authentication, User profiles, Farms, Farm memberships, Plots & crop cycles, Sensors, Sensor readings, Weather observations, Irrigation recommendations, Irrigation events, Water analytics, AI assistant, Alerts.
- Row-Level Security (RLS) policies.
- Migrations, seed data, ER diagram.
- Persistent storage for beds, tank, history, IoT, MQTT, faults, chat, alerts, recommendations, irrigation events, weather observations, audit logs.
- Real IoT ingestion (MQTT broker, device auth).
- Tests.
- Design system docs, screen specs, component inventory, responsive spec.
- CI/CD, documented environment variables, deployment config.

## 5. Recommended Smallest Maintainable Architecture
- Keep **Streamlit + Python** (existing stack, working).
- Add **Supabase (PostgreSQL + Auth)** for database and login.
- Add **Pydantic** for validation.
- Reorganize `app.py` into:
  - `services/` — 13 business modules
  - `repositories/` — DB access
  - `models/` — Pydantic schemas
  - `db/migrations/` — SQL migrations
- Add a small **FastAPI** service only for ESP32/MQTT ingestion (keeps Streamlit UI separate).
- Keep all existing demo features; back them with the database instead of session state.