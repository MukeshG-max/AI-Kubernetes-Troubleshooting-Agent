-- Investigation history table for AI Kubernetes Agent dashboard.
-- Run this in your InsForge SQL editor if the table does not exist yet.

CREATE TABLE IF NOT EXISTS investigations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id TEXT NOT NULL,
  timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  root_cause TEXT,
  namespace TEXT DEFAULT 'default',
  confidence INTEGER DEFAULT 0,
  status TEXT NOT NULL,
  explanation TEXT,
  fix TEXT,
  kubectl_command TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_investigations_user_id
  ON investigations (user_id);

CREATE INDEX IF NOT EXISTS idx_investigations_timestamp
  ON investigations (timestamp DESC);

-- Row-level security: users can only access their own investigations.
ALTER TABLE investigations ENABLE ROW LEVEL SECURITY;

CREATE POLICY investigations_select_own
  ON investigations FOR SELECT
  USING (user_id = auth.uid()::text);

CREATE POLICY investigations_insert_own
  ON investigations FOR INSERT
  WITH CHECK (user_id = auth.uid()::text);

CREATE POLICY investigations_update_own
  ON investigations FOR UPDATE
  USING (user_id = auth.uid()::text);
