
-- Enable UUID extension
create extension if not exists "pgcrypto";

-- Helper: updated_at trigger
create or replace function set_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

-- 1. profiles
create table if not exists profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text,
  phone text,
  language text default 'en',
  units text default 'metric',
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);
create trigger trg_profiles_updated before update on profiles
for each row execute function set_updated_at();

-- 2. farms
create table if not exists farms (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references profiles(id) on delete cascade,
  name text not null,
  location_name text,
  latitude numeric(9,6),
  longitude numeric(9,6),
  size_m2 numeric(10,2),
  notes text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);
create trigger trg_farms_updated before update on farms
for each row execute function set_updated_at();
create index if not exists idx_farms_owner on farms(owner_id);

-- 3. farm_members
create table if not exists farm_members (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id) on delete cascade,
  user_id uuid not null references profiles(id) on delete cascade,
  role text not null check (role in ('owner','member','viewer')),
  invited_by uuid references profiles(id),
  created_at timestamptz default now(),
  unique(farm_id, user_id)
);
create index if not exists idx_farm_members_user on farm_members(user_id);

-- 4. plots
create table if not exists plots (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id) on delete cascade,
  name text not null,
  area_m2 numeric(6,2) not null check (area_m2 between 1 and 500),
  soil_type text,
  irrigation_method text default 'drip',
  is_active boolean default true,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);
create trigger trg_plots_updated before update on plots
for each row execute function set_updated_at();
create index if not exists idx_plots_farm on plots(farm_id);

-- 5. crop_cycles
create table if not exists crop_cycles (
  id uuid primary key default gen_random_uuid(),
  plot_id uuid not null references plots(id) on delete cascade,
  crop_name text not null,
  planting_date date,
  expected_harvest_date date,
  is_current boolean default true,
  created_at timestamptz default now()
);
create index if not exists idx_crop_cycles_plot on crop_cycles(plot_id);

-- 6. sensor_devices
create table if not exists sensor_devices (
  id uuid primary key default gen_random_uuid(),
  plot_id uuid not null references plots(id) on delete cascade,
  device_uid text unique not null,
  name text,
  device_type text check (device_type in ('esp32','manual','simulated')),
  status text default 'offline',
  last_seen_at timestamptz,
  calibration jsonb,
  created_at timestamptz default now()
);
create index if not exists idx_sensor_devices_plot on sensor_devices(plot_id);

-- 7. sensor_readings
create table if not exists sensor_readings (
  id uuid primary key default gen_random_uuid(),
  device_id uuid references sensor_devices(id) on delete set null,
  plot_id uuid not null references plots(id) on delete cascade,
  reading_type text not null check (reading_type in
    ('soil_moisture','temperature','ec','ph','battery','rssi','flow')),
  value numeric(10,3) not null,
  unit text not null,
  source text not null check (source in ('manual','simulated','device')),
  observed_at timestamptz not null,
  received_at timestamptz default now()
);
create index if not exists idx_sensor_readings_plot_time
  on sensor_readings(plot_id, reading_type, observed_at);

-- 8. weather_observations
create table if not exists weather_observations (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id) on delete cascade,
  observed_at timestamptz not null,
  temperature_c numeric(5,2),
  humidity_pct numeric(5,2),
  rain_mm numeric(6,2),
  rain_probability_pct numeric(5,2),
  wind_kmh numeric(5,2),
  et0_mm numeric(5,2),
  source text not null default 'open-meteo',
  raw jsonb,
  created_at timestamptz default now()
);
create index if not exists idx_weather_farm_time
  on weather_observations(farm_id, observed_at);

-- 9. irrigation_recommendations
create table if not exists irrigation_recommendations (
  id uuid primary key default gen_random_uuid(),
  plot_id uuid not null references plots(id) on delete cascade,
  action text not null check (action in
    ('water_now','light_watering','wait','skip','refill_tank')),
  reason text,
  litres numeric(8,2),
  run_minutes numeric(6,2),
  rule_engine_version text default 'v1',
  status text default 'proposed' check (status in ('proposed','accepted','dismissed')),
  created_at timestamptz default now()
);
create index if not exists idx_recs_plot_time
  on irrigation_recommendations(plot_id, created_at);

-- 10. irrigation_events
create table if not exists irrigation_events (
  id uuid primary key default gen_random_uuid(),
  plot_id uuid not null references plots(id) on delete cascade,
  recommendation_id uuid references irrigation_recommendations(id) on delete set null,
  litres numeric(8,2) not null,
  duration_minutes numeric(6,2),
  method text default 'drip',
  source text not null check (source in ('manual','simulated','device')),
  is_estimated boolean default true,
  started_at timestamptz,
  ended_at timestamptz,
  idempotency_key text unique,
  created_at timestamptz default now()
);
create index if not exists idx_irrigation_events_plot_time
  on irrigation_events(plot_id, started_at);

