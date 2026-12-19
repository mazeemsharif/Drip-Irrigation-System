# Screen Specifications — Rural Smart Drip AI

## Global Layout
- Top header: app name, farm selector, profile menu, demo-mode badge (if on).
- Left sidebar (desktop): navigation menu + quick farm settings.
- Main content: page title + contextual actions + content.
- Persistent footer note: "All displayed sensor and irrigation data is simulated" when in demo mode.

---

## 1. Login / Sign Up
- Fields: email, password.
- Actions: Sign in, Sign up, Forgot password.
- Validation: inline errors.
- On success: redirect to Onboarding (first time) or Dashboard.

## 2. Onboarding
- Step 1: Farm name, location (lat/lon or search), size.
- Step 2: Add first plot (name, area, crop, soil type, planting date).
- Step 3: Choose mode (Demo / Connect sensor).
- Step 4: Confirmation → Dashboard.

## 3. Dashboard
- Header: farm name + current weather + demo badge.
- Metric row (5 cards): Avg soil moisture, Tank water, Temperature, Water used, Saved vs hose.
- Zone status table: Zone, Crop, Soil %, Temp °C, Suggested action, Guidance.
- Moisture trend chart (last 48h).
- Recommendation panel (per plot: action + reason + litres + run minutes).
- Recent activity list (last 5 irrigation events / alerts).
- Tank warning banner if < 15%.

## 4. Farms
- List of farms (name, location, size, plot count).
- Actions: Create farm, Edit, Delete, Switch.
- Empty state: "No farms yet. Create your first farm."

## 5. Plots / Zones
- Per-plot expander: name, crop, area (m²), soil moisture (%), temperature (°C), enabled toggle, current recommendation.
- Add plot form: name, crop, area, soil type, planting date, method.
- Validation: name required, area 1–500.

## 6. Crops
- Catalog table: Crop, Low %, Ideal %, High %, Kc, Base litres.
- Edit action (owner only).
- Note: thresholds are illustrative and need local validation.

## 7. Sensors
- Device table: Device, Status (online/offline), Soil %, Temp, EC, pH, Battery, Wi-Fi dBm, Valve, Flow.
- Actions: Register device, Edit calibration, Remove.
- Alerts section: list with severity icon + message.
- Charts: EC per bed, battery per bed.

## 8. Recommendations
- Per-plot recommendation card: action, reason, litres, run minutes, rule-engine version.
- Actions: Accept (trigger simulated irrigation), Dismiss.
- History table: timestamp, plot, action, reason, litres.

## 9. Irrigation Log
- Table: time, plot, crop, litres, type (simulated/manual/device), duration, method.
- Add manual event form: plot, litres, duration, time, method.
- CSV export button.
- Reset demo records button (demo mode only).

## 10. Analytics / Reports
- Tabs: Water usage, Savings, Tank budget, Yield outlook.
- Charts: water per plot (bar), daily/weekly/monthly (line), 3D moisture surface, tank remaining (area).
- Download CSV / PDF report.

## 11. AI Assistant
- Chat history (persisted).
- Quick question pills: "Should I water now?", "Why are my leaves yellow?", "How to save water?", "Weekly plan please".
- Input box with send.
- Clear conversation button.
- Fallback message when AI unavailable.
- Disclaimer caption: general guidance only.

## 12. Alerts
- List: severity icon, plot/device, message, timestamp, acknowledge button.
- Filter: unacknowledged / all.
- Empty state: "All devices and beds look healthy."

## 13. Settings
- Profile: name, email, language, units.
- Notifications: email/SMS toggle (future).
- AI: API key status (masked), model selector (future).
- Farm members: list, invite by email, role selector.

## 14. About / Setup Guide
- Problem, solution, current demo limitations.
- Hardware list + ESP32 JSON format.
- Safety warning: do not connect pumps/mains directly to microcontroller.