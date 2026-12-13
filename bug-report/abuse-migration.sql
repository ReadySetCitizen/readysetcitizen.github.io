-- Additive, safe to run again; existing reports are not modified.
CREATE TABLE IF NOT EXISTS bug_report_limits (
  report_id TEXT PRIMARY KEY,
  client_key TEXT NOT NULL,
  message_key TEXT NOT NULL,
  created_ms INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS bug_limits_client_time ON bug_report_limits(client_key, created_ms);
CREATE INDEX IF NOT EXISTS bug_limits_client_message_time ON bug_report_limits(client_key, message_key, created_ms);
CREATE INDEX IF NOT EXISTS bug_limits_time ON bug_report_limits(created_ms);
