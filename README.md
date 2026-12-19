# 🌱 Urban Smart Drip AI (RoofDrip AI)

**Intelligent Rooftop Drip Irrigation & Farm Management Platform**

Urban Smart Drip AI is a full-stack, farmer-friendly irrigation management prototype built for hackathons and real-world urban agriculture. It combines live weather forecasting, a rule-based irrigation engine, 3D rooftop visualization, an AI farming assistant, IoT/MQTT simulation, predictive analytics, and crop genomics into one unified dashboard.

---

## ✨ Key Features

### 🏠 11-Tab Interactive Dashboard
1. **3D Weather Live** — Animated Three.js 3D rooftop scene with 10 weather modes (clear, rain, storm, hail, wind, heat, frost, fog, flood, cyclone), draggable camera, forecast playback, and intensity controls.
2. **3D Rooftop** — Interactive Plotly 3D model of your roof, soil beds, drip lines, plants, water tank level, and per-bed moisture gauges.
3. **Analytics** — 48-hour moisture trends, water usage per bed, 3D moisture surface, and CSV data export.
4. **Weather & Plan** — 7-day Open-Meteo forecast (rain, temperature, ET₀) and today's irrigation action table.
5. **AI Advisor** — Groq-powered chat assistant grounded in live farm context (beds, tank, weather, plan).
6. **IoT Hub** — Device status table, smart alerts (offline, low battery, weak Wi-Fi, salinity, pH, stuck sensor, leak, clogged emitter, low tank), EC & battery charts, and ESP32 starter code.
7. **Virtual MQTT** — Simulated cloud broker with QoS 0/1, packet loss, fault injection, and live message log.
8. **Weather AI** — 4-model ensemble forecast (best_match, ECMWF, GFS, ICON) with uncertainty bands, what-if temperature/rain sliders, time-travel slider, soil moisture prediction, and farm risk calendar.
9. **Predictions** — Drying-rate forecast (hours until water needed), 7-day tank budget, and FAO-33 yield outlook.
10. **Crop Genomics** — 7 gene markers, 4 genotype profiles, stress risk scoring, radar chart, CSV upload for custom genotypes, and variety recommendations.
11. **Setup Guide** — Hardware list, ESP32 JSON format, and safety notes.

### 🔐 Authentication & Roles
- Sign Up / Sign In flow with SHA-256 hashed passwords (`backend/auth_service.py`).
- Roles: **owner**, **member**, **viewer** with permission checks (`can_edit`, `can_manage_members`, `can_view`).

### 💾 Persistence
- **Local JSON** (`farm_data.json`, `users_db.json`) — survives page refresh, works offline.
- **Optional Supabase Cloud Sync** — automatically syncs snapshots to `farm_state_snapshots` if `SUPABASE_URL` and keys are set.

### ⚙️ Modular Backend (`backend/`)
- `config.py` — environment settings
- `db.py` — Supabase REST client
- `models.py` — Pydantic validation schemas
- `irrigation_engine.py` — rule engine (ET₀ × Kc × area ÷ 0.9, rain skip, moisture thresholds)
- `ai_service.py` — Groq AI integration
- `alert_service.py` — alert builder
- `auth_service.py` — authentication & roles
- `persistence.py` — local + cloud persistence
- `tests/` — unit tests for irrigation engine and auth

### 🗄️ Database Schema (`db/`)
- **14 PostgreSQL tables** with UUID keys, foreign keys, indexes, UTC timestamps, and Row-Level Security (RLS):
  `profiles`, `farms`, `farm_members`, `plots`, `crop_cycles`, `sensor_devices`, `sensor_readings`, `weather_observations`, `irrigation_recommendations`, `irrigation_events`, `alerts`, `ai_conversations`, `ai_messages`, `audit_logs`.
- Migration: `db/migrations/001_initial_schema.sql`
- Seed data: `db/seed_demo_data.sql`

### 📚 Documentation (`Docs/`)
Complete project documentation:
- **Audit:** `PROJECT_AUDIT.md`, `CURRENT_ARCHITECTURE.md`, `TECHNICAL_DEBT.md`, `IMPLEMENTATION_ROADMAP.md`
- **Requirements:** `PRODUCT_REQUIREMENTS.md`, `USER_JOURNEYS.md`, `FEATURE_MATRIX.md`, `ACCEPTANCE_CRITERIA.md`
- **Design:** `DESIGN_SYSTEM.md`, `SCREEN_SPECIFICATIONS.md`, `COMPONENT_INVENTORY.md`, `RESPONSIVE_LAYOUT_SPEC.md`
- **Database & Backend:** `DATABASE_SCHEMA.md`, `BACKEND_API.md`, `AUTHENTICATION.md`, `PERSISTENCE.md`, `APP_INTEGRATION.md`

---

## 🚀 Run Locally

### Prerequisites
- Python 3.12 (recommended)
- pip

