# Current Architecture — Rural Smart Drip AI (RoofDrip AI)

## 1. Overview
Single-file Streamlit application (`app.py`) with 11 tabs and sidebar controls. All state is in `st.session_state`. No persistence, no auth, no backend APIs.

## 2. Stack
| Layer | Current |
|---|---|
| Frontend | Streamlit (Python), single file `app.py` |
| UI styling | Inline CSS via `st.markdown`; custom font (Bricolage Grotesque); dark theme |
| Charts / 3D | Plotly (Mesh3d, gauges, line, bar, surface, radar, heatmap) |
| Animated scene | Three.js via `streamlit.components.v1` (embedded HTML/JS) |
| Weather | Open-Meteo forecast API + 4-model ensemble + geocoding |
| AI | Groq Python SDK (`llama-3.3-70b-versatile`) |
| Data | Pandas, NumPy |
| HTTP | `requests` (weather, geocoding, ESP32 polling) |
| IoT | ESP32 HTTP polling (live mode) + virtual MQTT simulator |
| Persistence | **None** — `st.session_state` only |
| Auth | **None** |
| Database | **None** |
| Tests | **None** |
| Deployment | Streamlit Community Cloud (implied) |

## 3. File Structure
- `app.py` — entire application (~900+ lines)
- `requirements.txt` — streamlit, groq, plotly, pandas, numpy, requests
- `README.md` — minimal ("3DWeatherAnimated / ThreeD")

## 4. Navigation
Sidebar:
- Place, lat, lon
- Number of beds (2–8)
- Area per bed (0.5–20 m²)
- Tank size (50–5000 L)
- Drip flow per bed (2–100 L/h)
- Live sensor mode toggle + ESP32 URL
- Crop selector per bed

Main area: 11 tabs
1. 3D Weather Live
2. 3D Rooftop
3. Analytics
4. Weather & Plan
5. AI Advisor
6. IoT Hub
7. Virtual MQTT
8. Weather AI
9. Predictions
10. Crop Genomics
11. Setup guide

## 5. Session-State Data Model
| Key | Shape | Purpose |
|---|---|---|
| `beds` | list of `{moist, valve, litres}` | per-bed state |
| `tank` | float | tank litres remaining |
| `log` | list | (declared, unused in new app) |
| `hist` | DataFrame (48 rows, columns Bed 1..N) | 48h moisture history |
| `iot` | list of `{temp, ec, ph, battery, rssi, flow, seen}` | per-bed sensor readings |
| `mqtt` | `{log: [], sent, dropped}` | virtual broker log |
| `faults` | dict `{bed_index: {fault_name: value}}` | injected faults |
| `chat` | list of `(role, message)` | AI conversation |
| `farm_id`, `loss_pct`, `qos` | scalars | MQTT settings |

## 6. Crops & Irrigation Logic
- `CROPS`: Tomato, Chilli, Spinach, Okra, Brinjal, Cucumber, Mint. Each has `low` (moisture threshold %) and `kc` (crop water factor).
- `plan()`:
  - `need_mm = max(0, ET₀ × kc)`
  - `litres = need_mm × bed_area / 0.9` (90% drip efficiency)
  - Skip if `rain_p ≥ 70 and rain_mm ≥ 3`
  - Irrigate now if `moist < low`
  - Irrigate evening if `moist < low + 10`
  - Else wait
  - `mins = litres / liters_hr × 60`

## 7. Weather
- `get_weather(lat, lon)` — 7-day daily forecast (Open-Meteo), cached 30 min.
- `hourly_ensemble(lat, lon)` — 4 models averaged (best_match, ecmwf_ifs025, gfs_seamless, icon_seamless), 72h, with standard deviation as uncertainty band. Cached 30 min.
- `geocode(query)` — Open-Meteo geocoding, cached 1h.
- Fallback demo weather if offline.

## 8. AI
- `ask_ai(question, context)` — Groq `llama-3.3-70b-versatile`, temperature 0.4, max 700 tokens.
- `context_text()` — live beds, tank, weather forecast, plan table.
- Key resolution: `GROQ_API_KEY` variable → `st.secrets` → env var → error message.

## 9. 3D & Visualization
- `rooftop_3d()` — Plotly Mesh3d cuboids for roof slab, tank + water level, beds, soil, drip lines, plants; labels.
- `gauge()` — Plotly indicator gauges per bed.
- `WEATHER3D_HTML` — embedded Three.js scene: 10 weather modes (clear, rain, storm, hail, wind, heat, frost, fog, flood, cyclone), draggable/zoomable, play forecast, intensity slider, valve water drops.

## 10. IoT & MQTT
- `tick()` — simulates sensor drift and soil drying; if `live` and `device_url`, GETs `{"moisture":[...]}` and updates readings.
- `send_valve(i, on)` — HTTP GET to `{base}/valve?bed=i&on=0/1` in live mode.
- `mqtt_publish(topic, payload, qos, direction)` — virtual broker with loss simulation and QoS 1 retry.
- `cloud_publish()` — publishes telemetry for all online beds to `roofdrip/{farm}/bed{n}/telemetry`.
- `apply_faults()` — offline, lowbat, salt, stuck, leak, clog.
- `alerts()` — computes in-app alerts from current state.

## 11. Predictions & Genomics
- Predictions: drying-rate linear forecast (median of negative diffs), 24h band, 7-day tank budget from ET₀ and rain, FAO-33 yield model using `KY` and `BASE_YIELD` dictionaries.
- Genomics: `MARKERS` (7 gene markers), `ARCH` (4 genotype profiles), `trait_scores()`, `env_stress()`, `ge_risk()`; radar chart; CSV upload for custom genotype.

## 12. Data Flow (Current)
1. Sidebar inputs → `st.session_state` initialization.
2. `tick()` updates moisture, tank, IoT, MQTT, history.
3. `plan()` reads state + weather → recommendation table.
4. Tabs read state and render Plotly / Three.js / dataframes.
5. **No data is written to disk or database.** Refreshing the page resets everything (except cached weather).

## 13. External Services
- Open-Meteo forecast, ensemble, geocoding (free, no key).
- Groq API (requires `GROQ_API_KEY`).
- ESP32 device URL (optional, HTTP).