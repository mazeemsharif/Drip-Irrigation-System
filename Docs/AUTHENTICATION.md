# Authentication & Roles — Rural Smart Drip AI

## Roles
- **owner** — full access; can create/delete farm, invite/remove members
- **member** — can view and edit plots, log irrigation, use AI
- **viewer** — read-only access

## Implementation
- `backend/auth_service.py` provides:
  - `sign_up(email, password, full_name, role)`
  - `sign_in(email, password)`
  - `can_edit(role)`, `can_manage_members(role)`, `can_view(role)`
- Passwords stored hashed (SHA-256) in `users_db.json` for local demo.
- In production (Supabase), use `auth.users` + `profiles` + `farm_members` tables (Phase 3 schema) with Row-Level Security.

## Production Migration Path
1. Replace `sign_up`/`sign_in` with Supabase Auth (`supabase.auth.sign_up` / `sign_in_with_password`).
2. Store user profile row in `profiles` on signup.
3. Insert `farm_members` row with role when a farm is created or invitation accepted.
4. Keep `can_edit` / `can_manage_members` / `can_view` as the app-side permission checks.
5. RLS policies in `db/migrations/001_initial_schema.sql` enforce multi-tenant isolation at the database level.