# User Journeys — Rural Smart Drip AI

## Journey 1 — New Farmer Onboarding
1. User signs up with email/password.
2. Guided setup: create farm (name, location, size).
3. Add plots (name, area, crop, soil type, planting date).
4. Choose mode: Demo (simulated) or Connect sensor.
5. Lands on dashboard with seeded demo readings.
6. Sees first recommendation and water tank level.

## Journey 2 — Daily Irrigation Decision
1. User opens dashboard.
2. Sees moisture per plot, temperature, rain probability, tank level.
3. System shows recommendation per plot: Water now / Light watering / Wait / Skip.
4. User reviews reason (e.g., "Soil 38% below 55% threshold").
5. User accepts → triggers simulated irrigation or opens valve (live mode).
6. System updates tank, moisture, logs irrigation event.

## Journey 3 — Manual Irrigation Logging
1. User waters a plot manually.
2. Opens Irrigation Log → Add event.
3. Enters plot, litres, duration, time, method.
4. System validates and saves.
5. Duplicate submit prevented.
6. Analytics updates.

## Journey 4 — Ask AI Assistant
1. User opens AI Assistant.
2. Asks: "Should I water tomato today?"
3. AI receives live farm context (plots, moisture, weather, tank).
4. AI replies with simple guidance.
5. Conversation saved.

## Journey 5 — Water Usage Review
1. User opens Analytics.
2. Views daily/weekly/monthly water use per plot.
3. Sees estimated savings vs. flood.
4. Downloads CSV report.

## Journey 6 — Alerts Handling
1. System detects device offline / low battery / salty soil / stuck sensor.
2. Alert appears in Alerts list.
3. User acknowledges.
4. Alert history retained.

## Journey 7 — Multi-Farm Management
1. User creates second farm.
2. Switches farm in header.
3. Data isolation verified — only selected farm's data shown.

## Journey 8 — Invite a Member
1. Owner opens Farm Settings → Members.
2. Invites member by email with role.
3. Member accepts invite and sees farm with role permissions.
4. Unauthorized actions blocked server-side.

## Journey 9 — Sensor Connection (future)
1. User opens Sensors → Register device.
2. Enters ESP32 device ID / URL / MQTT topic.
3. Device starts sending readings.
4. Readings stored with source = device.
5. Dashboard reflects live data.

## Journey 10 — Offline / Demo Mode
1. No internet or no sensors.
2. App uses demo weather and simulated readings.
3. Clear "DEMO MODE" label shown.
4. All other features work.