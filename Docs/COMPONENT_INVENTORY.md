# Component Inventory — Rural Smart Drip AI

## Layout Components
| Component | Purpose | Notes |
|---|---|---|
| `AppShell` | Top header + sidebar + main content | Responsive |
| `Sidebar` | Navigation + farm quick settings | Collapsible on mobile |
| `Header` | App name, farm selector, profile, demo badge | Sticky |
| `PageHeader` | Page title + contextual actions | |
| `FooterNote` | Demo-mode / simulation disclaimer | Persistent |

## Data Display
| Component | Purpose | Notes |
|---|---|---|
| `MetricCard` | Label + value + status color | 3D card style |
| `StatRow` | Row of 3–5 metric cards | Responsive columns |
| `DataTable` | Tabular data with units | Sortable, CSV export |
| `StatusBadge` | Online/offline/warning/demo | Color + text |
| `AlertBanner` | Severity icon + message | info/warning/error/success |
| `EmptyState` | Friendly message + primary action | |
| `Gauge` | Plotly indicator per bed | 0–100% |
| `LineChart` | Moisture / weather trends | Plotly |
| `BarChart` | Water per bed / EC / battery | Plotly |
| `SurfaceChart` | 3D moisture surface | Plotly |
| `RadarChart` | Genomics trait scores | Plotly |
| `Heatmap` | Risk calendar | Plotly |
| `Rooftop3D` | 3D rooftop scene | Plotly Mesh3d |
| `WeatherScene3D` | Animated weather scene | Three.js via components.v1 |

## Inputs
| Component | Purpose | Notes |
|---|---|---|
| `TextField` | Text input with label | |
| `NumberField` | Numeric input with unit | min/max/step |
| `SliderInput` | Range slider | |
| `SelectField` | Dropdown | |
| `ToggleSwitch` | Boolean toggle | |
| `FileUpload` | CSV upload (genotype) | |
| `ChatInput` | AI question input | |

## Actions
| Component | Purpose | Notes |
|---|---|---|
| `PrimaryButton` | Main action | Accent pill |
| `SecondaryButton` | Secondary action | |
| `DangerButton` | Destructive action | |
| `DownloadButton` | CSV/PDF download | |
| `ValveToggle` | Per-bed valve on/off | Live mode sends HTTP |

## Domain Components
| Component | Purpose | Notes |
|---|---|---|
| `ZoneCard` | Plot summary + recommendation | |
| `RecommendationCard` | Action + reason + litres + run minutes | |
| `TankIndicator` | Tank level + warning | |
| `DeviceTable` | Sensor status table | |
| `AlertList` | Alerts with acknowledge | |
| `ChatBubble` | AI/user message | |
| `GenotypeSelector` | Per-bed genotype dropdown | |
| `FaultInjector` | Demo fault injection panel | Demo only |

## Feedback
| Component | Purpose | Notes |
|---|---|---|
| `LoadingSpinner` | "AI is thinking…" | |
| `Toast` | Brief success/error | |
| `InlineError` | Field-level validation | |
| `ConfirmDialog` | Destructive action confirm | |