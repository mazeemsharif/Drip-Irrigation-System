# Feature Matrix — Rural Smart Drip AI

Legend:
- ✅ = included in this release
- ⏳ = planned (next release)
- 🔮 = future (IoT-enabled version)

## A. Hackathon MVP (must be done first)
| Feature | Status | Notes |
|---|---|---|
| Authentication (basic) | ✅ | Supabase Auth |
| Farm creation | ✅ | |
| Plot creation | ✅ | |
| Crop settings | ✅ | 7 crops catalog |
| Simulated sensor readings | ✅ | Clearly labeled demo |
| Irrigation recommendation | ✅ | Rule engine |
| Manual irrigation logging | ✅ | With idempotency |
| Water usage dashboard | ✅ | Per plot + farm |
| AI farming helper | ✅ | Groq, live context |
| Demo mode | ✅ | Offline fallback |
| Basic alerts | ✅ | In-app |
| CSV export | ✅ | |

## B. Next Product Release
| Feature | Status | Notes |
|---|---|---|
| Full authentication + roles | ⏳ | Owner/Member/Viewer |
| Multi-farm | ⏳ | Farm switcher |
| Farm memberships | ⏳ | Invites |
| Sensor management UI | ⏳ | Register/edit devices |
| Weather observations storage | ⏳ | With source |
| Alerts persistence + acknowledge | ⏳ | |
| Persistent AI chat history | ⏳ | Conversations + messages |
| Reports (weekly/monthly) | ⏳ | |
| Audit logs | ⏳ | |
| User settings | ⏳ | |
| Design system implementation | ⏳ | |
| WCAG 2.2 accessibility | ⏳ | |
| Responsive mobile layout | ⏳ | |

## C. Future IoT-Enabled Version
| Feature | Status | Notes |
|---|---|---|
| Real ESP32 ingestion (MQTT/HTTPS) | 🔮 | Secure ingestion |
| Device authentication | 🔮 | |
| Sensor calibration UI | 🔮 | |
| Physical valve control | 🔮 | Only after safety review |
| Email/SMS/push notifications | 🔮 | |
| Advanced analytics / yield prediction | 🔮 | |
| Multi-language (Urdu/English) | 🔮 | |
| Offline mobile app | 🔮 | |

## D. Already Implemented in Current Demo (keep and back with DB)
| Feature | Current | Target |
|---|---|---|
| 3D rooftop visualization | ✅ (session) | Persisted |
| 3D animated weather scene | ✅ | Persisted |
| Open-Meteo forecast + ensemble | ✅ | Stored in weather_observations |
| Groq AI assistant | ✅ (session) | Stored in ai_conversations/messages |
| Virtual MQTT simulator | ✅ | Replaced by real broker (future) |
| ESP32 HTTP polling | ✅ (partial) | Full ingestion |
| Predictions (drying, tank, yield) | ✅ | Backed by DB |
| Crop genomics panel | ✅ | Optional / future |
| Alerts (computed) | ✅ | Stored in alerts table |
| Fault injection (demo) | ✅ | Kept as demo tool |