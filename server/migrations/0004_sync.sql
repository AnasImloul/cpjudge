-- Each user's own files per problem (solutions, mytests). Content lives in R2 at users/<user_id>/blobs/<sha>,
-- addressed by its SHA-256 and never overwritten. sha NULL marks a deleted file.
CREATE TABLE user_files (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  path TEXT NOT NULL,
  sha TEXT,
  size INTEGER NOT NULL DEFAULT 0,
  updated_at INTEGER NOT NULL,
  PRIMARY KEY (user_id, slug, path)
);

-- Each user's progress per problem: the merged .status.json, with a revision for optimistic concurrency.
CREATE TABLE progress (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  data TEXT NOT NULL,
  rev INTEGER NOT NULL,
  updated_at INTEGER NOT NULL,
  PRIMARY KEY (user_id, slug)
);
