PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS contacts (
 id INTEGER PRIMARY KEY AUTOINCREMENT, business_name TEXT NOT NULL, category TEXT, city TEXT NOT NULL, suburb TEXT, country TEXT, phone TEXT, email TEXT, website_url TEXT,
 website_status TEXT NOT NULL DEFAULT 'unknown' CHECK(website_status IN ('none','broken','outdated','facebook_only','ok','unknown')),
 source_url TEXT, google_maps_url TEXT, rating REAL, review_count INTEGER, score INTEGER CHECK(score IS NULL OR score BETWEEN 0 AND 100), pitch_angle TEXT, notes TEXT, lead_ref TEXT,
 status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','qualified','rejected','do_not_contact')),
 consent TEXT NOT NULL DEFAULT 'N' CHECK(consent IN ('Y','N','unknown')), dnc_status TEXT NOT NULL DEFAULT 'unknown' CHECK(dnc_status IN ('unknown','clear','listed')),
 outreach_allowed INTEGER NOT NULL DEFAULT 0 CHECK(outreach_allowed IN (0,1)), created_at TEXT NOT NULL, updated_at TEXT NOT NULL, found_by_agent TEXT,
 normalized_name TEXT NOT NULL, normalized_phone TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS contacts_name_city_uq ON contacts(normalized_name, lower(city));
CREATE UNIQUE INDEX IF NOT EXISTS contacts_phone_uq ON contacts(normalized_phone) WHERE normalized_phone IS NOT NULL AND normalized_phone != '';
CREATE TABLE IF NOT EXISTS ideas (
 id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL CHECK(kind IN ('trend','search_term','rival','community_signal','content_idea','question')),
 title TEXT NOT NULL, summary TEXT, source_url TEXT, evidence TEXT, tags TEXT, city TEXT, score INTEGER, status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','used','dropped')),
 created_at TEXT NOT NULL, found_by_agent TEXT, normalized_title TEXT NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS ideas_kind_title_uq ON ideas(kind, normalized_title);
CREATE TABLE IF NOT EXISTS posts (
 id INTEGER PRIMARY KEY AUTOINCREMENT, platform TEXT, draft_text TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'draft', planned_slot TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS approvals (
 id INTEGER PRIMARY KEY AUTOINCREMENT, department TEXT NOT NULL, agent TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('lead_batch','email_draft','post_draft','reply_draft','page_draft','manual_task','question','escalation')),
 title TEXT NOT NULL, body TEXT NOT NULL, needs_source INTEGER NOT NULL DEFAULT 0 CHECK(needs_source IN (0,1)), source_url TEXT,
 status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected','edited','done')), reason TEXT, created_at TEXT NOT NULL, decided_at TEXT);
CREATE TABLE IF NOT EXISTS audit_log (
 id INTEGER PRIMARY KEY AUTOINCREMENT, agent TEXT NOT NULL, action TEXT NOT NULL, table_name TEXT NOT NULL, row_id INTEGER, timestamp TEXT NOT NULL);
