-- 'private': only admins see and import the problem; 'shared': everyone on the allowlist.
ALTER TABLE problems ADD COLUMN visibility TEXT NOT NULL DEFAULT 'private';
