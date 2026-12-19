# Design System — Rural Smart Drip AI

## 1. Design Principles
- Simple enough for small farmers with low technical literacy.
- Trustworthy, clean, modern AgriTech SaaS aesthetic.
- Every measurement shows its unit.
- Every status has supporting text.
- Simulated data must never look like real sensor data.
- Accessible (WCAG 2.2 AA).

## 2. Color Palette
| Token | Hex | Usage |
|---|---|---|
| `--bg-primary` | `#08161a` | App background |
| `--bg-secondary` | `#0b1f24` | Sidebar / panels |
| `--bg-card` | `#12323a` | Card surfaces |
| `--border` | `#1d4650` | Borders, dividers |
| `--accent` | `#3fd0e0` | Primary actions, water, highlights |
| `--accent-soft` | `rgba(63,208,224,.16)` | Card gradient tint |
| `--success` | `#9be564` | Good moisture, healthy, delivered |
| `--warning` | `#ffc857` | Low moisture, caution |
| `--danger` | `#ff6b6b` | Critical alerts, dry, dropped |
| `--text-primary` | `#e8f4f2` | Main text |
| `--text-muted` | `#607060` / `opacity:.75` | Secondary text |
| `--soil` | `#6b4a2f` | Soil beds |
| `--plant` | `#4caf50` | Plant markers |
| `--rain` | `#3a7bd5` | Rain bars |
| `--heat` | `#ff9a2e` | Heat alerts |
| `--frost` | `#bfd9ea` | Frost alerts |

### Moisture color scale
- `< 35%` → `#ff6b6b` (danger)
- `35–49%` → `#ffc857` (warning)
- `50–74%` → `#9be564` (good)
- `≥ 75%` → `#3fd0e0` (wet)

## 3. Typography
- Font family: `'Bricolage Grotesque', sans-serif` (Google Fonts), fallback `system-ui, sans-serif`.
- Scale:
  - Hero: `2.6rem`, weight 800, letter-spacing `-1px`
  - H1: `2rem`, weight 800
  - H2: `1.5rem`, weight 700
  - H3: `1.2rem`, weight 600
  - Body: `1rem`, weight 400
  - Small / caption: `0.9rem`, muted
  - Metric value: `2.1rem`, weight 800
  - Metric label: `0.9rem`, opacity `0.8`

## 4. Spacing & Layout
- Base spacing unit: `4px`.
- Card padding: `16px 18px`.
- Grid gap: `16px`.
- Page padding: `1.4rem` top/bottom, `2rem` bottom.
- Max content width: full width (`layout="wide"`).
- Border radius: `18px` cards, `12px` metric tiles, `999px` pills/buttons.
- Shadows: `14px 18px 30px rgba(0,0,0,.45)` for 3D cards; `0 26px 40px rgba(63,208,224,.25)` on hover.
- 3D card effect: `perspective: 900px`, `rotateX(6deg) rotateY(-6deg)`, `translateZ(14px)` on hover.

## 5. Components

### Buttons
- Primary: accent background `#3fd0e0`, dark text `#052026`, pill radius.
- Secondary: `#12323a` background, border `#1d4650`.
- Disabled: opacity `0.4`, no pointer.
- Danger: `#ff6b6b` background.

### Inputs & Selects
- Background `#0b1f24`, border `#1d4650`, text `#e8f4f2`.
- Focus ring: `2px solid #3fd0e0`.
- Labels always visible above the input.
- Units shown in label or suffix (e.g., `Area (m²)`, `Tank (L)`).

### Cards (metric tiles)
- Background gradient `linear-gradient(145deg, rgba(63,208,224,.16), rgba(18,50,58,.55))`.
- Border `1px solid rgba(63,208,224,.35)`.
- Label (small, muted) + value (large, colored by status).

### Badges
- `online` → green pill `#9be564`.
- `offline` → red pill `#ff6b6b`.
- `warning` → yellow pill `#ffc857`.
- `demo` → muted pill with text "DEMO".

### Tables
- Header: `#12323a`, bold.
- Row hover: `rgba(63,208,224,.08)`.
- Numbers right-aligned; units in column header.

### Tabs
- Active tab: accent underline, bold text.
- Inactive: muted text.

### Dialogs / Expanders
- Background `#0b1f24`, border `#1d4650`, radius `12px`.

### Charts (Plotly)
- Transparent paper background.
- Plot background `rgba(18,50,58,.5)`.
- Font color `#e8f4f2`.
- Consistent palette: accent, success, warning, danger, rain, heat.

## 6. States

### Loading
- Spinner text: "AI is thinking…", "Fetching weather…".
- Skeleton placeholder for cards on first load.

### Empty
- Friendly message + primary action button (e.g., "No plots yet. Add your first plot.").

### Error
- Inline red banner with actionable text (e.g., "Device not reachable. Check Wi-Fi and URL.").
- Never expose raw stack traces.

### Success
- Green banner, auto-dismiss after 4s.

### Offline / Demo
- Persistent top banner: "DEMO MODE — readings are simulated."
- Offline weather fallback labeled "demo weather".

## 7. Responsive Behavior
- Desktop (`≥ 1024px`): sidebar + wide content, 4–5 metric columns.
- Tablet (`768–1023px`): collapsible sidebar, 2–3 metric columns.
- Mobile (`< 768px`): stacked layout, 1–2 metric columns, tabs scroll horizontally, 3D scene height reduced to 420px.
- Touch targets ≥ 44×44px.

## 8. Accessibility (WCAG 2.2 AA)
- Contrast ratio ≥ 4.5:1 for body text, ≥ 3:1 for large text.
- All inputs have visible labels (not placeholder-only).
- Keyboard navigation for all controls.
- Focus indicators visible.
- Color is never the only indicator (pair with text/icon).
- `prefers-reduced-motion` disables 3D card transforms and animations.
- Alt text / hover labels for charts and 3D elements.

## 9. Reusable Component Standards
- One metric card component used everywhere.
- One table component with consistent columns/units.
- One alert banner component with severity icon + text.
- One chart wrapper with consistent layout and font.
- One form field wrapper with label + unit + validation message.