# Technical Debt — Rural Smart Drip AI (RoofDrip AI)

## Severity Legend
- Critical — blocks production; must fix before real users
- High — significant maintainability / correctness risk
- Medium — will slow development or cause bugs
- Low — polish / nice to have

## Debt Items

### Critical
1. **No persistence.** All state in `st.session_state`; refresh = data loss.
2. **No authentication / authorization.** No users, no roles, no access control.
3. **No database.** No schema, no migrations, no relationships, no RLS.
4. **No backend / service layer.** Everything inline in one file.

### High
5. **Single-file monolith (~900+ lines).** UI, business logic, data access, embedded JS all mixed.
6. **No validation.** No Pydantic schemas; inputs accepted as-is.
7. **No tests.** No unit, integration, or backend tests.
8. **No separation of manual / simulated / device readings** in storage.
9. **No irrigation recommendation / event tables.** Reasons and rule-engine version not stored.
10. **No idempotency** for irrigation events; repeated clicks can double-count.

### Medium
11. **Hardcoded crop thresholds and Kc values.** Not configurable per farm.
12. **Hardcoded Groq model name** (`llama-3.3-70b-versatile`).
13. **Magic numbers** in irrigation logic: 0.9 efficiency, rain_p ≥ 70, rain_mm ≥ 3, +10 moisture buffer.
14. **No audit logs.**
15. **No persistent AI conversation history.**
16. **No weather observation storage** (source not recorded per reading).
17. **No alerts storage** (computed on the fly).
18. **Inline CSS and embedded Three.js HTML/JS** inside Python file.
19. **No design system docs, screen specs, component inventory, responsive spec.**
20. **No WCAG 2.2 accessibility audit.**
21. **No responsive layout spec.**
22. **Virtual MQTT is a simulator** — no real broker, no device auth.

### Low
23. **No logging** beyond `st.sidebar.error` on device failure.
24. **No environment variable documentation** beyond `GROQ_API_KEY`.
25. **No CI/CD.**
26. **No deployment configuration docs.**
27. **`README.md` is minimal** ("3DWeatherAnimated / ThreeD").
28. **Unused `st.session_state.log`** declared in old code.

## Recommended Fix Order
1. Database schema + migrations + RLS (Phase 3).
2. Authentication + user profiles + farm memberships (Phase 5).
3. Backend modules + service/repository layers + validation + tests (Phase 4).
4. Persist all existing features (beds, tank, irrigation events, recommendations, alerts, readings, weather, chat, audit logs).
5. Real IoT ingestion (MQTT broker, device auth).
6. Design system + accessibility + responsive docs.
7. CI/CD + deployment docs + logging.