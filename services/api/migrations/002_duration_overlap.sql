-- Phase 5B. Apply only to synthetic local development database.
-- PostgreSQL exclusion constraint protects against overlapping intervals,
-- including writes that do not use the advisory-lock application code.
CREATE EXTENSION IF NOT EXISTS btree_gist;
ALTER TABLE bookings
  ADD CONSTRAINT bookings_positive_interval CHECK (ends_at > starts_at);
ALTER TABLE bookings
  ADD CONSTRAINT bookings_provider_no_overlap
  EXCLUDE USING gist (
    provider_id WITH =,
    tstzrange(starts_at, ends_at, '[)') WITH &&
  ) WHERE (status = 'confirmed');
