# Responsive Layout Spec — Rural Smart Drip AI

## Breakpoints
| Name | Width | Layout |
|---|---|---|
| Mobile | `< 768px` | Single column, stacked, collapsible sidebar |
| Tablet | `768–1023px` | Two columns, collapsible sidebar |
| Desktop | `≥ 1024px` | Sidebar + wide content, 4–5 columns |

## Global Rules
- Min touch target: `44×44px`.
- Horizontal scroll only for wide tables; never for page body.
- Font sizes scale down slightly on mobile (hero `2rem`, H1 `1.6rem`).
- Charts resize to container width (`width="stretch"`).
- 3D scene height: `720px` desktop, `520px` tablet, `420px` mobile.
- Sidebar: expanded on desktop, collapsed on mobile (hamburger).

## Per-Screen Layout

### Dashboard
- Desktop: 5 metric cards in one row; table full width; charts side by side.
- Tablet: 3 metric cards per row; charts stacked.
- Mobile: 2 metric cards per row; table horizontal scroll; charts stacked.

### Plots
- Desktop: expanders in single column; form side panel.
- Mobile: expanders full width; form below list.

### Sensors
- Desktop: device table full width; alerts + charts in 2 columns.
- Mobile: table horizontal scroll; charts stacked.

### Analytics
- Desktop: 2 charts per row.
- Mobile: 1 chart per row; 3D surface height 300px.

### AI Assistant
- Desktop: chat column + context sidebar.
- Mobile: chat full width; context hidden behind toggle.

### Weather 3D
- Desktop: 720px tall.
- Mobile: 420px tall; overlay cards hidden below 640px.

### Settings
- Desktop: two-column form.
- Mobile: single-column form.

## Accessibility on Mobile
- Labels remain visible (not placeholder-only).
- Focus order follows visual order.
- Tap targets spaced ≥ 8px apart.
- Color contrast unchanged across breakpoints.