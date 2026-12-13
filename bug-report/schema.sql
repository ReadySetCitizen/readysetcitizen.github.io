CREATE TABLE IF NOT EXISTS bug_reports (
  id TEXT PRIMARY KEY,
  created_at TEXT NOT NULL,
  section TEXT NOT NULL,
  message TEXT NOT NULL CHECK(length(message) BETWEEN 3 AND 2000),
  status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','reviewed','fixed','dismissed'))
);
