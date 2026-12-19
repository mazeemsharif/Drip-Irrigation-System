# Acceptance Criteria — Rural Smart Drip AI

Format: **Given / When / Then**

## Authentication
- Given a new user, when they sign up with valid email/password, then an account is created and they are logged in.
- Given an existing user, when they enter wrong credentials, then an error is shown and no session is created.
- Given a logged-in user, when they log out, then the session is cleared.

## Farm Management
- Given a logged-in user, when they create a farm with name/location/size, then the farm appears in their farm list.
- Given a user with two farms, when they switch farms, then only the selected farm's plots are shown.
- Given a user without permission, when they attempt to access another user's farm by ID, then access is denied (RLS).

## Plots & Crops
- Given a farm, when a plot is created with name/area/crop, then it appears in the plot list.
- Given a plot, when crop is changed, then irrigation thresholds update to the new crop's values.
- Given a plot, when area is changed, then recommended litres scale accordingly.

## Sensor Management
- Given a plot, when a device is registered, then it appears with status and last-seen.
- Given a device offline > 1 hour, when dashboard loads, then an offline alert is shown.

## Soil Moisture & Temperature
- Given a plot, when a moisture reading is stored, then it includes unit (%), source (manual/simulated/device), observed_at, received_at.
- Given a plot, when temperature is stored, then it includes unit (°C), source, timestamps.

## Weather Observations
- Given a farm location, when weather is fetched, then forecast and ensemble are stored with source = open-meteo and timestamp.
- Given no internet, when weather is fetched, then demo fallback is used and labeled "demo".

## Irrigation Recommendations
- Given moisture below crop low threshold and rain probability < 70%, when recommendation is generated, then action = "Water now" with reason text and litres.
- Given rain probability ≥ 70% and rain ≥ 3 mm, then action = "Skip" with reason "Rain expected today".
- Given tank ≤ 0, then action = "Refill tank".
- Given a recommendation is stored, then it includes reason and rule-engine version.

## Manual Irrigation Logging
- Given a plot, when user logs irrigation with litres/duration/time, then event is saved and water usage updates.
- Given a duplicate submit within 1 minute for the same plot, then the second submit is rejected.

## Water Usage Analytics
- Given irrigation events, when user opens analytics, then daily/weekly/monthly totals per plot and farm are shown.
- Given water usage, when user downloads CSV, then file contains all events with timestamps and units.

## AI Farming Assistant
- Given a user question, when AI is available, then response uses live farm context and is saved to ai_conversations/ai_messages.
- Given AI is unavailable, then a safe fallback message is shown and saved.
- Given the AI response, then it must not claim simulated readings are real.

## Alerts
- Given low battery, salty soil, pH out of range, stuck sensor, sudden drop, clogged emitter, or low tank, when detected, then an alert is created with severity.
- Given an alert, when user acknowledges it, then it is marked acknowledged and retained in history.

## Reports
- Given a date range, when user generates a report, then a downloadable file is produced with water usage, events, and alerts.

## Settings
- Given a user, when they update units or notification preference, then the change persists.

## Demo Mode
- Given demo mode is on, then all readings are labeled simulated and no device control is attempted.

## Multi-tenancy & Security
- Given user A and user B, when A requests B's farm/plot data, then access is denied.
- Given a privileged DB key, then it is never exposed to the frontend or public env vars.

## Non-Functional
- Given a dashboard load, then it completes in < 3 seconds on normal connection.
- Given weather API is cached, then repeated loads within 30 minutes do not re-fetch.
- Given WCAG 2.2 AA targets, then color contrast, labels, and keyboard navigation pass audit.