### Installation
```bash
# 1. Clone the repository
git clone https://github.com/mazeemsharif/Drip-Irrigation-System.git
cd Drip-Irrigation-System

# 2. Install dependencies
py -3.12 -m pip install -r requirements.txt

# 3. Run the app
py -3.12 -m streamlit run app.py
The app will open at http://localhost:8501.

Demo Login
Click the Sign Up tab in the sidebar.

Enter any email, a password (min 6 characters), and your name.

Click Create Account, then switch to Sign In and log in.

Click ⏱ Next 10 min to simulate sensor activity and start saving state.

🔑 Environment Variables (Optional)
The app runs in demo mode without any keys, but AI and cloud sync require them.

Create .streamlit/secrets.toml locally (do not commit this file to GitHub):

toml
GROQ_API_KEY = "gsk_your_groq_key_here"
# Optional Supabase cloud sync
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_ANON_KEY = "your-anon-key"
SUPABASE_SERVICE_ROLE_KEY = "your-service-role-key"
Variable	Purpose
GROQ_API_KEY	Enables the AI Advisor tab (Groq openai/gpt-oss-120b)
SUPABASE_URL	Supabase project URL for cloud persistence
SUPABASE_ANON_KEY	Supabase public anon key
SUPABASE_SERVICE_ROLE_KEY	Supabase server-side key (never expose to frontend)
Security note: .streamlit/secrets.toml is listed in .gitignore. Never push API keys to GitHub. For Streamlit Cloud deployment, add secrets in App Settings → Secrets.

🌐 Deploy on Streamlit Community Cloud
Go to share.streamlit.io and sign in with GitHub.

Click Create app → Deploy from GitHub.

Select:

Repository: mazeemsharif/Drip-Irrigation-System

Branch: main

Main file path: app.py

Open Advanced settings → Secrets and paste:

toml
GROQ_API_KEY = "your_NEW_gsk_key_here"
Click Deploy.

🛠️ Tech Stack
Layer	Technology
Frontend / UI	Streamlit, custom CSS, Plotly, Three.js (streamlit.components.v1)
Backend	Python modular monolith (backend/)
Database Schema	PostgreSQL 15+ (Supabase), Row-Level Security
Auth	Local hashed auth (auth_service.py), Supabase Auth migration path
AI	Groq API (openai/gpt-oss-120b)
Weather	Open-Meteo (forecast, 4-model ensemble, geocoding)
Data	Pandas, NumPy
Validation	Pydantic
IoT / MQTT	ESP32 HTTP polling + virtual MQTT simulator (future: real MQTT broker)
Testing	pytest (backend/tests/)
📁 Project Structure
text
Drip-Irrigation-System/
├── app.py                          # Streamlit application (11 tabs)
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .gitignore                      # Excludes secrets and local data
├── backend/
│   ├── __init__.py
│   ├── config.py                   # Environment settings
│   ├── db.py                       # Supabase REST client
│   ├── models.py                   # Pydantic schemas
│   ├── irrigation_engine.py        # Rule-based irrigation logic
│   ├── ai_service.py               # Groq AI helper
│   ├── alert_service.py            # Alert builder
│   ├── auth_service.py             # Auth & roles
│   ├── persistence.py              # Local + cloud persistence
│   └── tests/
│       ├── test_irrigation_engine.py
│       └── test_auth.py
├── db/
│   ├── migrations/
│   │   └── 001_initial_schema.sql  # 14 tables + RLS
│   └── seed_demo_data.sql
└── Docs/
    ├── ACCEPTANCE_CRITERIA.md
    ├── APP_INTEGRATION.md
    ├── AUTHENTICATION.md
    ├── BACKEND_API.md
    ├── COMPONENT_INVENTORY.md
    ├── CURRENT_ARCHITECTURE.md
    ├── DATABASE_SCHEMA.md
    ├── DESIGN_SYSTEM.md
    ├── FEATURE_MATRIX.md
    ├── IMPLEMENTATION_ROADMAP.md
    ├── PERSISTENCE.md
    ├── PRODUCT_REQUIREMENTS.md
    ├── PROJECT_AUDIT.md
    ├── RESPONSIVE_LAYOUT_SPEC.md
    ├── SCREEN_SPECIFICATIONS.md
    ├── TECHNICAL_DEBT.md
    └── USER_JOURNEYS.md
🧪 Running Tests
bash
py -3.12 -m pytest backend/tests/ -v
⚠️ Important Limitations (Demo Mode)
Sensor readings are simulated unless a live ESP32 URL is configured.

Virtual MQTT is a simulator, not a real broker.

Crop thresholds and litre estimates are illustrative and need local agronomic validation.

Local JSON persistence is per-machine; cloud sync requires Supabase setup.

No physical pump or valve control is implemented — recommendations and logs only.

🗺️ Roadmap (Completed Phases)
✅ Phase 0: Project audit docs

✅ Phase 1: Product requirements & user journeys

✅ Phase 2: Design system & responsive specs

✅ Phase 3: Database schema (14 tables + RLS)

✅ Phase 4: Modular backend services

✅ Phase 5: Authentication & roles

✅ Phase 6: Persistence layer

✅ Phase 7: App integration

✅ Phase 8: Verification & packaging

✅ Phase 9: GitHub repository setup & cleanup

⏳ Phase 10: Streamlit Cloud deployment (ready to deploy)

👥 Team
Built for the Pak Angels Hackathon.

Creator: Mazeem Sharif (repo owner)

Repository: mazeemsharif/Drip-Irrigation-System

📄 License
This project is provided for educational and hackathon demonstration purposes.
