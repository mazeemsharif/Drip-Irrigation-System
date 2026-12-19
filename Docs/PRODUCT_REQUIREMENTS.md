# Product Requirements — Rural Smart Drip AI

## 1. Product Vision
An intelligent irrigation management platform for small farmers and household growers that turns simple soil, crop, and weather data into clear watering decisions, tracks water use, and provides an AI farming assistant.

## 2. Objectives
- Give farmers simple, actionable irrigation guidance.
- Reduce water waste through drip-irrigation scheduling.
- Track estimated vs. measured water usage.
- Provide an AI assistant grounded in the user's live farm data.
- Be ready to connect to ESP32 / soil sensors in a future release.

## 3. Target Users & Personas
1. **Smallholder Farmer** — 1–2 acres, vegetable beds, low technical literacy, uses a smartphone.
2. **Household Rooftop Grower** — 2–8 rooftop beds, wants to save water and time.
3. **Farm Manager / Agri-extension Worker** — manages multiple farms for others, needs multi-farm and reports.

## 4. Functional Requirements

### 4.1 Authentication
- Email/password sign-up and login.
- Password reset.
- Session persistence.
- Role: owner, member (view/edit), viewer.

### 4.2 Farmer Onboarding
- Guided first-login flow: create farm → add plots → select crops → choose demo mode or connect sensors.

### 4.3 Farm Management
- Create, view, edit, delete farms.
- Farm fields: name, location (lat/lon), size, notes.
- Multi-farm per user; farm switcher in header.

### 4.4 Farm Memberships
- Invite members by email; assign role (owner/member/viewer).
- Permissions enforced server-side.

### 4.5 Plots & Irrigation Zones
- Create/edit/delete plots (zones) per farm.
- Plot fields: name, area (m²), crop, soil type, planting date, irrigation method.
- Enable/disable plot.

### 4.6 Crop Configuration
- Select crop per plot from crop catalog.
- Crop catalog fields: name, moisture low/ideal/high thresholds, Kc factor, base litres.
- Seed catalog with 7 crops: Tomato, Chilli, Spinach, Okra, Brinjal, Cucumber, Mint.

### 4.7 Sensor Management
- Register sensor devices (ESP32) per plot.
- Device fields: id, name, type, status, last-seen.
- Live mode (HTTP/MQTT) or demo mode.
- Sensor calibration settings.

### 4.8 Soil Moisture Monitoring
- Read current and historical moisture per plot.
- Store moisture readings with source (manual / simulated / device), unit (%), observed_at, received_at.

### 4.9 Temperature Monitoring
- Read current and historical temperature per plot.
- Store readings with source and timestamps.

### 4.10 Weather Observations
- Fetch forecast from Open-Meteo (daily + hourly ensemble).
- Store weather observations with source and timestamp.
- Manual rain probability input allowed in demo mode.

### 4.11 Irrigation Recommendations
- Rule engine: moisture thresholds + crop Kc + ET₀ + rain forecast + tank level + plot area.
- Output: action (Water now / Light watering / Wait / Skip / Refill tank), reason text, litres, run minutes.
- Store recommendation with reason and rule-engine version.

### 4.12 Manual Irrigation Logging
- Farmer logs irrigation event: plot, litres, duration, method, time.
- Idempotency: prevent duplicate submits.
- Distinguish estimated vs. measured litres.

### 4.13 Water Usage Analytics
- Daily / weekly / monthly water usage per plot and per farm.
- Estimated savings vs. flood irrigation.
- Tank budget forecast (7-day).

### 4.14 AI Farming Assistant
- Chat grounded in the user's live farm context.
- Persist conversations and messages.
- Safe fallback when AI is unavailable.
- System prompt: simple language, no fake sensor claims, general guidance only.

### 4.15 Alerts & Notifications
- Device offline, low battery, weak signal, salty soil (EC), pH out of range, stuck sensor, sudden moisture drop, clogged emitter, low tank.
- Store alerts with severity, acknowledgment.
- Future: email/SMS/push.

### 4.16 Reports
- Downloadable CSV/PDF reports: water usage, irrigation events, alerts, recommendations, yield outlook.

### 4.17 User Settings
- Profile, language, units, notification preferences, API key management (AI).

## 5. Non-Functional Requirements
- **Security:** server-side authorization; RLS; no privileged keys in frontend.
- **Multi-tenancy:** strict per-farm data isolation.
- **Performance:** dashboard loads < 3s; weather cached 30 min.
- **Reliability:** demo mode works offline (no weather/AI).
- **Accessibility:** WCAG 2.2 AA.
- **Responsive:** desktop, tablet, mobile.
- **Data integrity:** UTC timestamps; validated inputs.
- **Auditability:** audit logs for important actions.

## 6. User Journeys (summary; details in USER_JOURNEYS.md)
1. Sign up → create farm → add plots → select crops → view dashboard.
2. Connect sensors (or stay in demo mode).
3. Receive recommendation → run irrigation → log event → view history.
4. Ask AI assistant about farm-specific questions.
5. Review water usage and alerts.

## 7. Main Navigation Structure
- Dashboard
- Farms
- Plots / Zones
- Crops
- Sensors
- Recommendations
- Irrigation Log
- Analytics / Reports
- AI Assistant
- Alerts
- Settings

## 8. Page-by-Page Feature Specifications
- **Dashboard:** farm overview, moisture summary, temperature summary, rain probability (with source), water usage, irrigation status, zone monitoring, moisture trend chart, recommendation panel, recent activity.
- **Farms:** list, create, edit, delete, switch.
- **Plots:** list per farm, edit area/crop/soil/planting date/method, enable/disable.
- **Crops:** catalog view, edit thresholds/Kc.
- **Sensors:** register device, status, calibration, last-seen.
- **Recommendations:** current recommendation per plot with reason, accept/dismiss.
- **Irrigation Log:** manual add, history, CSV export.
- **Analytics:** charts (daily/weekly/monthly water, savings, tank budget).
- **AI Assistant:** chat, persisted history.
- **Alerts:** list with severity, acknowledge.
- **Settings:** profile, units, notifications.

## 9. User Roles & Permissions
| Action | Owner | Member | Viewer |
|---|---|---|---|
| View farm | ✓ | ✓ | ✓ |
| Edit plots/crops | ✓ | ✓ | ✗ |
| Log irrigation | ✓ | ✓ | ✗ |
| Invite members | ✓ | ✗ | ✗ |
| Delete farm | ✓ | ✗ | ✗ |
| Change settings | ✓ | ✓ | ✗ |

## 10. Error Handling Requirements
- Friendly error messages in UI.
- Offline fallback for weather and AI.
- Validation errors shown inline.
- Server errors logged and shown as generic message.

## 11. Demo Mode Requirements
- Simulated readings clearly labeled.
- Manual moisture/temperature/rain inputs.
- Demo data seeded on first use.
- No real device control.

## 12. Future IoT Integration Requirements
- ESP32 ingestion over MQTT / HTTPS.
- Device authentication.
- Sensor calibration.
- Separation of manual / simulated / device readings.
- Physical valve control only after safety review.

## 13. Acceptance Criteria (summary; details in ACCEPTANCE_CRITERIA.md)
- Every requirement has a testable acceptance criterion.
- MVP scope: auth, farm, plots, crops, demo readings, recommendations, manual irrigation log, water dashboard, AI assistant.