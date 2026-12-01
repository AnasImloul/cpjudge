CREATE TABLE problems (
  slug TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  difficulty TEXT NOT NULL,
  checker TEXT NOT NULL,
  time_limit REAL NOT NULL,
  version INTEGER NOT NULL,
  published_at INTEGER NOT NULL,
  published_by INTEGER NOT NULL REFERENCES users(id)
);

-- One row per hidden test and version. `hash` is the SHA-256 of the normalized expected output,
-- NULL for float checkers (compared against the stored output instead).
CREATE TABLE tests (
  slug TEXT NOT NULL,
  version INTEGER NOT NULL,
  grp TEXT NOT NULL,
  name TEXT NOT NULL,
  hash TEXT,
  PRIMARY KEY (slug, version, grp, name)
);

CREATE TABLE submissions (
  id TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  version INTEGER NOT NULL,
  kind TEXT NOT NULL,
  lang TEXT NOT NULL,
  passed TEXT NOT NULL DEFAULT '',
  verdict TEXT,
  created_at INTEGER NOT NULL
);

CREATE INDEX submissions_user ON submissions(user_id, slug);

CREATE TABLE solves (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  lang TEXT NOT NULL,
  solved_at INTEGER NOT NULL,
  PRIMARY KEY (user_id, slug)
);
