"""
RoofDrip AI - Smart rooftop drip irrigation app (3D look, analytics, free Groq AI)
Run:  streamlit run app.py
Integrated with Phase 4-6 backend (auth, persistence, irrigation engine).
"""
import os, sys, time, random, json
import numpy as np
import pandas as pd
import requests
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------------ BACKEND IMPORTS
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.persistence import load_local, save_state, append_irrigation_event
from backend.auth_service import sign_in, sign_up, can_edit, can_view, can_manage_members
from backend.irrigation_engine import recommend as backend_recommend
from backend.models import RecommendationRequest

st.set_page_config(page_title="RoofDrip AI", page_icon="💧", layout="wide")

# ------------------------------------------------------------------ GROQ FREE API KEY (private, not shown on the web page)
GROQ_API_KEY = ""
if not GROQ_API_KEY:
    for _name in ("GROQ_API_KEY", "groq_api_key", "GROQ_KEY"):
        try:
            GROQ_API_KEY = st.secrets[_name]
            break
        except Exception:
            continue
api_key = str(GROQ_API_KEY or os.getenv("GROQ_API_KEY", "")).strip().strip('"').strip("'")
model = "llama-3.3-70b-versatile"

# ------------------------------------------------------------------ 3D LOOK (CSS)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;600;800&display=swap');
html, body, [class*="css"] {font-family:'Bricolage Grotesque',sans-serif;}
.stApp {background: radial-gradient(1200px 600px at 20% -10%, #17414a 0%, #08161a 55%, #050d10 100%); color:#e8f4f2;}
header[data-testid="stHeader"] {background:transparent;}
section[data-testid="stSidebar"] {background:#0b1f24; border-right:1px solid #1d4650;}
.scene {perspective:900px;}
.card {background:linear-gradient(145deg,rgba(63,208,224,.16),rgba(18,50,58,.55));
  border:1px solid rgba(63,208,224,.35); border-radius:18px; padding:16px 18px;
  transform:rotateX(6deg) rotateY(-6deg); transform-style:preserve-3d;
  box-shadow:14px 18px 30px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.18);
  transition:transform .35s ease, box-shadow .35s ease;}
.card:hover {transform:rotateX(0) rotateY(0) translateZ(14px) scale(1.03);
  box-shadow:0 26px 40px rgba(63,208,224,.25);}
.card .v {font-size:2.1rem; font-weight:800; transform:translateZ(30px); line-height:1.1;}
.card .l {font-size:.9rem; opacity:.8; transform:translateZ(14px);}
.hero {font-size:2.6rem; font-weight:800; letter-spacing:-1px;
  text-shadow:1px 1px 0 #1d4650,2px 2px 0 #1a3f48,3px 3px 0 #163740,4px 4px 12px rgba(0,0,0,.6);}
.sub {opacity:.75; margin-bottom:10px;}
.stTabs [data-baseweb="tab"] {font-weight:600;}
@media (prefers-reduced-motion: reduce){.card,.card:hover{transition:none;transform:none;}}
</style>
""", unsafe_allow_html=True)

def card(label, value, color="#e8f4f2"):
    return (f'<div class="scene"><div class="card"><div class="l">{label}</div>'
            f'<div class="v" style="color:{color}">{value}</div></div></div>')

# ------------------------------------------------------------------ CROP DATABASE
CROPS = {
    "Tomato":   {"low": 55, "kc": 1.05},
    "Chilli":   {"low": 50, "kc": 0.90},
    "Spinach":  {"low": 60, "kc": 0.95},
    "Okra":     {"low": 45, "kc": 1.00},
    "Brinjal":  {"low": 55, "kc": 1.00},
    "Cucumber": {"low": 60, "kc": 1.00},
    "Mint":     {"low": 65, "kc": 1.00},
}

# ------------------------------------------------------------------ SIDEBAR + AUTH
with st.sidebar:
    st.markdown("## 💧 RoofDrip AI")
    st.caption("Smart rooftop drip irrigation")
    st.divider()

    if "user" not in st.session_state:
        st.session_state.user = None

    if st.session_state.user is None:
        auth_tab1, auth_tab2 = st.tabs(["Sign In", "Sign Up"])
        with auth_tab1:
            email = st.text_input("Email", key="login_email")
            pw = st.text_input("Password", type="password", key="login_pw")
            if st.button("Sign In", key="btn_signin"):
                ok, res = sign_in(email, pw)
                if ok:
                    st.session_state.user = res
                    st.rerun()
                else:
                    st.error(res)
        with auth_tab2:
            n_email = st.text_input("Email", key="signup_email")
            n_pw = st.text_input("Password", type="password", key="signup_pw")
            n_name = st.text_input("Full Name", key="signup_name")
            if st.button("Create Account", key="btn_signup"):
                ok, msg = sign_up(n_email, n_pw, n_name)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
        st.stop()

    st.success(f"👤 {st.session_state.user.get('full_name') or st.session_state.user['email']} ({st.session_state.user.get('role','owner')})")
    if st.button("Sign Out", key="btn_signout"):
        st.session_state.user = None
        st.rerun()

    st.divider()
    place = st.text_input("Village / city", "Rawalpindi")
    lat = st.number_input("Latitude", value=33.60, format="%.4f")
    lon = st.number_input("Longitude", value=73.05, format="%.4f")
    n_beds = st.slider("Number of beds", 2, 8, 4)
    bed_area = st.number_input("Area per bed (m²)", 0.5, 20.0, 2.0, 0.5)
    tank_l = st.number_input("Water tank size (litres)", 50, 5000, 500, 50)
    liters_hr = st.number_input("Drip flow per bed (L/hour)", 2.0, 100.0, 12.0, 1.0)
    st.divider()
    live = st.toggle("Live sensor mode (ESP32)", False,
                     help="Off = built-in demo sensors. On = read your device URL.")
    device_url = st.text_input("ESP32 URL", "http://192.168.1.50/data") if live else ""

crop_names = []
with st.sidebar:
    st.markdown("**Crop in each bed**")
    for i in range(n_beds):
        crop_names.append(st.selectbox(f"Bed {i+1}", list(CROPS), index=i % len(CROPS), key=f"crop{i}"))

# ------------------------------------------------------------------ STATE + PERSISTENCE
if "persisted_loaded" not in st.session_state:
    _saved = load_local()
    if _saved.get("beds"):
        st.session_state.beds = _saved["beds"]
        st.session_state.tank = _saved.get("tank", float(tank_l))
        st.session_state.log = _saved.get("history", [])
    st.session_state.persisted_loaded = True

if "beds" not in st.session_state or len(st.session_state.beds) != n_beds:
    rng = random.Random(7)
    st.session_state.beds = [{"moist": rng.uniform(35, 75), "valve": False, "litres": 0.0} for _ in range(n_beds)]
    st.session_state.tank = float(tank_l)
    st.session_state.log = []
    t = pd.date_range(end=pd.Timestamp.now().floor("h"), periods=48, freq="h")
    base = np.array([b["moist"] for b in st.session_state.beds])
    hist = {}
    for i in range(n_beds):
        wave = base[i] + 12 * np.sin(np.linspace(0, 6, 48) + i) - np.linspace(0, 8, 48)
        hist[f"Bed {i+1}"] = np.clip(wave + np.random.normal(0, 1.5, 48), 15, 95)
    st.session_state.hist = pd.DataFrame(hist, index=t)
    st.session_state.iot = [{"temp": 30 + random.uniform(-2, 2), "ec": random.uniform(.8, 1.8),
                             "ph": random.uniform(6.0, 7.2), "battery": random.uniform(60, 100),
                             "rssi": random.randint(-80, -50), "flow": 0.0, "seen": time.time()}
                            for _ in range(n_beds)]

if "hist" not in st.session_state:
    t = pd.date_range(end=pd.Timestamp.now().floor("h"), periods=48, freq="h")
    base = np.array([b["moist"] for b in st.session_state.beds])
    hist = {}
    for i in range(n_beds):
        wave = base[i] + 12 * np.sin(np.linspace(0, 6, 48) + i) - np.linspace(0, 8, 48)
        hist[f"Bed {i+1}"] = np.clip(wave + np.random.normal(0, 1.5, 48), 15, 95)
    st.session_state.hist = pd.DataFrame(hist, index=t)

if "iot" not in st.session_state or len(st.session_state.iot) != n_beds:
    st.session_state.iot = [{"temp": 30 + random.uniform(-2, 2), "ec": random.uniform(.8, 1.8),
                             "ph": random.uniform(6.0, 7.2), "battery": random.uniform(60, 100),
                             "rssi": random.randint(-80, -50), "flow": 0.0, "seen": time.time()}
                            for _ in range(n_beds)]

S = st.session_state
S.setdefault("mqtt", {"log": [], "sent": 0, "dropped": 0})
S.setdefault("faults", {})

# ---- Virtual MQTT cloud
def mqtt_publish(topic, payload, qos=0, direction="device → cloud"):
    m, loss = S.mqtt, st.session_state.get("loss_pct", 5) / 100
    m["sent"] += 1
    lost = random.random() < loss
    if lost and qos >= 1:
        lost = random.random() < loss
    if lost: m["dropped"] += 1
    m["log"].insert(0, {"time": time.strftime("%H:%M:%S"), "dir": direction, "topic": topic, "QoS": qos,
                        "status": "dropped" if lost else "delivered", "ms": random.randint(40, 350),
                        "payload": json.dumps(payload)})
    del m["log"][150:]
    return not lost

def cloud_publish():
    farm, qos = st.session_state.get("farm_id", "farm1"), st.session_state.get("qos", 0)
    for i, b in enumerate(S.beds):
        if S.faults.get(i, {}).get("offline"): continue
        v = S.iot[i]
        ok = mqtt_publish(f"roofdrip/{farm}/bed{i+1}/telemetry",
                          {"moisture": round(b["moist"], 1), "temp": round(v["temp"], 1), "ec": round(v["ec"], 2),
                           "ph": round(v["ph"], 1), "battery": round(v["battery"]), "rssi": v["rssi"],
                           "valve": int(b["valve"])}, qos)
        if ok: v["seen"] = time.time()

def apply_faults():
    for i, f in list(S.faults.items()):
        if i >= n_beds: continue
        b, v = S.beds[i], S.iot[i]
        if f.get("offline"): v["seen"] = time.time() - 7200
        if f.get("lowbat"): v["battery"] = 12.0
        if f.get("salt"): v["ec"] = max(v["ec"], 3.1)
        if "stuck" in f: b["moist"] = f["stuck"]
        if f.pop("leak", False): b["moist"] = max(10, b["moist"] - 20)
        if f.get("clog") and b["valve"]: b["moist"] = max(10, b["moist"] - 4.0)

def tick():
    """Simulate (or read) one time step of sensors."""
    if live and device_url:
        try:
            data = requests.get(device_url, timeout=4).json()
            for i, m in enumerate(data["moisture"][:n_beds]):
                S.beds[i]["moist"] = float(m)
                for key in ("temp", "ec", "ph", "battery", "rssi", "flow"):
                    if key in data and i < len(data[key]):
                        S.iot[i][key] = float(data[key][i])
                S.iot[i]["seen"] = time.time()
            S.hist.loc[S.hist.index[-1] + pd.Timedelta(hours=1)] = {f"Bed {i+1}": b["moist"] for i, b in enumerate(S.beds)}
            return
        except Exception as e:
            st.sidebar.error(f"Device not reachable: {e}")
    for i, b in enumerate(S.beds):
        if b["valve"] and S.tank > 0:
            used = liters_hr / 6
            b["moist"] = min(95, b["moist"] + 4.0)
            b["litres"] += used
            S.tank -= used
        else:
            b["moist"] = max(10, b["moist"] - random.uniform(0.4, 1.6))
    for i, b in enumerate(S.beds):
        v = S.iot[i]
        v["temp"] = float(np.clip(v["temp"] + random.uniform(-.6, .6), 20, 45))
        v["ec"] = float(np.clip(v["ec"] + random.uniform(-.03, .08) * (0.5 if b["valve"] else 1), .3, 4))
        v["ph"] = float(np.clip(v["ph"] + random.uniform(-.05, .05), 4.5, 8.5))
        v["battery"] = max(0, v["battery"] - .05)
        v["rssi"] = int(np.clip(v["rssi"] + random.randint(-2, 2), -95, -40))
        v["flow"] = liters_hr if b["valve"] and S.tank > 0 else 0.0
    apply_faults()
    cloud_publish()
    row = {f"Bed {i+1}": b["moist"] for i, b in enumerate(S.beds)}
    S.hist.loc[S.hist.index[-1] + pd.Timedelta(hours=1)] = row
    save_state({
        "farm_id": st.session_state.get("farm_id", "farm1"),
        "beds": st.session_state.beds,
        "tank": st.session_state.tank,
        "history": st.session_state.get("log", []),
    })

def send_valve(i, on):
    try:
        base = device_url.rsplit("/", 1)[0]
        requests.get(f"{base}/valve", params={"bed": i, "on": int(on)}, timeout=4)
    except Exception as e:
        st.sidebar.error(f"Valve command failed: {e}")

@st.cache_data(ttl=1800, show_spinner=False)
def get_weather(lat, lon):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
           "&current=temperature_2m,relative_humidity_2m"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
           "precipitation_probability_max,et0_fao_evapotranspiration"
           "&timezone=auto&forecast_days=7" % (lat, lon))
    try:
        return requests.get(url, timeout=8).json()
    except Exception:
        return None

w = get_weather(lat, lon)
if w and "daily" in w:
    d = pd.DataFrame(w["daily"]).rename(columns={"time": "Date"})
    temp_now = w["current"]["temperature_2m"]; hum_now = w["current"]["relative_humidity_2m"]
else:
    d = pd.DataFrame({"Date": pd.date_range(pd.Timestamp.today(), periods=7).strftime("%Y-%m-%d"),
                      "temperature_2m_max": [34] * 7, "temperature_2m_min": [24] * 7,
                      "precipitation_sum": [0] * 7, "precipitation_probability_max": [10] * 7,
                      "et0_fao_evapotranspiration": [5.5] * 7})
    temp_now, hum_now = 32, 45

# ------------------------------------------------------------------ AI LOGIC
def plan():
    rain_p = d["precipitation_probability_max"].iloc[0]
    rain_mm = d["precipitation_sum"].iloc[0]
    et0 = d["et0_fao_evapotranspiration"].iloc[0]
    rows = []
    for i, b in enumerate(S.beds):
        c = CROPS[crop_names[i]]
        need_mm = max(0.0, et0 * c["kc"])
        litres = need_mm * bed_area / 0.9
        if rain_p >= 70 and rain_mm >= 3:
            act, why = "Skip", "Rain expected today"
        elif b["moist"] < c["low"]:
            act, why = "Irrigate now", f"Soil {b['moist']:.0f}% is below {c['low']}%"
        elif b["moist"] < c["low"] + 10:
            act, why = "Irrigate evening", "Getting close to dry"
        else:
            act, why = "Wait", "Soil moisture is fine"
        mins = litres / liters_hr * 60 if act.startswith("Irrigate") else 0
        rows.append({"Bed": f"Bed {i+1}", "Crop": crop_names[i], "Soil %": round(b["moist"]),
                     "Action": act, "Why": why, "Water (L)": round(litres if mins else 0, 1),
                     "Run (min)": round(mins)})
    return pd.DataFrame(rows)

def ask_ai(question, context):
    if not api_key:
        return "AI key not found. App owner: open Manage app → Settings → Secrets, add GROQ_API_KEY = \"gsk_...\" , Save, then Reboot app."
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        r = client.chat.completions.create(
            model=model, temperature=0.4, max_tokens=700,
            messages=[
                {"role": "system", "content":
                 "You are an expert in smart farming and drip irrigation for rooftop vegetable gardens "
                 "in rural areas. Give short, practical, simple advice a non-technical farmer understands. "
                 "Use litres, minutes and local low-cost tips. Use the live data given."},
                {"role": "user", "content": f"LIVE DATA:\n{context}\n\nQUESTION: {question}"}])
        return r.choices[0].message.content
    except Exception as e:
        return f"AI error: {e}"

def context_text():
    p = plan()
    return (f"Place: {place}. Now: {temp_now}°C, humidity {hum_now}%. Tank: {S.tank:.0f}/{tank_l} L.\n"
            f"Forecast today: rain chance {d['precipitation_probability_max'].iloc[0]}%, "
            f"ET0 {d['et0_fao_evapotranspiration'].iloc[0]} mm.\nBeds:\n" + p.to_string(index=False))

# ------------------------------------------------------------------ 3D ROOFTOP
def cuboid(x, y, z, dx, dy, dz, color, name, op=1.0):
    X = [x, x+dx, x+dx, x, x, x+dx, x+dx, x]
    Y = [y, y, y+dy, y+dy, y, y, y+dy, y+dy]
    Z = [z, z, z, z, z+dz, z+dz, z+dz, z+dz]
    I = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
    J = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3]
    K = [0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6]
    return go.Mesh3d(x=X, y=Y, z=Z, i=I, j=J, k=K, color=color, opacity=op, name=name,
                     flatshading=True, hovertemplate=name + "<extra></extra>",
                     lighting=dict(ambient=.55, diffuse=.9, specular=.4, roughness=.5))

def moisture_color(m):
    return "#ff6b6b" if m < 35 else "#ffc857" if m < 50 else "#9be564" if m < 75 else "#3fd0e0"

def rooftop_3d():
    fig = go.Figure()
    cols = 2 if n_beds <= 4 else 4
    rows = int(np.ceil(n_beds / cols))
    W = cols * 3.2 + 1; H = rows * 3.2 + 1
    fig.add_trace(cuboid(0, 0, -0.4, W, H, 0.4, "#2b3b40", "Roof slab"))
    fig.add_trace(cuboid(W + 0.3, 0.3, -0.4, 1.0, 1.0, 2.2, "#3a7bd5", f"Tank {S.tank:.0f} L", .55))
    lvl = max(0.05, 2.0 * S.tank / tank_l)
    fig.add_trace(cuboid(W + 0.35, 0.35, -0.35, .9, .9, lvl, "#3fd0e0", "Water level", .9))
    for i, b in enumerate(S.beds):
        r, c = divmod(i, cols)
        x, y = 0.5 + c * 3.2, 0.5 + r * 3.2
        fig.add_trace(cuboid(x, y, 0, 2.7, 2.7, .45, "#6b4a2f", f"Bed {i+1} soil"))
        fig.add_trace(cuboid(x + .1, y + .1, .45, 2.5, 2.5, .05 + b["moist"] / 100 * .5,
                             moisture_color(b["moist"]), f"Bed {i+1}: {crop_names[i]} {b['moist']:.0f}%", .85))
        for k in range(3):
            yy = y + .5 + k * .85
            fig.add_trace(go.Scatter3d(x=[x + .1, x + 2.6], y=[yy, yy], z=[.55, .55], mode="lines",
                          line=dict(color="#3fd0e0" if b["valve"] else "#5b7077", width=6), showlegend=False,
                          hoverinfo="skip"))
            px = np.linspace(x + .5, x + 2.2, 4)
            fig.add_trace(go.Scatter3d(x=px, y=[yy] * 4, z=[.9] * 4, mode="markers",
                          marker=dict(size=9, color="#4caf50", symbol="diamond"), showlegend=False,
                          hoverinfo="skip"))
        fig.add_trace(go.Scatter3d(x=[x + 1.35], y=[y + 1.35], z=[1.7], mode="text",
                      text=[f"Bed {i+1} · {b['moist']:.0f}%"], textfont=dict(color="white", size=13),
                      showlegend=False, hoverinfo="skip"))
    ax = dict(visible=False)
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                      scene=dict(xaxis=ax, yaxis=ax, zaxis=ax, aspectmode="data",
                                 camera=dict(eye=dict(x=1.5, y=-1.7, z=1.2))), showlegend=False)
    return fig

def gauge(val, title, color):
    f = go.Figure(go.Indicator(mode="gauge+number", value=val, title={"text": title},
        gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=color), bgcolor="#12323a",
                   borderwidth=0)))
    f.update_layout(height=190, margin=dict(l=20, r=20, t=40, b=0), paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#e8f4f2"))
    return f

# ------------------------------------------------------------------ HEADER
st.markdown('<div class="hero">RoofDrip AI</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sub">Smart rooftop drip irrigation for {place}</div>', unsafe_allow_html=True)

c1, c2 = st.columns([1, 5])
if c1.button("⏱ Next 10 min"):
    tick()
auto = c2.toggle("Auto-irrigate (AI opens valves when soil is dry)", False)
if auto:
    p = plan()
    for i, row in p.iterrows():
        S.beds[i]["valve"] = row["Action"] == "Irrigate now"
    tick()

avg = np.mean([b["moist"] for b in S.beds])
used = sum(b["litres"] for b in S.beds)
saved = used * 0.45 / 0.55 if used else 0
k = st.columns(5)
k[0].markdown(card("Avg soil moisture", f"{avg:.0f}%", moisture_color(avg)), unsafe_allow_html=True)
k[1].markdown(card("Tank water", f"{S.tank:.0f} L", "#3fd0e0"), unsafe_allow_html=True)
k[2].markdown(card("Temperature", f"{temp_now}°C", "#ffc857"), unsafe_allow_html=True)
k[3].markdown(card("Water used", f"{used:.1f} L"), unsafe_allow_html=True)
k[4].markdown(card("Saved vs hose", f"{saved:.1f} L", "#9be564"), unsafe_allow_html=True)
if S.tank < tank_l * 0.15:
    st.warning("Tank is almost empty. Please refill it.")

t11, t1, t2, t3, t4, t6, t9, t10, t7, t8, t5 = st.tabs(["🌪 3D Weather Live", "🏠 3D Rooftop", "📊 Analytics", "🌦 Weather & Plan", "🤖 AI Advisor",
    "📡 IoT Hub", "☁ Virtual MQTT", "⛈ Weather AI", "🔮 Predictions", "🧬 Crop Genomics", "🔧 Setup guide"])

with t1:
    left, right = st.columns([3, 1.2])
    left.plotly_chart(rooftop_3d(), width="stretch")
    with right:
        st.markdown("**Valves** (tap to water)")
        for i, b in enumerate(S.beds):
            new = st.toggle(f"Bed {i+1} · {crop_names[i]}", b["valve"], key=f"v{i}")
            if new != b["valve"] and live and device_url:
                send_valve(i, new)
            elif new != b["valve"]:
                tp = f"roofdrip/{st.session_state.get('farm_id', 'farm1')}/bed{i+1}"
                mqtt_publish(tp + "/cmd", {"valve": int(new)}, 1, "cloud → device")
                mqtt_publish(tp + "/ack", {"valve": int(new), "ok": True}, 1)
            b["valve"] = new
        st.caption("Colour: red dry · yellow low · green good · blue wet")
    gcols = st.columns(min(n_beds, 4))
    for i, b in enumerate(S.beds):
        gcols[i % len(gcols)].plotly_chart(gauge(b["moist"], f"Bed {i+1}", moisture_color(b["moist"])),
                                           width="stretch", key=f"g{i}")

with t2:
    h = S.hist
    fig = go.Figure()
    for col in h.columns:
        fig.add_trace(go.Scatter(x=h.index, y=h[col], mode="lines", name=col, line=dict(width=3)))
    fig.add_hline(y=50, line_dash="dot", line_color="#ffc857", annotation_text="Dry line")
    fig.update_layout(title="Soil moisture – last 48 hours", height=360, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    st.plotly_chart(fig, width="stretch")
    a, b_ = st.columns(2)
    wb = pd.DataFrame({"Bed": [f"Bed {i+1}" for i in range(n_beds)], "Litres": [x["litres"] for x in S.beds]})
    f2 = go.Figure(go.Bar(x=wb["Bed"], y=wb["Litres"], marker_color="#3fd0e0"))
    f2.update_layout(title="Water used per bed", height=300, paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    a.plotly_chart(f2, width="stretch")
    z = h.tail(24).T.values
    f3 = go.Figure(go.Surface(z=z, colorscale="Tealgrn"))
    f3.update_layout(title="3D moisture surface (beds × hours)", height=300, margin=dict(l=0, r=0, t=40, b=0),
                     paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#e8f4f2"))
    b_.plotly_chart(f3, width="stretch")
    st.download_button("⬇ Download data (CSV)", h.to_csv().encode(), "roofdrip_data.csv")

with t3:
    st.subheader("7-day forecast")
    f4 = go.Figure()
    f4.add_trace(go.Bar(x=d["Date"], y=d["precipitation_sum"], name="Rain (mm)", marker_color="#3a7bd5"))
    f4.add_trace(go.Scatter(x=d["Date"], y=d["et0_fao_evapotranspiration"], name="Plant thirst ET₀ (mm)",
                            line=dict(color="#ffc857", width=4)))
    f4.add_trace(go.Scatter(x=d["Date"], y=d["temperature_2m_max"], name="Max °C",
                            line=dict(color="#ff6b6b", dash="dot")))
    f4.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(18,50,58,.5)",
                     font=dict(color="#e8f4f2"))
    st.plotly_chart(f4, width="stretch")
    st.subheader("Today's irrigation plan")
    st.dataframe(plan(), width="stretch", hide_index=True)

with t4:
    st.caption("Ask anything. The AI sees your live beds, tank and weather.")
    quick = st.pills("Quick questions", ["Should I water now?", "Why are my leaves yellow?",
                     "How to save water?", "Weekly plan please"])
    q = st.chat_input("Type your question (English or Urdu)…") or quick
    if "chat" not in S: S.chat = []
    if q:
        with st.spinner("AI is thinking…"):
            S.chat.append(("user", q)); S.chat.append(("assistant", ask_ai(q, context_text())))
    for role, msg in S.chat:
        st.chat_message(role).write(msg)

with t5:
    st.markdown("""
**Hardware (low cost, ~PKR 6,000–10,000 per 4 beds)**
- ESP32 board, capacitive soil-moisture sensor per bed, relay module + 12 V solenoid valve per bed
- 12 V power (solar panel + battery works), drip tape, tank with filter, tank float sensor

**ESP32 must answer at your URL with JSON like:** `{"moisture":[48,62,55,40]}`
Turn on *Live sensor mode* in the sidebar and paste its address. Without hardware the app runs in demo mode.
""")

# ================================================================== IoT HUB
KY = {"Tomato": 1.05, "Chilli": 1.1, "Spinach": 1.0, "Okra": 1.15, "Brinjal": 1.05, "Cucumber": 1.1, "Mint": .9}
BASE_YIELD = {"Tomato": 8, "Chilli": 2.5, "Spinach": 3, "Okra": 2, "Brinjal": 6, "Cucumber": 6, "Mint": 3}

def alerts():
    out = []
    for i, b in enumerate(S.beds):
        n, v = f"Bed {i+1}", S.iot[i]
        col = S.hist[n].tail(6).values
        if time.time() - v["seen"] > 3600: out.append(("🔴", n, "Device offline for over 1 hour"))
        if v["battery"] < 20: out.append(("🟠", n, f"Battery low ({v['battery']:.0f}%)"))
        if v["rssi"] < -85: out.append(("🟠", n, f"Weak Wi-Fi signal ({v['rssi']:.0f} dBm)"))
        if v["ec"] > 2.5: out.append(("🟠", n, f"Salty soil, EC {v['ec']:.1f} mS/cm. Flush with fresh water"))
        if not 5.5 <= v["ph"] <= 7.5: out.append(("🟡", n, f"Soil pH {v['ph']:.1f} is outside 5.5 to 7.5"))
        if len(col) >= 6 and np.ptp(col) < 0.05: out.append(("🔴", n, "Sensor reading is stuck. Check the probe"))
        if len(col) >= 2 and col[-2] - col[-1] > 15: out.append(("🔴", n, "Sudden moisture drop. Possible leak or sensor fault"))
        if b["valve"] and v["flow"] > 0 and len(col) >= 2 and col[-1] - col[-2] < 0.5:
            out.append(("🟠", n, "Valve open but moisture not rising. Possible clogged emitter"))
    if S.tank < tank_l * .15: out.append(("🔴", "Tank", "Water below 15%. Refill soon"))
    return out

with t6:
    st.subheader("Connected devices")
    rows = []
    for i, b in enumerate(S.beds):
        v = S.iot[i]
        rows.append({"Device": f"ESP32-BED{i+1}", "Status": "🟢 online" if time.time() - v["seen"] < 3600 else "🔴 offline",
                     "Soil %": round(b["moist"]), "Temp °C": round(v["temp"], 1), "EC mS/cm": round(v["ec"], 2),
                     "pH": round(v["ph"], 1), "Battery %": round(v["battery"]), "Wi-Fi dBm": int(v["rssi"]),
                     "Valve": "OPEN" if b["valve"] else "closed", "Flow L/h": round(v["flow"], 1)})
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    al = alerts()
    st.subheader(f"Smart alerts ({len(al)})")
    if al:
        for ic, n, msg in al: st.write(f"{ic} **{n}**: {msg}")
    else:
        st.success("All devices and beds look healthy.")
    cA, cB = st.columns(2)
    names = [f"Bed {i+1}" for i in range(n_beds)]
    fe = go.Figure(go.Bar(x=names, y=[v["ec"] for v in S.iot], marker_color="#ffc857"))
    fe.add_hline(y=2.5, line_dash="dot", line_color="#ff6b6b", annotation_text="Salt danger")
    fe.update_layout(title="Soil salinity (EC)", height=280, paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    cA.plotly_chart(fe, width="stretch")
    fb = go.Figure(go.Bar(x=names, y=[v["battery"] for v in S.iot], marker_color="#9be564"))
    fb.update_layout(title="Sensor battery %", height=280, paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    cB.plotly_chart(fb, width="stretch")
    with st.expander("ESP32 starter code (reads soil sensors, opens valves)"):
        st.code('''#include <WiFi.h>
#include <WebServer.h>
const char* ssid = "YOUR_WIFI"; const char* pass = "YOUR_PASSWORD";
int soilPins[4] = {34, 35, 32, 33}, relayPins[4] = {26, 27, 14, 12};
WebServer server(80);
void sendData() {
  String j = "{\\"moisture\\":[";
  for (int i = 0; i < 4; i++) {
    int pct = constrain(map(analogRead(soilPins[i]), 3200, 1300, 0, 100), 0, 100);
    j += String(pct) + (i < 3 ? "," : "");
  }
  server.send(200, "application/json", j + "]}");
}
void valve() {
  int b = server.arg("bed").toInt();
  digitalWrite(relayPins[b], server.arg("on") == "1" ? LOW : HIGH);
  server.send(200, "text/plain", "ok");
}
void setup() {
  for (int i = 0; i < 4; i++) { pinMode(relayPins[i], OUTPUT); digitalWrite(relayPins[i], HIGH); }
  WiFi.begin(ssid, pass); while (WiFi.status() != WL_CONNECTED) delay(300);
  server.on("/data", sendData); server.on("/valve", valve); server.begin();
}
void loop() { server.handleClient(); }''', language="cpp")
        st.caption("Optional extra fields in the JSON: temp, ec, ph, battery, rssi, flow (one number per bed).")

# ================================================================== PREDICTIVE ANALYTICS
with t7:
    st.subheader("When will each bed need water?")
    fc, rows = {}, []
    for i in range(n_beds):
        n = f"Bed {i+1}"; cur = S.beds[i]["moist"]; low = CROPS[crop_names[i]]["low"]
        diffs = np.diff(S.hist[n].tail(24).values); neg = diffs[diffs < 0]
        slope = float(np.median(neg)) if len(neg) else -.5
        sigma = float(max(np.std(neg), .3)) if len(neg) > 2 else .5
        hrs = max(0.0, (cur - low) / -slope) if slope < 0 else 99
        fc[n] = (cur, slope, sigma, low)
        rows.append({"Bed": n, "Crop": crop_names[i], "Now %": round(cur), "Drying rate %/h": round(-slope, 2),
                     "Hours until water needed": round(hrs, 1),
                     "Water at": (pd.Timestamp.now() + pd.Timedelta(hours=hrs)).strftime("%a %I:%M %p")})
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    pick = st.selectbox("Show 24-hour forecast for", list(fc))
    cur, slope, sigma, low = fc[pick]; hh = np.arange(0, 25)
    mid = np.clip(cur + slope * hh, 0, 100); band = 1.5 * sigma * np.sqrt(hh)
    ff = go.Figure()
    ff.add_trace(go.Scatter(x=hh, y=np.clip(mid + band, 0, 100), line=dict(width=0), showlegend=False))
    ff.add_trace(go.Scatter(x=hh, y=np.clip(mid - band, 0, 100), fill="tonexty", line=dict(width=0),
                            fillcolor="rgba(63,208,224,.25)", name="Likely range"))
    ff.add_trace(go.Scatter(x=hh, y=mid, name="Forecast", line=dict(color="#3fd0e0", width=4)))
    ff.add_hline(y=low, line_dash="dot", line_color="#ffc857", annotation_text="Water below this")
    ff.update_layout(height=320, xaxis_title="Hours from now", yaxis_title="Soil moisture %",
                     paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    st.plotly_chart(ff, width="stretch")

    st.subheader("Will the tank last? (7-day water budget)")
    need = []
    for k_ in range(7):
        et, rain = d["et0_fao_evapotranspiration"].iloc[k_], d["precipitation_sum"].iloc[k_]
        need.append(sum(max(0, et * CROPS[c]["kc"] - .8 * rain) * bed_area / .9 for c in crop_names))
    left = S.tank - np.cumsum(need)
    ft = go.Figure(go.Scatter(x=d["Date"], y=np.clip(left, 0, None), fill="tozeroy", line=dict(color="#3fd0e0", width=4)))
    ft.update_layout(height=260, yaxis_title="Tank litres left", paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    st.plotly_chart(ft, width="stretch")
    empty = next((k_ for k_, v_ in enumerate(left) if v_ <= 0), None)
    st.info(f"Expected use: about {np.mean(need):.0f} L per day. " +
            (f"Tank runs empty around **{d['Date'].iloc[empty]}**. Plan a refill before then." if empty is not None
             else "Tank should last the full 7 days."))

    st.subheader("Yield outlook (FAO water-stress model)")
    yr = []
    for i in range(n_beds):
        c = crop_names[i]; avg_m = S.hist[f"Bed {i+1}"].tail(48).mean()
        ratio = float(np.clip(avg_m / (CROPS[c]["low"] + 10), 0, 1))
        pot = BASE_YIELD[c] * bed_area; est = pot * max(0, 1 - KY[c] * (1 - ratio))
        yr.append({"Bed": f"Bed {i+1}", "Crop": c, "Potential kg": round(pot, 1), "Expected kg": round(est, 1),
                   "Loss from dry soil %": round(100 * (1 - est / pot), 1)})
    yd = pd.DataFrame(yr)
    fy = go.Figure([go.Bar(x=yd["Bed"], y=yd["Potential kg"], name="Potential", marker_color="#5b7077"),
                    go.Bar(x=yd["Bed"], y=yd["Expected kg"], name="Expected now", marker_color="#9be564")])
    fy.update_layout(barmode="group", height=280, paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    st.plotly_chart(fy, width="stretch")
    st.dataframe(yd, width="stretch", hide_index=True)
    st.caption("Estimates use typical seasonal yields and the FAO-33 water-stress formula. They are guides, not guarantees.")
    if st.button("🤖 Ask AI to explain these predictions"):
        with st.spinner("AI is thinking…"):
            st.write(ask_ai("Explain these predictions simply and give 3 actions for this week.",
                            context_text() + "\n\nPredictions:\n" + pd.DataFrame(rows).to_string(index=False)
                            + "\n\nYield:\n" + yd.to_string(index=False)))

# ================================================================== CROP GENOMICS
MARKERS = {
    "DREB2A": ("Drought and heat master switch", {"drought": 3, "heat": 2}),
    "NCED":   ("Makes ABA hormone, closes leaf pores to save water", {"drought": 3}),
    "P5CS":   ("Makes proline, protects cells from drying and salt", {"drought": 2, "salt": 2}),
    "ERECTA": ("Leaf pore density, better water-use efficiency", {"drought": 2}),
    "HSFA1":  ("Heat-shock regulator, protects proteins in heat", {"heat": 3}),
    "SOS1":   ("Pumps sodium out of roots", {"salt": 3}),
    "HKT1":   ("Keeps sodium out of leaves", {"salt": 2}),
}
ARCH = {
    "Local landrace (drought-adapted)": {"DREB2A": 2, "NCED": 2, "P5CS": 1, "ERECTA": 1, "HSFA1": 1, "SOS1": 0, "HKT1": 1},
    "High-yield hybrid":               {"DREB2A": 0, "NCED": 1, "P5CS": 0, "ERECTA": 0, "HSFA1": 1, "SOS1": 0, "HKT1": 0},
    "Heat-tolerant line":              {"DREB2A": 1, "NCED": 0, "P5CS": 1, "ERECTA": 1, "HSFA1": 2, "SOS1": 0, "HKT1": 0},
    "Salt-tolerant line":              {"DREB2A": 0, "NCED": 1, "P5CS": 2, "ERECTA": 0, "HSFA1": 0, "SOS1": 2, "HKT1": 2},
}
TRAITS = ["drought", "heat", "salt"]

def trait_scores(g):
    out = {}
    for t in TRAITS:
        num = sum(w[t] * g.get(m, 0) / 2 for m, (_, w) in MARKERS.items() if t in w)
        den = sum(w[t] for _, (_, w) in MARKERS.items() if t in w)
        out[t] = 100 * num / den
    return out

def env_stress(i):
    low = CROPS[crop_names[i]]["low"] + 10
    return {"drought": float(np.clip((low - S.beds[i]["moist"]) / low, 0, 1)),
            "heat": float(np.clip((d["temperature_2m_max"].iloc[0] - 32) / 10, 0, 1)),
            "salt": float(np.clip((S.iot[i]["ec"] - 1.5) / 2, 0, 1))}

def ge_risk(sc, env):
    p = 1.0
    for t in TRAITS: p *= 1 - env[t] * (1 - sc[t] / 100)
    return 100 * (1 - p)

with t8:
    st.subheader("Crop genetics meets live field conditions")
    st.caption("Match each bed's plant genotype (its gene markers) with today's drought, heat and salt stress "
               "to see risk and the best variety to plant.")
    lines = dict(ARCH)
    up = st.file_uploader("Optional: upload your seed's marker data (CSV with columns marker,dosage)", type="csv")
    if up is not None:
        try:
            u = pd.read_csv(up); lines["My uploaded line"] = {str(r.marker): int(r.dosage) for r in u.itertuples()}
        except Exception as e:
            st.error(f"Could not read the CSV: {e}")
    st.download_button("⬇ CSV template", "marker,dosage\n" + "\n".join(f"{m},1" for m in MARKERS), "genotype_template.csv")
    gcol = st.columns(min(n_beds, 4)); chosen = []
    for i in range(n_beds):
        chosen.append(gcol[i % len(gcol)].selectbox(f"Bed {i+1} ({crop_names[i]}) genotype", list(lines), key=f"geno{i}"))
    summ = []
    for i in range(n_beds):
        env = env_stress(i); sc = trait_scores(lines[chosen[i]]); r = ge_risk(sc, env)
        best = min(lines, key=lambda k_: ge_risk(trait_scores(lines[k_]), env))
        summ.append({"Bed": f"Bed {i+1}", "Genotype": chosen[i], "Drought tol.": round(sc["drought"]),
                     "Heat tol.": round(sc["heat"]), "Salt tol.": round(sc["salt"]),
                     "Stress risk %": round(r), "Best line for today": best,
                     "Risk with best %": round(ge_risk(trait_scores(lines[best]), env))})
    st.dataframe(pd.DataFrame(summ), width="stretch", hide_index=True)

    sel = st.selectbox("Inspect bed", range(n_beds), format_func=lambda i: f"Bed {i+1} · {crop_names[i]}")
    g = lines[chosen[sel]]; sc = trait_scores(g); env = env_stress(sel)
    L, R = st.columns(2)
    fr = go.Figure(go.Scatterpolar(r=[sc[t] for t in TRAITS] + [sc["drought"]],
                   theta=["Drought", "Heat", "Salt", "Drought"], fill="toself", line=dict(color="#9be564")))
    fr.add_trace(go.Scatterpolar(r=[100 * env[t] for t in TRAITS] + [100 * env["drought"]],
                 theta=["Drought", "Heat", "Salt", "Drought"], fill="toself", line=dict(color="#ff6b6b"), name="Field stress today"))
    fr.update_layout(title="Green: plant tolerance · Red: stress today", height=340, paper_bgcolor="rgba(0,0,0,0)",
                     font=dict(color="#e8f4f2"), polar=dict(radialaxis=dict(range=[0, 100])), showlegend=False)
    L.plotly_chart(fr, width="stretch")
    gene_rows = []
    for m, (what, w) in MARKERS.items():
        e = max(env[t] for t in w); dose = g.get(m, 0)
        state = ("▲ switched on, protecting" if dose > 0 else "⚠ no protection") if e > .3 else "idle, no stress"
        gene_rows.append({"Marker": m, "Job": what, "Copies": f"{dose}/2", "Right now": state})
    R.dataframe(pd.DataFrame(gene_rows), width="stretch", hide_index=True, height=300)
    if sc["drought"] >= 70 and .1 < env["drought"] < .5:
        advice = "Strong drought genes. You can try **deficit irrigation** and cut water by about 15%."
    elif sc["drought"] < 40 and env["drought"] > .3:
        advice = "Weak drought genes and the soil is dry. **Water earlier** and raise the dry-line by about 5%."
    else:
        advice = "Keep the normal irrigation plan for this genotype."
    st.success(advice)
    st.caption("The marker panel and line profiles are simplified educational references, not lab results. "
               "For real decisions, upload your seed supplier's or a genotyping lab's marker data as CSV "
               "(Pakistani options include NARC and NIGAB).")
    if st.button("🤖 Ask AI for genotype and variety advice"):
        with st.spinner("AI is thinking…"):
            st.write(ask_ai("Explain this genotype result simply. Suggest which variety to plant next season, "
                            "and any irrigation changes.",
                            context_text() + f"\n\nBed {sel+1} genotype: {chosen[sel]} scores {sc}, today's stress {env}.\n"
                            + pd.DataFrame(summ).to_string(index=False)))

# ================================================================== VIRTUAL MQTT LAB
with t9:
    st.subheader("Virtual MQTT cloud (test mode)")
    st.caption("A simulated cloud broker. No internet, account or hardware needed. Virtual ESP32 devices publish "
               "sensor data to topics, the app subscribes, and valve commands travel back the same way.")
    q1, q2, q3 = st.columns(3)
    farm = q1.text_input("Farm ID", "farm1", key="farm_id")
    q2.slider("Packet loss %", 0, 60, 5, key="loss_pct")
    q3.selectbox("QoS (0 = send once, 1 = retry once)", [0, 1], key="qos")
    st.code(f"App subscribes:    roofdrip/{farm}/+/telemetry\nDevices subscribe: roofdrip/{farm}/+/cmd", language="text")

    mq = S.mqtt; lg = pd.DataFrame(mq["log"])
    ok_n = mq["sent"] - mq["dropped"]
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(card("Messages sent", mq["sent"]), unsafe_allow_html=True)
    k2.markdown(card("Delivered", ok_n, "#9be564"), unsafe_allow_html=True)
    k3.markdown(card("Dropped", f"{100 * mq['dropped'] / max(1, mq['sent']):.0f}%", "#ff6b6b"), unsafe_allow_html=True)
    k4.markdown(card("Avg delay", f"{lg['ms'].mean():.0f} ms" if len(lg) else "–", "#ffc857"), unsafe_allow_html=True)

    b1, b2 = st.columns(2)
    if b1.button("▶ Run 6 steps (1 hour)"):
        for _ in range(6): tick()
        st.rerun()
    if b2.button("🧹 Clear message log"):
        S.mqtt = {"log": [], "sent": 0, "dropped": 0}; st.rerun()

    st.markdown("**Fault injection** (then press *Next 10 min* and open the IoT Hub tab to see the alert)")
    fa, fb, fc_ = st.columns([1, 2, 1])
    fbed = fa.selectbox("Bed", range(n_beds), format_func=lambda i: f"Bed {i+1}")
    FAULTS = {"Device goes offline": "offline", "Battery nearly dead": "lowbat", "Salty soil": "salt",
              "Stuck sensor": "stuck", "Pipe leak": "leak", "Clogged emitter (open the valve first)": "clog"}
    ftype = fb.selectbox("Fault", list(FAULTS))
    if fc_.button("💥 Inject fault"):
        key = FAULTS[ftype]
        S.faults.setdefault(fbed, {})[key] = S.beds[fbed]["moist"] if key == "stuck" else True
        st.toast(f"{ftype} injected on Bed {fbed+1}"); tick(); st.rerun()
    if S.faults:
        st.write("Active faults: " + ", ".join(f"Bed {i+1}: {', '.join(f)}" for i, f in S.faults.items() if f))
        if st.button("✅ Clear all faults"):
            S.faults.clear(); st.rerun()

    if len(lg):
        st.markdown("**Live message log** (valve switches in the 3D tab also appear here)")
        st.dataframe(lg.head(30)[["time", "dir", "topic", "QoS", "status", "ms", "payload"]],
                     width="stretch", hide_index=True)
        fl = go.Figure(go.Scatter(y=lg[lg.status == "delivered"]["ms"].iloc[::-1].values, mode="lines+markers",
                                  line=dict(color="#3fd0e0")))
        fl.update_layout(title="Delivery delay (ms)", height=240, paper_bgcolor="rgba(0,0,0,0)",
                         plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
        st.plotly_chart(fl, width="stretch")
    else:
        st.info("No messages yet. Press **Next 10 min** or **Run 6 steps** to start the virtual devices.")
    st.caption("Going real later: swap this simulator for the paho-mqtt library and a free broker such as HiveMQ Cloud. "
               "The topics and message format stay exactly the same.")

# ================================================================== WEATHER AI
HV = {"temp": "temperature_2m", "hum": "relative_humidity_2m", "rain": "precipitation",
      "wind": "wind_speed_10m", "et": "et0_fao_evapotranspiration"}

@st.cache_data(ttl=1800, show_spinner=False)
def hourly_ensemble(la, lo):
    url = (f"https://api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&timezone=auto&forecast_days=3"
           "&hourly=" + ",".join(HV.values()) + "&models=best_match,ecmwf_ifs025,gfs_seamless,icon_seamless")
    try:
        h = pd.DataFrame(requests.get(url, timeout=10).json()["hourly"])
        out = pd.DataFrame({"time": pd.to_datetime(h["time"])})
        for k_, v_ in HV.items():
            cols = [c for c in h.columns if c.startswith(v_ + "_")] or ([v_] if v_ in h else [])
            out[k_] = h[cols].mean(axis=1)
            out[k_ + "_sd"] = h[cols].std(axis=1).fillna(0) if len(cols) > 1 else 0.0
        return out if len(out) >= 24 else None
    except Exception:
        return None

def demo_hourly():
    t = pd.date_range(pd.Timestamp.now().floor("h"), periods=72, freq="h"); x = np.arange(72); hr = t.hour.values
    rng = np.random.default_rng(3)
    df_ = pd.DataFrame({"time": t, "temp": 31 + 7 * np.sin((hr - 9) / 24 * 2 * np.pi) + rng.normal(0, .4, 72),
                        "hum": np.clip(55 - 20 * np.sin((hr - 9) / 24 * 2 * np.pi) + (x > 30) * 25, 20, 100),
                        "rain": np.where((x > 32) & (x < 37), 2.5, 0.0), "wind": 12 + 6 * np.sin(x / 6) + (x > 30) * 14,
                        "et": np.maximum(0, np.sin((hr - 6) / 12 * np.pi)) * .6})
    for c in HV: df_[c + "_sd"] = df_[c].abs() * .06 + .1
    return df_

@st.cache_data(ttl=3600, show_spinner=False)
def geocode(q):
    try:
        return requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": q, "count": 5},
                            timeout=8).json().get("results", [])
    except Exception:
        return []

with t10:
    st.subheader("Weather AI: 72-hour farm forecast")
    st.caption("Four free weather models are combined. When they disagree, the forecast is less certain, and you see that as a shaded band.")
    g1, g2 = st.columns([2, 1])
    q = g1.text_input("Search another place (optional)", "", placeholder="e.g. Murree, Faisalabad, Multan")
    wlat, wlon, wname = lat, lon, place
    if q:
        res = geocode(q)
        if res:
            ix = g1.selectbox("Pick the match", range(len(res)),
                              format_func=lambda i: f"{res[i]['name']}, {res[i].get('admin1', '')}, {res[i]['country']}")
            wlat, wlon, wname = res[ix]["latitude"], res[ix]["longitude"], res[ix]["name"]
        else:
            g1.warning("Place not found. Showing your farm location.")
    g2.map(pd.DataFrame({"lat": [wlat], "lon": [wlon]}), size=3000, height=150)

    wx = hourly_ensemble(round(wlat, 3), round(wlon, 3))
    if wx is None:
        wx = demo_hourly(); st.info("Live forecast is not reachable, so demo weather is shown.")
    w1, w2, w3, w4 = st.columns(4)
    horizon = w1.select_slider("Hours ahead", [24, 48, 72], 72)
    dT = w2.slider("What-if: temperature change °C", -5.0, 8.0, 0.0, .5)
    rx = w3.slider("What-if: rain multiplier", 0.0, 3.0, 1.0, .1)
    wlim = w4.slider("Wind alert km/h", 15, 60, 30)

    df = wx.head(horizon).copy()
    if df["et"].isna().all():
        shape = np.maximum(0, np.sin((df["time"].dt.hour - 6) / 12 * np.pi))
        df["et"] = shape * float(d["et0_fao_evapotranspiration"].iloc[0]) / 7.6
    df = df.fillna(0)
    df["temp"] += dT; df["rain"] = df["rain"].clip(lower=0) * rx; df["et"] = df["et"].clip(lower=0) * (1 + .04 * dT)
    conf = 100 * (1 - .5 * np.clip(df["temp_sd"].mean() / 3, 0, 1) - .5 * np.clip(df["rain_sd"].mean() / 1.5, 0, 1))
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(card("Hottest hour", f"{df['temp'].max():.0f}°C", "#ffc857"), unsafe_allow_html=True)
    c2.markdown(card("Total rain", f"{df['rain'].sum():.1f} mm", "#3fd0e0"), unsafe_allow_html=True)
    c3.markdown(card("Peak wind", f"{df['wind'].max():.0f} km/h"), unsafe_allow_html=True)
    c4.markdown(card("Forecast confidence", f"{conf:.0f}%", "#9be564" if conf >= 70 else "#ffc857"), unsafe_allow_html=True)

    metric = st.radio("Show", ["Temperature °C", "Rain mm", "Humidity %", "Wind km/h"], horizontal=True)
    col_ = {"Temperature °C": "temp", "Rain mm": "rain", "Humidity %": "hum", "Wind km/h": "wind"}[metric]
    sd = df[col_ + "_sd"]
    fw = go.Figure()
    fw.add_trace(go.Scatter(x=df["time"], y=df[col_] + 1.5 * sd, line=dict(width=0), showlegend=False))
    fw.add_trace(go.Scatter(x=df["time"], y=(df[col_] - 1.5 * sd).clip(lower=0), fill="tonexty", line=dict(width=0),
                            fillcolor="rgba(63,208,224,.25)", name="Model disagreement"))
    fw.add_trace(go.Scatter(x=df["time"], y=df[col_], name=metric, line=dict(color="#3fd0e0", width=4)))
    fw.update_layout(height=320, hovermode="x unified", paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    fw.update_xaxes(rangeslider_visible=True)
    st.plotly_chart(fw, width="stretch")

    tt = st.slider("Time travel: drag to any hour", 0, len(df) - 1, 0)
    r_ = df.iloc[tt]
    st.write(f"**{r_['time']:%A %d %b, %I %p}**")
    t1_, t2_, t3_, t4_ = st.columns(4)
    t1_.markdown(card("Temperature", f"{r_['temp']:.0f}°C", "#ffc857"), unsafe_allow_html=True)
    t2_.markdown(card("Rain", f"{r_['rain']:.1f} mm", "#3fd0e0"), unsafe_allow_html=True)
    t3_.markdown(card("Humidity", f"{r_['hum']:.0f}%"), unsafe_allow_html=True)
    t4_.markdown(card("Wind", f"{r_['wind']:.0f} km/h"), unsafe_allow_html=True)

    st.subheader("Predicted soil moisture for each bed")
    sim, rows_w = {}, []
    for i in range(n_beds):
        c = CROPS[crop_names[i]]; m = S.beds[i]["moist"]; path = []
        for rr, ee in zip(df["rain"], df["et"]):
            m = float(np.clip(m + (.8 * rr - ee * c["kc"]) * 100 / 60, 5, 100)); path.append(m)
        sim[i] = path
        j = next((j_ for j_, v_ in enumerate(path) if v_ < c["low"]), None)
        adv = ("No watering needed" if j is None else "Water now" if j < 6 else
               f"Water before {(df['time'].iloc[j] - pd.Timedelta(hours=2)):%a %I %p}")
        rows_w.append({"Bed": f"Bed {i+1}", "Crop": crop_names[i], "Now %": round(S.beds[i]["moist"]),
                       "Lowest %": round(min(path)), "Goes dry at": "stays OK" if j is None else f"{df['time'].iloc[j]:%a %I %p}",
                       "Advice": adv})
    fs = go.Figure()
    for i, p_ in sim.items(): fs.add_trace(go.Scatter(x=df["time"], y=p_, name=f"Bed {i+1}", line=dict(width=3)))
    fs.add_trace(go.Bar(x=df["time"], y=df["rain"] * 10, name="Rain (×10)", marker_color="rgba(58,123,213,.5)"))
    fs.update_layout(height=300, hovermode="x unified", yaxis_title="Soil moisture %", paper_bgcolor="rgba(0,0,0,0)",
                     plot_bgcolor="rgba(18,50,58,.5)", font=dict(color="#e8f4f2"))
    st.plotly_chart(fs, width="stretch")
    st.dataframe(pd.DataFrame(rows_w), width="stretch", hide_index=True)

    st.subheader("Farm risk calendar")
    risk = pd.DataFrame({"Heat 35°C+": (df["temp"] >= 35) * 1,
                         "Fungal disease (humid and warm)": ((df["hum"] >= 85) & df["temp"].between(18, 28)) * 1,
                         "Strong wind": (df["wind"] >= wlim) * 1, "Heavy rain 5 mm/h+": (df["rain"] >= 5) * 1})
    fh = go.Figure(go.Heatmap(z=risk.T.values, x=df["time"], y=list(risk.columns),
                              colorscale=[[0, "#12323a"], [1, "#ff6b6b"]], showscale=False))
    fh.update_layout(height=230, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)",
                     font=dict(color="#e8f4f2"))
    st.plotly_chart(fh, width="stretch")
    tips = {"Heat 35°C+": "Shade net on the roof and water early morning.",
            "Fungal disease (humid and warm)": "Water only in the morning, space plants for airflow, remove wet leaves.",
            "Strong wind": "Stake tall plants and secure drip lines and shade nets.",
            "Heavy rain 5 mm/h+": "Check roof drainage and pause irrigation."}
    hit = False
    for name_, tip in tips.items():
        n_h = int(risk[name_].sum())
        if n_h: hit = True; st.warning(f"**{name_}**: {n_h} hours in the next {horizon} h. {tip}")
    if not hit: st.success("No weather risks in this window.")

    if st.button("🤖 Ask AI for my 72-hour weather plan"):
        with st.spinner("AI is thinking…"):
            st.write(ask_ai("Using this forecast, give a simple hour-aware plan for the next 3 days: watering, "
                            "protection and any disease risk. Mention the forecast confidence.",
                            context_text() + f"\n\nForecast ({wname}, what-if {dT:+}°C, rain x{rx}): max temp {df['temp'].max():.0f}, "
                            f"rain {df['rain'].sum():.1f} mm, peak wind {df['wind'].max():.0f}, confidence {conf:.0f}%.\n"
                            + pd.DataFrame(rows_w).to_string(index=False)
                            + "\nRisk hours: " + str({k_: int(v_) for k_, v_ in risk.sum().items()})))


# ================================================================== 3D WEATHER LIVE
import streamlit.components.v1 as components

WEATHER3D_HTML = r'''<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
html,body{margin:0;height:100%;overflow:hidden;background:#08161a;font-family:'Segoe UI',system-ui,sans-serif;color:#e8f4f2}
#c{position:absolute;inset:0}#c canvas{display:block}
.glass{background:rgba(8,22,26,.66);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border:1px solid rgba(63,208,224,.35);border-radius:14px;padding:10px 12px;position:absolute}
#top{left:10px;top:10px;max-width:50%}#advice{right:10px;top:10px;max-width:32%;font-size:13px;line-height:1.35}
#bar{left:10px;right:10px;bottom:10px;display:flex;flex-direction:column;gap:8px}
.chips{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.row{display:flex;gap:14px;align-items:center;font-size:12px;flex-wrap:wrap}
button{background:#12323a;color:#e8f4f2;border:1px solid #1d4650;border-radius:999px;padding:6px 11px;cursor:pointer;font-size:12px}
button.on{background:#3fd0e0;color:#052026;font-weight:700}
@media(max-width:640px){#advice{display:none}#top{max-width:92%}}
</style></head><body>
<div id="c"></div>
<div id="top" class="glass"><div id="mname" style="font-size:20px;font-weight:700"></div><div id="hud" style="font-size:13px;opacity:.9"></div><div id="worst" style="font-size:12px;margin-top:4px;opacity:.75"></div></div>
<div id="advice" class="glass"><b>What to do</b><div id="adv"></div></div>
<div id="bar" class="glass">
<div class="chips"><button id="live">📍 Live now</button><button id="play">▶ Play forecast</button><span id="chips" class="chips"></span></div>
<div class="row"><input type="range" id="hs" min="0" max="71" value="0" step="1" style="flex:1;min-width:140px"><label>Intensity <input type="range" id="int" min=".2" max="1.5" step=".05" value="1"></label><label><input type="checkbox" id="auto" checked> Auto-rotate</label></div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const D=__DATA__;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),rnd=(a,b)=>a+Math.random()*(b-a);
const MODES={
clear:{n:"Clear and sunny",e:"☀️",sky:0x7ec8f0,fog:.005,sun:1.1,cl:0xffffff,w:.02,adv:"Fine weather. Follow your normal drip plan."},
rain:{n:"Heavy rain",e:"🌧️",sky:0x5f7f93,fog:.014,sun:.45,cl:0x7d8b94,w:.06,adv:"Pause drip irrigation and check the roof drains. Rain waters the beds for free."},
storm:{n:"Thunderstorm",e:"⛈️",sky:0x2b3340,fog:.02,sun:.25,cl:0x39424d,w:.16,adv:"Keep valves closed, protect electronics from lightning, and stake tall plants."},
hail:{n:"Hailstorm",e:"🧊",sky:0x4a5560,fog:.018,sun:.3,cl:0x5c6670,w:.1,adv:"Cover beds with hail net or a tarp now. Hail can shred leaves and bruise fruit."},
wind:{n:"Dust and wind storm",e:"🌪️",sky:0xc2a36b,fog:.03,sun:.5,cl:0xb59a6a,w:.3,adv:"Secure shade nets and drip lines, stake plants, and rinse dust off leaves afterwards."},
heat:{n:"Heatwave",e:"🔥",sky:0xffb85c,fog:.008,sun:1.4,cl:0xffe0a8,w:.02,adv:"Add shade net, water early morning or evening, mulch the beds and check the tank."},
frost:{n:"Cold wave and frost",e:"❄️",sky:0xbfd9ea,fog:.02,sun:.5,cl:0xdfeaf2,w:.03,adv:"Cover plants with a plastic tunnel overnight, water at midday and drain lines to stop freezing."},
fog:{n:"Dense fog",e:"🌫️",sky:0xb8c4c9,fog:.07,sun:.4,cl:0xcfd6da,w:.01,adv:"Fungal disease risk. Water only in the morning, improve airflow and remove wet leaves."},
flood:{n:"Flash flood",e:"🌊",sky:0x4b6a82,fog:.02,sun:.3,cl:0x4e5c68,w:.08,adv:"Stop irrigation, clear drains, move tools and seedlings up and keep the tank lid closed."},
cyclone:{n:"Cyclone or tornado",e:"🌀",sky:0x39414d,fog:.028,sun:.25,cl:0x2f3640,w:.5,adv:"Remove loose items, tie down shade nets, secure the tank and keep all valves closed."}
};
const wrap=document.getElementById('c');
const R=new THREE.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(window.devicePixelRatio||1,2));wrap.appendChild(R.domElement);
const skyT=new THREE.Color(0x7ec8f0),skyNow=new THREE.Color(0x7ec8f0);
const S=new THREE.Scene();S.background=skyNow;S.fog=new THREE.FogExp2(0x7ec8f0,.005);
const cam=new THREE.PerspectiveCamera(50,1,.1,300);
let az=.75,el=.5,dist=24,auto=true,drag=false,lx=0,ly=0;
function place(){cam.position.set(dist*Math.cos(el)*Math.sin(az),dist*Math.sin(el),dist*Math.cos(el)*Math.cos(az));cam.lookAt(0,-.5,0)}
function resize(){const w=window.innerWidth,h=window.innerHeight;R.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix()}
window.addEventListener('resize',resize);resize();
const cv=R.domElement;
cv.addEventListener('pointerdown',e=>{drag=true;lx=e.clientX;ly=e.clientY});
window.addEventListener('pointerup',()=>{drag=false});
cv.addEventListener('pointermove',e=>{if(!drag)return;az-=(e.clientX-lx)*.008;el=clamp(el+(e.clientY-ly)*.006,.08,1.4);lx=e.clientX;ly=e.clientY});
cv.addEventListener('wheel',e=>{e.preventDefault();dist=clamp(dist+e.deltaY*.02,9,50)},{passive:false});
const hemi=new THREE.HemisphereLight(0xffffff,0x4a5a44,.9);S.add(hemi);
const sunL=new THREE.DirectionalLight(0xffffff,1.1);sunL.position.set(10,16,8);S.add(sunL);
const flash=new THREE.PointLight(0xbcd2ff,0,90);flash.position.set(0,12,0);S.add(flash);
const std=(c,o)=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.8,metalness:.05},o||{}));
function box(w,h,d,x,y,z,mat){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(x,y,z);S.add(m);return m}
function label(txt,x,y,z,s){const c=document.createElement('canvas');c.width=512;c.height=96;const g=c.getContext('2d');g.fillStyle='rgba(8,22,26,.78)';g.fillRect(0,0,512,96);g.fillStyle='#e8f4f2';g.font='bold 38px sans-serif';g.textAlign='center';g.fillText(txt,256,62);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthTest:false}));sp.position.set(x,y,z);sp.scale.set(2.8*s,.52*s,1);S.add(sp);return sp}
const gnd=new THREE.Mesh(new THREE.PlaneGeometry(200,200),std(0x4f7a3a));gnd.rotation.x=-Math.PI/2;gnd.position.y=-5.6;S.add(gnd);
const n=D.beds.length,cols=n<=4?2:4,rows=Math.ceil(n/cols),SX=3.4,SZ=3.0,RW=cols*SX+1.4,RD=rows*SZ+1.4;
box(RW,5.2,RD,0,-2.8,0,std(0xb9b2a5));
box(RW+.4,.4,RD+.4,0,-.2,0,std(0x7d8488));
const pm=std(0x9aa1a6);box(RW+.4,.5,.2,0,.25,RD/2+.1,pm);box(RW+.4,.5,.2,0,.25,-RD/2-.1,pm);box(.2,.5,RD,RW/2+.1,.25,0,pm);box(.2,.5,RD,-RW/2-.1,.25,0,pm);
const plants=[],leaves=[],leafMats=[],bedPos=[];
D.beds.forEach((b,i)=>{
const c=i%cols,r=Math.floor(i/cols),x=(c-(cols-1)/2)*SX,z=(r-(rows-1)/2)*SZ;bedPos.push([x,z]);
const wet=clamp(b.m/100,0,1);
box(2.6,.5,2.2,x,.25,z,std(new THREE.Color(0xb08a5a).lerp(new THREE.Color(0x3a2a1c),wet)));
const tube=new THREE.Mesh(new THREE.CylinderGeometry(.12,.12,1.3,12),std(0xffffff,{transparent:true,opacity:.25}));tube.position.set(x+1.45,.65,z+1.0);S.add(tube);
const colr=b.m<35?0xff6b6b:b.m<50?0xffc857:b.m<75?0x9be564:0x3fd0e0,fh=Math.max(.05,1.3*wet);
const fill=new THREE.Mesh(new THREE.CylinderGeometry(.09,.09,fh,12),new THREE.MeshBasicMaterial({color:colr}));fill.position.set(x+1.45,fh/2,z+1.0);S.add(fill);
const lm=std(0x3f9e4a);leafMats.push(lm);
for(let k=0;k<6;k++){const g=new THREE.Group();g.position.set(x+(k%3-1)*.85,.5,z+(k<3?-.5:.5));
const st=new THREE.Mesh(new THREE.CylinderGeometry(.035,.05,.5,6),std(0x4b7a2e));st.position.y=.25;g.add(st);
const lf=new THREE.Mesh(new THREE.SphereGeometry(.27,10,8),lm);lf.position.y=.62;lf.scale.y=.85;g.add(lf);S.add(g);
plants.push({g,ph:Math.random()*6});leaves.push({m:lf,i});}
[-.7,0,.7].forEach(lz=>box(2.6,.05,.05,x,.56,z+lz,std(0x222a2e)));
label('Bed '+(i+1)+' · '+b.crop+' '+Math.round(b.m)+'%',x,1.9,z,1);
});
const tx=RW/2+1.3,tz=-RD/2+1;
box(2.2,.3,2.2,tx,-.15,tz,std(0x7d8488));
const tank=new THREE.Mesh(new THREE.CylinderGeometry(.9,.9,2.4,24),std(0x9fd8ff,{transparent:true,opacity:.28}));tank.position.set(tx,1.2,tz);S.add(tank);
const th=Math.max(.05,2.2*D.tank),tw=new THREE.Mesh(new THREE.CylinderGeometry(.82,.82,th,24),new THREE.MeshBasicMaterial({color:0x3fd0e0}));tw.position.set(tx,.1+th/2,tz);S.add(tw);
label('Tank '+Math.round(D.tank*100)+'%',tx,3.2,tz,.9);
const clouds=[];
for(let i=0;i<9;i++){const g=new THREE.Group(),mat=std(0xffffff,{transparent:true,opacity:.92,flatShading:true});
for(let k=0;k<5;k++){const s=new THREE.Mesh(new THREE.SphereGeometry(rnd(1.6,2.8),8,6),mat);s.position.set(k*1.8-3.6,rnd(-.4,.6),rnd(-1,1));g.add(s)}
g.position.set(rnd(-30,30),rnd(10,13),rnd(-22,6));g.scale.setScalar(rnd(.9,1.6));S.add(g);clouds.push({g,mat,sp:rnd(.4,1.2)})}
const sun=new THREE.Mesh(new THREE.SphereGeometry(1.6,20,16),new THREE.MeshBasicMaterial({color:0xfff2b0}));sun.position.set(-16,13,-16);S.add(sun);
const dotT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');const gr=g.createRadialGradient(32,32,0,32,32,32);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
function pts(n,size,color,op){const a=new Float32Array(n*3),g=new THREE.BufferGeometry(),at=new THREE.BufferAttribute(a,3);g.setAttribute('position',at);
const p=new THREE.Points(g,new THREE.PointsMaterial({color,size,map:dotT,transparent:true,opacity:op,depthWrite:false}));p.frustumCulled=false;p.visible=false;S.add(p);return{p,a,at,n,g}}
const BX=20,BZ=16;
function scatter(s,ym){for(let i=0;i<s.n;i++){s.a[i*3]=rnd(-BX,BX);s.a[i*3+1]=rnd(0,ym);s.a[i*3+2]=rnd(-BZ,BZ)}s.at.needsUpdate=true}
const hail=pts(1000,.24,0xffffff,.95),snow=pts(1500,.22,0xffffff,.9),dust=pts(2500,.4,0xc9a86a,.55),mist=pts(600,2.6,0xdfe6e8,.18),heat=pts(500,.55,0xffd27a,.3),tor=pts(2200,.28,0x6b5f52,.8),drops=pts(n*18,.14,0x3fd0e0,1);
scatter(hail,16);scatter(snow,16);scatter(dust,10);scatter(mist,6);scatter(heat,6);drops.p.visible=true;
const torA=new Float32Array(tor.n),torH=new Float32Array(tor.n);for(let i=0;i<tor.n;i++){torA[i]=rnd(0,6.28);torH[i]=rnd(0,15)}
const RN=3200,rp=new Float32Array(RN*3),rl=new Float32Array(RN*6),rg=new THREE.BufferGeometry(),rat=new THREE.BufferAttribute(rl,3);rg.setAttribute('position',rat);
const rain=new THREE.LineSegments(rg,new THREE.LineBasicMaterial({color:0xaed6ff,transparent:true,opacity:.55}));rain.frustumCulled=false;rain.visible=false;S.add(rain);
for(let i=0;i<RN;i++){rp[i*3]=rnd(-BX,BX);rp[i*3+1]=rnd(0,16);rp[i*3+2]=rnd(-BZ,BZ)}
const BS=12,bl=new Float32Array(BS*3),boltG=new THREE.BufferGeometry(),bat=new THREE.BufferAttribute(bl,3);boltG.setAttribute('position',bat);
const bolt=new THREE.Line(boltG,new THREE.LineBasicMaterial({color:0xf2f6ff}));bolt.frustumCulled=false;bolt.visible=false;S.add(bolt);
const water=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.MeshStandardMaterial({color:0x3b79a8,transparent:true,opacity:.72,roughness:.2}));water.rotation.x=-Math.PI/2;water.position.y=-6;S.add(water);
let mode='clear',inten=1,tm=0,nextBolt=2,boltT=0,slant=0,rspeed=16,waterT=-6;
function strike(){const x=rnd(-14,14),z=rnd(-10,6);for(let i=0;i<BS;i++){bl[i*3]=x+rnd(-.9,.9);bl[i*3+1]=13-i*(13/(BS-1));bl[i*3+2]=z+rnd(-.9,.9)}bat.needsUpdate=true;bolt.visible=true;flash.intensity=7;skyNow.set(0xdfe8ff);boltT=.12}
function setMode(m,i){
mode=m;if(i!==undefined)inten=i;const c=MODES[m];
skyT.set(c.sky);S.fog.color.set(c.sky);S.fog.density=c.fog;hemi.intensity=.35+c.sun*.5;sunL.intensity=c.sun;
rain.visible=['rain','storm','flood','cyclone'].includes(m);hail.p.visible=m==='hail';snow.p.visible=m==='frost';dust.p.visible=(m==='wind'||m==='cyclone');
mist.p.visible=m==='fog';heat.p.visible=m==='heat';tor.p.visible=m==='cyclone';sun.visible=(m==='clear'||m==='heat');
sun.scale.setScalar(m==='heat'?1.7:1);sun.material.color.set(m==='heat'?0xff9a2e:0xfff2b0);
slant={rain:2,storm:7,flood:3,cyclone:15}[m]||0;rspeed={rain:16,storm:22,flood:18,cyclone:28}[m]||16;waterT=(m==='flood')?-2.6:-6;
clouds.forEach(k=>k.mat.color.set(c.cl));
leafMats.forEach((lm,bi)=>{const dry=D.beds[bi].m<D.beds[bi].low+10;lm.color.set(m==='heat'&&dry?0xb5a43a:m==='frost'?0xa9d6c9:m==='wind'?0x7f9a52:0x3f9e4a)});
leaves.forEach(l=>{const dry=D.beds[l.i].m<D.beds[l.i].low+10;l.m.scale.y=(m==='heat'&&dry)?.5:.85});
document.getElementById('mname').textContent=c.e+' '+c.n;document.getElementById('adv').textContent=c.adv;
document.querySelectorAll('.mb').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
const f=clamp(inten/1.5,.1,1);rg.setDrawRange(0,Math.floor(RN*f)*2);[hail,snow,dust].forEach(s=>s.g.setDrawRange(0,Math.floor(s.n*Math.max(.15,f))));
}
let last=performance.now();
function frame(now){
requestAnimationFrame(frame);
const dt=Math.min(.05,(now-last)/1000);last=now;tm+=dt;
if(auto&&!drag)az+=dt*.12;place();
skyNow.lerp(skyT,.06);
const cfg=MODES[mode];
clouds.forEach(k=>{k.g.position.x+=k.sp*dt*(1+cfg.w*8);if(k.g.position.x>34)k.g.position.x=-34});
if(rain.visible){for(let i=0;i<RN;i++){const o3=i*3;let x=rp[o3]+slant*dt*1.5,y=rp[o3+1]-rspeed*dt;const z=rp[o3+2];if(y<0||x>BX){y=rnd(12,17);x=rnd(-BX,BX)}rp[o3]=x;rp[o3+1]=y;const o=i*6;rl[o]=x;rl[o+1]=y;rl[o+2]=z;rl[o+3]=x-slant*.05;rl[o+4]=y+.8;rl[o+5]=z}rat.needsUpdate=true}
if(hail.p.visible){for(let i=0;i<hail.n;i++){const o=i*3;hail.a[o+1]-=20*dt;hail.a[o]+=3*dt;if(hail.a[o+1]<0){hail.a[o+1]=rnd(12,17);hail.a[o]=rnd(-BX,BX)}}hail.at.needsUpdate=true}
if(snow.p.visible){for(let i=0;i<snow.n;i++){const o=i*3;snow.a[o+1]-=(.8+(i%5)*.2)*dt;snow.a[o]+=Math.sin(tm+i)*.4*dt;if(snow.a[o+1]<0)snow.a[o+1]=rnd(12,17)}snow.at.needsUpdate=true}
if(dust.p.visible){for(let i=0;i<dust.n;i++){const o=i*3;dust.a[o]+=(9+(i%7))*dt*(mode==='cyclone'?1.6:1);dust.a[o+1]+=Math.sin(tm*2+i)*.02;if(dust.a[o]>BX)dust.a[o]=-BX}dust.at.needsUpdate=true}
if(mist.p.visible){for(let i=0;i<mist.n;i++){const o=i*3;mist.a[o]+=.4*dt;if(mist.a[o]>BX)mist.a[o]=-BX}mist.at.needsUpdate=true}
if(heat.p.visible){for(let i=0;i<heat.n;i++){const o=i*3;heat.a[o+1]+=1.3*dt;heat.a[o]+=Math.sin(tm*3+i)*.01;if(heat.a[o+1]>6)heat.a[o+1]=0}heat.at.needsUpdate=true}
if(tor.p.visible){const cx=8+Math.sin(tm*.3)*5,cz=-9;for(let i=0;i<tor.n;i++){const h=torH[i],r=.5+h*.4+(i%5)*.08,a=torA[i]+tm*(4-h*.12),o=i*3;tor.a[o]=cx+Math.cos(a)*r;tor.a[o+1]=h;tor.a[o+2]=cz+Math.sin(a)*r}tor.at.needsUpdate=true}
if(mode==='storm'||mode==='cyclone'){nextBolt-=dt;if(nextBolt<=0){strike();nextBolt=(mode==='storm'?rnd(1.2,3.5):rnd(2.5,6))/Math.max(.4,inten)}}
boltT-=dt;if(boltT<=0)bolt.visible=false;flash.intensity*=.88;
if(mode==='heat')sun.scale.setScalar(1.7+Math.sin(tm*3)*.08);
const amp=cfg.w*inten;
plants.forEach(p=>{p.g.rotation.z=-amp*.8+Math.sin(tm*(2+amp*6)+p.ph)*amp*.6;p.g.rotation.x=Math.cos(tm*1.7+p.ph)*amp*.3});
water.position.y+=(waterT-water.position.y)*.02;water.material.opacity=.7+Math.sin(tm*2)*.04;water.visible=water.position.y>-5.9;
let di=0;D.beds.forEach((b,bi)=>{const bx=bedPos[bi][0],bz=bedPos[bi][1];for(let l=0;l<3;l++)for(let k=0;k<6;k++){const o=di*3;if(b.valve){const u=(tm*.7+k/6+l*.13)%1;drops.a[o]=bx-1.25+u*2.5;drops.a[o+1]=.64;drops.a[o+2]=bz+(l-1)*.7}else{drops.a[o+1]=-50}di++}});drops.at.needsUpdate=true;
R.render(S,cam);
}
const chips=document.getElementById('chips'),H=D.hours,sl=document.getElementById('hs');let hi=0,timer=null;
sl.max=H.length-1;
function stop(){if(timer){clearInterval(timer);timer=null}document.getElementById('play').textContent='▶ Play forecast'}
function showHour(i){hi=i;sl.value=i;const h=H[i],it=clamp(.5+Math.max(h.rain/6,h.wind/60),.4,1.5);document.getElementById('int').value=it;setMode(h.mode,it);
document.getElementById('hud').textContent=h.t+' · '+h.temp.toFixed(0)+'°C · rain '+h.rain.toFixed(1)+' mm · wind '+h.wind.toFixed(0)+' km/h · humidity '+h.hum.toFixed(0)+'%'}
Object.keys(MODES).forEach(k=>{const b=document.createElement('button');b.className='mb';b.dataset.m=k;b.textContent=MODES[k].e+' '+MODES[k].n.split(' ')[0];
b.onclick=()=>{stop();setMode(k,1);document.getElementById('int').value=1;document.getElementById('hud').textContent='Scenario demo: how this weather would hit your roof'};chips.appendChild(b)});
document.getElementById('play').onclick=()=>{if(timer){stop();return}document.getElementById('play').textContent='⏸ Pause';timer=setInterval(()=>showHour((hi+1)%H.length),1200)};
sl.oninput=()=>{stop();showHour(+sl.value)};
document.getElementById('live').onclick=()=>{stop();showHour(0)};
document.getElementById('int').oninput=e=>{inten=+e.target.value;setMode(mode)};
document.getElementById('auto').onchange=e=>{auto=e.target.checked};
const first={};H.forEach(h=>{if(h.mode!=='clear'&&!first[h.mode])first[h.mode]=h.t});
const comes=Object.keys(first).map(k=>MODES[k].e+' '+MODES[k].n+' from '+first[k]).join('  |  ');
document.getElementById('worst').textContent=comes?('Coming up: '+comes):'No severe weather expected in this window.';
showHour(0);requestAnimationFrame(frame);
</script></body></html>
'''

def wx_mode(r):
    t, rn, w, hu = r["temp"], r["rain"], r["wind"], r["hum"]
    if w >= 55: return "cyclone"
    if rn >= 10: return "flood"
    if rn >= 2.5 and w >= 30: return "storm"
    if rn >= 1: return "rain"
    if t >= 38: return "heat"
    if t <= 4: return "frost"
    if w >= 35 and hu < 45: return "wind"
    if hu >= 95 and w < 8: return "fog"
    return "clear"

with t11:
    st.subheader("3D rooftop with live animated weather")
    st.caption("Drag to rotate, scroll to zoom. Press **Play forecast** to watch the next hours, or tap any severe-weather "
               "button (hail, flood, cyclone…) to see how it would hit your beds. Soil, valves and tank match your app data.")
    hours = [{"t": f"{r['time']:%a %I %p}", "temp": float(r["temp"]), "rain": float(r["rain"]),
              "wind": float(r["wind"]), "hum": float(r["hum"]), "mode": wx_mode(r)} for r in df.to_dict("records")]
    scene = {"beds": [{"m": round(b["moist"], 1), "crop": crop_names[i], "valve": bool(b["valve"]),
                       "low": CROPS[crop_names[i]]["low"]} for i, b in enumerate(S.beds)],
             "tank": float(np.clip(S.tank / tank_l, 0, 1)), "hours": hours}
    components.html(WEATHER3D_HTML.replace("__DATA__", json.dumps(scene)), height=720)
    st.caption("Forecast hours follow the what-if sliders in the ⛈ Weather AI tab. The 3D scene needs a browser with WebGL (all modern phones and PCs).")