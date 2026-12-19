-- Seed demo data for a user.
-- Replace :user_id with a real auth.users.id after creating a test account.

-- Example:
-- insert into profiles (id, full_name) values (':user_id', 'Demo Farmer');

insert into farms (id, owner_id, name, location_name, latitude, longitude, size_m2)
values ('11111111-1111-1111-1111-111111111111',
        ':user_id', 'Demo Rooftop Farm', 'Rawalpindi', 33.60, 73.05, 40);

insert into farm_members (farm_id, user_id, role)
values ('11111111-1111-1111-1111-111111111111', ':user_id', 'owner');

insert into plots (id, farm_id, name, area_m2, soil_type)
values
 ('22222222-2222-2222-2222-222222222221', '11111111-1111-1111-1111-111111111111', 'Tomato bed', 10, 'loam'),
 ('22222222-2222-2222-2222-222222222222', '11111111-1111-1111-1111-111111111111', 'Spinach bed', 6, 'loam'),
 ('22222222-2222-2222-2222-222222222223', '11111111-1111-1111-1111-111111111111', 'Chilli bed', 8, 'loam');

insert into crop_cycles (plot_id, crop_name, planting_date, is_current)
values
 ('22222222-2222-2222-2222-222222222221', 'Tomato', current_date - 20, true),
 ('22222222-2222-2222-2222-222222222222', 'Spinach', current_date - 10, true),
 ('22222222-2222-2222-2222-222222222223', 'Chilli', current_date - 15, true);

insert into sensor_devices (plot_id, device_uid, name, device_type, status, last_seen_at)
values
 ('22222222-2222-2222-2222-222222222221', 'ESP32-DEMO-1', 'Demo sensor 1', 'simulated', 'online', now()),
 ('22222222-2222-2222-2222-222222222222', 'ESP32-DEMO-2', 'Demo sensor 2', 'simulated', 'online', now());

insert into sensor_readings (plot_id, reading_type, value, unit, source, observed_at)
values
 ('22222222-2222-2222-2222-222222222221', 'soil_moisture', 28, '%', 'simulated', now() - interval '10 min'),
 ('22222222-2222-2222-2222-222222222222', 'soil_moisture', 52, '%', 'simulated', now() - interval '10 min'),
 ('22222222-2222-2222-2222-222222222223', 'soil_moisture', 38, '%', 'simulated', now() - interval '10 min');

insert into weather_observations (farm_id, observed_at, temperature_c, humidity_pct, rain_mm, rain_probability_pct, et0_mm, source)
values ('11111111-1111-1111-1111-111111111111', now(), 32, 45, 0, 20, 5.5, 'demo');

insert into alerts (farm_id, plot_id, severity, code, message)
values ('11111111-1111-1111-1111-111111111111',
        '22222222-2222-2222-2222-222222222221',
        'medium', 'low_battery', 'Demo alert: sensor battery below 20%');