-- 11. alerts
create table if not exists alerts (
  id uuid primary key default gen_random_uuid(),
  farm_id uuid not null references farms(id) on delete cascade,
  plot_id uuid references plots(id) on delete set null,
  device_id uuid references sensor_devices(id) on delete set null,
  severity text not null check (severity in ('critical','high','medium','low')),
  code text not null,
  message text not null,
  acknowledged_at timestamptz,
  acknowledged_by uuid references profiles(id) on delete set null,
  created_at timestamptz default now()
);
create index if not exists idx_alerts_farm_time on alerts(farm_id, created_at);

-- 12. ai_conversations
create table if not exists ai_conversations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references profiles(id) on delete cascade,
  farm_id uuid references farms(id) on delete set null,
  title text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);
create trigger trg_ai_conv_updated before update on ai_conversations
for each row execute function set_updated_at();

-- 13. ai_messages
create table if not exists ai_messages (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references ai_conversations(id) on delete cascade,
  role text not null check (role in ('user','assistant','system')),
  content text not null,
  tokens integer,
  created_at timestamptz default now()
);
create index if not exists idx_ai_messages_conv on ai_messages(conversation_id, created_at);

-- 14. audit_logs
create table if not exists audit_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references profiles(id) on delete set null,
  farm_id uuid references farms(id) on delete set null,
  action text not null,
  entity_type text,
  entity_id uuid,
  metadata jsonb,
  created_at timestamptz default now()
);
create index if not exists idx_audit_logs_farm_time on audit_logs(farm_id, created_at);

-- Helper: is_farm_member
create or replace function is_farm_member(f_id uuid)
returns boolean as $$
  select exists (
    select 1 from farm_members fm
    where fm.farm_id = f_id and fm.user_id = auth.uid()
  );
$$ language sql security definer;

-- Enable RLS
alter table profiles enable row level security;
alter table farms enable row level security;
alter table farm_members enable row level security;
alter table plots enable row level security;
alter table crop_cycles enable row level security;
alter table sensor_devices enable row level security;
alter table sensor_readings enable row level security;
alter table weather_observations enable row level security;
alter table irrigation_recommendations enable row level security;
alter table irrigation_events enable row level security;
alter table alerts enable row level security;
alter table ai_conversations enable row level security;
alter table ai_messages enable row level security;
alter table audit_logs enable row level security;

-- Policies: profiles (own row)
create policy profiles_self on profiles
  for all using (id = auth.uid()) with check (id = auth.uid());

-- Policies: farms (owner or member)
create policy farms_member on farms
  for all using (is_farm_member(id) or owner_id = auth.uid())
  with check (owner_id = auth.uid());

-- Policies: farm_members (visible to farm members; owner can insert/delete)
create policy farm_members_read on farm_members
  for select using (is_farm_member(farm_id));
create policy farm_members_owner_write on farm_members
  for insert with check (
    exists (select 1 from farms f where f.id = farm_id and f.owner_id = auth.uid())
  );
create policy farm_members_owner_delete on farm_members
  for delete using (
    exists (select 1 from farms f where f.id = farm_id and f.owner_id = auth.uid())
  );

-- Policies: plots (farm members)
create policy plots_member on plots
  for all using (is_farm_member(farm_id))
  with check (is_farm_member(farm_id));

-- Policies: crop_cycles (via plot → farm)
create policy crop_cycles_member on crop_cycles
  for all using (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ))
  with check (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ));

-- Policies: sensor_devices (via plot → farm)
create policy sensor_devices_member on sensor_devices
  for all using (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ))
  with check (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ));

-- Policies: sensor_readings (via plot → farm)
create policy sensor_readings_member on sensor_readings
  for all using (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ))
  with check (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ));

-- Policies: weather_observations (farm members)
create policy weather_member on weather_observations
  for all using (is_farm_member(farm_id))
  with check (is_farm_member(farm_id));

-- Policies: irrigation_recommendations (via plot → farm)
create policy recs_member on irrigation_recommendations
  for all using (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ))
  with check (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ));

-- Policies: irrigation_events (via plot → farm)
create policy events_member on irrigation_events
  for all using (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ))
  with check (exists (
    select 1 from plots p where p.id = plot_id and is_farm_member(p.farm_id)
  ));

-- Policies: alerts (farm members)
create policy alerts_member on alerts
  for all using (is_farm_member(farm_id))
  with check (is_farm_member(farm_id));

-- Policies: ai_conversations (owner)
create policy ai_conv_owner on ai_conversations
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- Policies: ai_messages (via conversation owner)
create policy ai_msg_owner on ai_messages
  for all using (exists (
    select 1 from ai_conversations c where c.id = conversation_id and c.user_id = auth.uid()
  ))
  with check (exists (
    select 1 from ai_conversations c where c.id = conversation_id and c.user_id = auth.uid()
  ));

-- Policies: audit_logs (read own farm logs; insert by authenticated)
create policy audit_read on audit_logs
  for select using (farm_id is null and user_id = auth.uid() or is_farm_member(farm_id));
create policy audit_insert on audit_logs
  for insert with check (auth.uid() is not null);