# Urban Smart Drip AI (RoofDrip AI)

Smart rooftop drip irrigation platform for urban farmers and household rooftop growers.

## Features
- 11-tab dashboard: 3D Rooftop, 3D Weather Live, Analytics, Weather & Plan, AI Advisor, IoT Hub, Virtual MQTT, Weather AI, Predictions, Crop Genomics, Setup guide
- Authentication (owner/member/viewer roles)
- Persistent state (`farm_data.json`) + optional Supabase cloud sync
- Modular backend (`backend/`): irrigation engine, AI service, alert service, auth, persistence
- Database schema with 14 tables + Row-Level Security (`db/migrations/001_initial_schema.sql`)
- Full documentation in `Docs/`

## Run Locally
```bash
py -3.12 -m pip install -r requirements.txt
py -3.12 -m streamlit run app.py