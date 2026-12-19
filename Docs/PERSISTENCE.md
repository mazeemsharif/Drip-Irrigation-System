# Persistence Layer — Rural Smart Drip AI

## Dual Persistence Strategy
1. **Local JSON (`farm_data.json`)** — always works offline, survives browser refresh, no setup needed.
2. **Supabase (PostgreSQL)** — cloud sync when `SUPABASE_URL` and `SUPABASE_ANON_KEY` / `SUPABASE_SERVICE_ROLE_KEY` are set.

## Files
- `backend/persistence.py`
  - `load_local()` — loads `farm_data.json` or returns default state
  - `save_local(state)` — writes JSON
  - `sync_supabase(state)` — POSTs snapshot to Supabase table `farm_state_snapshots`
  - `save_state(state)` — local save + cloud sync
  - `append_irrigation_event(state, plot_name, litres, source)` — logs irrigation persistently

## Supabase Snapshot Table (optional)
```sql
create table if not exists farm_state_snapshots (
  id uuid primary key default gen_random_uuid(),
  farm_id text not null,
  farm_name text,
  state_json jsonb not null,
  updated_at timestamptz default now()
);