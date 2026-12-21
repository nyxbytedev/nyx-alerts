-- Supabase schema for Nyx Alerts v0.2
-- Run this in Supabase SQL editor.

create table if not exists subscribers (
  telegram_id bigint primary key,
  username text,
  tier text not null default 'free' check (tier in ('free', 'premium')),
  created_at timestamptz not null default now()
);

create table if not exists subscriptions (
  id bigserial primary key,
  telegram_id bigint not null references subscribers(telegram_id) on delete cascade,
  source text not null,
  params jsonb not null default '{}'::jsonb,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (telegram_id, source)
);

create index if not exists subscriptions_source_active_idx
  on subscriptions (source, active);

create table if not exists alert_log (
  id bigserial primary key,
  source text not null,
  payload jsonb not null,
  sent_at timestamptz not null default now()
);

create index if not exists alert_log_source_sent_idx
  on alert_log (source, sent_at desc);
