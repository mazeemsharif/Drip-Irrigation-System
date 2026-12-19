# Backend Modules — Rural Smart Drip AI

## Modules
1. Authentication (Supabase Auth)
2. User profiles (`profiles`)
3. Farms (`farms`)
4. Farm memberships (`farm_members`)
5. Plots & crop cycles (`plots`, `crop_cycles`)
6. Sensors (`sensor_devices`)
7. Sensor readings (`sensor_readings`)
8. Weather observations (`weather_observations`)
9. Irrigation recommendations (`irrigation_recommendations`)
10. Irrigation events (`irrigation_events`)
11. Water analytics (queries on `irrigation_events`)
12. AI assistant (`ai_conversations`, `ai_messages`)
13. Alerts (`alerts`)

## Python Modules Created
- `backend/config.py` — environment settings
- `backend/db.py` — Supabase REST client
- `backend/models.py` — Pydantic validation schemas
- `backend/irrigation_engine.py` — rule engine (`recommend()`)
- `backend/ai_service.py` — Groq AI helper (`ask_ai()`)
- `backend/alert_service.py` — alert builder (`build_alerts()`)
- `backend/tests/test_irrigation_engine.py` — 3 unit tests

## Validation
All inputs validated with Pydantic (`RecommendationRequest`, `IrrigationEventCreate`, `AlertCreate`).

## Security
- Service role key read only from environment (`SUPABASE_SERVICE_ROLE_KEY`).
- Never exposed to frontend.
- RLS enforced in database for user-scoped queries.

## Tests
Run:
```bash
pytest backend/tests/ -v