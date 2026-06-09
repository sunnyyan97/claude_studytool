-- CCA-F Exam Simulator Database Schema
-- Source of truth for all tables. Run via scripts/init_db.py

-- ─────────────────────────────────────────
-- SESSIONS
-- One record per study session
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sessions (
    id              TEXT PRIMARY KEY,           -- UUID
    mode            TEXT NOT NULL,              -- 'adaptive' | 'domain_focus' | 'exam_sim'
    target_domain   INTEGER,                    -- NULL for adaptive/exam_sim
    started_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at        TIMESTAMP,
    total_questions INTEGER NOT NULL DEFAULT 0,
    correct_count   INTEGER NOT NULL DEFAULT 0,
    status          TEXT NOT NULL DEFAULT 'active'  -- 'active' | 'completed' | 'abandoned'
);

-- ─────────────────────────────────────────
-- QUESTIONS
-- Generated questions cached for reuse and review
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS questions (
    id              TEXT PRIMARY KEY,           -- UUID
    domain          INTEGER NOT NULL,           -- 1–5
    topic           TEXT NOT NULL,              -- e.g. 'minimal_footprint', 'PRECISE_framework'
    difficulty      TEXT NOT NULL DEFAULT 'medium', -- 'easy' | 'medium' | 'hard'
    scenario_text   TEXT NOT NULL,              -- The scenario paragraph
    choice_a        TEXT NOT NULL,
    choice_b        TEXT NOT NULL,
    choice_c        TEXT NOT NULL,
    choice_d        TEXT NOT NULL,
    correct_choice  TEXT NOT NULL,              -- 'A' | 'B' | 'C' | 'D'
    explanation     TEXT NOT NULL,              -- Why the correct answer is correct
    distractor_a    TEXT,                       -- Why A is wrong (if A is not correct)
    distractor_b    TEXT,                       -- Why B is wrong (if B is not correct)
    distractor_c    TEXT,                       -- Why C is wrong (if C is not correct)
    distractor_d    TEXT,                       -- Why D is wrong (if D is not correct)
    source          TEXT NOT NULL DEFAULT 'generated', -- 'generated' | 'seed'
    quality_flagged INTEGER NOT NULL DEFAULT 0, -- 1 if user flagged as low quality
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- ATTEMPTS
-- One record per question answered in a session
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS attempts (
    id              TEXT PRIMARY KEY,           -- UUID
    session_id      TEXT NOT NULL REFERENCES sessions(id),
    question_id     TEXT NOT NULL REFERENCES questions(id),
    domain          INTEGER NOT NULL,           -- Denormalized for fast domain queries
    topic           TEXT NOT NULL,              -- Denormalized for distractor pattern tracking
    user_choice     TEXT NOT NULL,              -- 'A' | 'B' | 'C' | 'D' | 'SKIP'
    correct_choice  TEXT NOT NULL,              -- Denormalized for fast grading queries
    is_correct      INTEGER NOT NULL,           -- 1 | 0
    time_taken_sec  REAL,                       -- Seconds from question display to submission
    attempted_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- DOMAIN PERFORMANCE
-- Aggregated per-domain stats, updated after each attempt
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS domain_performance (
    domain          INTEGER PRIMARY KEY,        -- 1–5
    domain_name     TEXT NOT NULL,
    total_attempts  INTEGER NOT NULL DEFAULT 0,
    correct_count   INTEGER NOT NULL DEFAULT 0,
    accuracy        REAL NOT NULL DEFAULT 0.0,  -- 0.0–1.0, updated on each attempt
    last_attempted  TIMESTAMP
);

-- ─────────────────────────────────────────
-- DISTRACTOR PATTERNS
-- Tracks which wrong choices the user repeatedly selects
-- Used by the adaptive engine to detect conceptual blind spots
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS distractor_patterns (
    domain          INTEGER NOT NULL,
    topic           TEXT NOT NULL,
    wrong_choice    TEXT NOT NULL,              -- Which distractor was chosen
    chosen_count    INTEGER NOT NULL DEFAULT 1,
    last_chosen     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (domain, topic, wrong_choice)   -- Composite PK enables upsert counting
);

-- ─────────────────────────────────────────
-- SEED: Initialize domain_performance rows
-- ─────────────────────────────────────────
INSERT OR IGNORE INTO domain_performance (domain, domain_name) VALUES
    (1, 'Agentic Architecture & Orchestration'),
    (2, 'Claude Code Configuration & Workflows'),
    (3, 'Prompt Engineering'),
    (4, 'Tool Design & MCP Integration'),
    (5, 'Context Management');
