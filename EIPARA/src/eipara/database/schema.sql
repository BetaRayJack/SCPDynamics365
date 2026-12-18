PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS levels (
    id TEXT PRIMARY KEY CHECK (length(trim(id)) > 0),
    name TEXT NOT NULL CHECK (length(trim(name)) > 0),
    description TEXT,
    difficulty TEXT,
    environmental_conditions TEXT,
    known_entities TEXT,
    known_resources TEXT,
    entry_conditions TEXT,
    exit_conditions TEXT,
    documentation_status TEXT NOT NULL
        CHECK (documentation_status IN ('incomplete', 'partial', 'documented')),
    verification_status TEXT NOT NULL
        CHECK (verification_status IN ('unverified', 'partially_verified', 'verified')),
    notes TEXT
);

CREATE TABLE IF NOT EXISTS document_sources (
    id TEXT PRIMARY KEY CHECK (length(trim(id)) > 0),
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    url TEXT NOT NULL CHECK (length(trim(url)) > 0),
    author TEXT,
    license TEXT,
    attribution TEXT,
    consulted_on TEXT,
    verification_status TEXT NOT NULL
        CHECK (verification_status IN ('unverified', 'partially_verified', 'verified'))
);

CREATE TABLE IF NOT EXISTS level_sources (
    level_id TEXT NOT NULL REFERENCES levels(id) ON DELETE CASCADE,
    source_id TEXT NOT NULL REFERENCES document_sources(id) ON DELETE RESTRICT,
    relationship TEXT NOT NULL DEFAULT 'reference',
    PRIMARY KEY (level_id, source_id)
);

CREATE INDEX IF NOT EXISTS idx_level_sources_source_id
    ON level_sources (source_id);

PRAGMA user_version = 1;
