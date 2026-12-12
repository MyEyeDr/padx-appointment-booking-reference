-- Synthetic PADX reference only. Do not apply to production systems.
CREATE TABLE IF NOT EXISTS bookings (
  id UUID PRIMARY KEY,
  patient_id TEXT NOT NULL,
  provider_id TEXT NOT NULL,
  practice_id TEXT NOT NULL,
  starts_at TIMESTAMPTZ NOT NULL,
  ends_at TIMESTAMPTZ NOT NULL,
  request_key TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL CHECK (status IN ('confirmed')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT valid_interval CHECK (ends_at > starts_at)
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_booking_provider_slot
  ON bookings (provider_id, starts_at) WHERE status = 'confirmed';
