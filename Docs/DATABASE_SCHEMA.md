# Database Schema — Rural Smart Drip AI

## Stack
- PostgreSQL 15+ (Supabase)
- UUID primary keys
- UTC timestamps (`timestamptz`)
- Row-Level Security (RLS) enabled on all tenant tables

## ER Diagram

```mermaid
erDiagram
    profiles ||--o{ farms : owns
    profiles ||--o{ farm_members : joins
    farms ||--o{ farm_members : has
    farms ||--o{ plots : contains
    plots ||--o{ crop_cycles : grows
    plots ||--o{ sensor_devices : has
    sensor_devices ||--o{ sensor_readings : emits
    plots ||--o{ irrigation_recommendations : receives
    plots ||--o{ irrigation_events : logs
    farms ||--o{ weather_observations : records
    farms ||--o{ alerts : raises
    profiles ||--o{ ai_conversations : starts
    ai_conversations ||--o{ ai_messages : contains
    profiles ||--o{ audit_logs : triggers