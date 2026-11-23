-- CampusProof AI: database schema (MySQL 8). Spec §7 plus the v1.1 additions.
-- Loaded by tools/setup_db.py. Run order: this file, then every sql/seed_*.sql.
--
-- House rules enforced here:
--   * Every piece of data says where it came from (data_origin) and links to a source.
--   * No usernames, handles, phone numbers or emails are stored anywhere.
--   * Money is stored in rupees per year. Academic years are text like '2023-24'.
--
-- data_origin values (spec §5.2):
--   OFFICIAL     institution's NIRF submission
--   INSTITUTION  college's own website, ads, fee page, placement report
--   REDDIT_API   collected through Reddit's official API
--   YOUTUBE_API  collected through the YouTube Data API
--   SURVEY       our Google Form, with consent
--   COMMONS      licensed Wikimedia Commons photo
--   USER         a claim typed by the person using the app
--   SAMPLE       made up for the demo, always shown with a "Sample" tag


-- 1. Colleges --------------------------------------------------------------
CREATE TABLE colleges (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    slug         VARCHAR(80)  NOT NULL UNIQUE,          -- used in URLs: /college/gla-university
    name         VARCHAR(200) NOT NULL,
    city         VARCHAR(100) NOT NULL,
    state        VARCHAR(100) NOT NULL,
    type         ENUM('PRIVATE', 'GOVERNMENT') NOT NULL,
    website_url  VARCHAR(500),
    is_featured  BOOLEAN NOT NULL DEFAULT FALSE,        -- shown on the Home page
    is_host      BOOLEAN NOT NULL DEFAULT FALSE,        -- SRHU: in the database, never featured
    data_as_of   DATE,                                  -- shown as "Last checked"
    data_origin  ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NOT NULL
);

-- 2. Programs offered by each college (start with B.Tech) -------------------
CREATE TABLE programs (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    college_id      INT NOT NULL,
    name            VARCHAR(100) NOT NULL,              -- 'B.Tech'
    level           ENUM('UG', 'PG') NOT NULL,
    duration_years  TINYINT NOT NULL,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE
);

-- 3. Sources: the Source Registry (kinds of source) and the actual documents --
CREATE TABLE sources (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    college_id   INT NULL,                              -- NULL for registry rows
    is_registry  BOOLEAN NOT NULL DEFAULT FALSE,        -- TRUE = describes a kind of source
    name         VARCHAR(300) NOT NULL,
    type         ENUM('OFFICIAL_SUBMISSION','INSTITUTION_PUBLISHED','CLAIM_SOURCE','STUDENT_VOICE',
                      'SURVEY','PHOTO','DISCUSSION','OFFICIAL_CONTEXT') NOT NULL,
    status       ENUM('PERMITTED','LIVE_ONLY','LINK_ONLY') NOT NULL,
    url          VARCHAR(1000),
    captured_at  DATE,
    notes        TEXT,
    data_origin  ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NULL,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE,
    -- Only registry rows may leave data_origin empty.
    CONSTRAINT sources_origin_required CHECK (is_registry OR data_origin IS NOT NULL)
);

-- 4. Official / institution numbers (one row per figure) --------------------
-- Example: PLACEMENT_RATE 52.82 PERCENT, numerator 412, denominator 780,
--          denominator_label 'graduating in minimum time', academic_year '2023-24'.
CREATE TABLE metrics (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    college_id         INT NOT NULL,
    program_id         INT NULL,
    metric             ENUM('MEDIAN_SALARY','AVERAGE_SALARY','HIGHEST_SALARY','PLACEMENT_RATE',
                            'STUDENTS_PLACED','STUDENTS_GRADUATING','HIGHER_STUDIES','RECRUITERS_COUNT') NOT NULL,
    value              DECIMAL(14,2) NOT NULL,
    unit               ENUM('INR_PER_YEAR','PERCENT','COUNT') NOT NULL,
    academic_year      VARCHAR(7) NOT NULL,             -- '2023-24'
    numerator          INT NULL,
    denominator        INT NULL,
    denominator_label  VARCHAR(120) NULL,
    source_id          INT NOT NULL,
    data_origin        ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NOT NULL,
    notes              TEXT,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE,
    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE,
    FOREIGN KEY (source_id)  REFERENCES sources(id)
);

-- 5. Fees --------------------------------------------------------------------
CREATE TABLE fees (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    college_id       INT NOT NULL,
    program_id       INT NULL,
    annual_tuition   DECIMAL(12,2) NOT NULL,            -- rupees per year
    other_fees_note  TEXT,
    academic_year    VARCHAR(7) NOT NULL,
    source_id        INT NOT NULL,
    data_origin      ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NOT NULL,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE,
    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE,
    FOREIGN KEY (source_id)  REFERENCES sources(id)
);

-- 6. Claims to check (captured from college pages, or typed by a user) -------
CREATE TABLE claims (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    college_id          INT NULL,
    program_id          INT NULL,
    raw_text            TEXT NOT NULL,
    metric              ENUM('HIGHEST_SALARY','MEDIAN_SALARY','AVERAGE_SALARY','PLACEMENT_RATE',
                             'STUDENTS_PLACED','RECRUITERS_COUNT','FEES','OTHER') NOT NULL,
    value               DECIMAL(14,2) NULL,
    unit                ENUM('INR_PER_YEAR','PERCENT','COUNT') NULL,
    year_hint           VARCHAR(7) NULL,
    denominator_stated  ENUM('PLACED_REGISTERED','PLACED_ELIGIBLE','NONE') NOT NULL DEFAULT 'NONE',
    origin              ENUM('CAPTURED','USER_TYPED') NOT NULL,
    source_id           INT NULL,                       -- required for CAPTURED claims
    captured_at         DATETIME NULL,
    data_origin         ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NOT NULL,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE,
    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE,
    FOREIGN KEY (source_id)  REFERENCES sources(id)
);

-- 7. Results of checking a claim (rules decide, see app/claims.py) -----------
CREATE TABLE claim_checks (
    id                         INT AUTO_INCREMENT PRIMARY KEY,
    claim_id                   INT NOT NULL,
    verdict                    ENUM('SUPPORTED','PARTLY_SUPPORTED','CONFLICTING','UNVERIFIED') NOT NULL,
    confidence                 ENUM('HIGH','MEDIUM','LOW') NULL,   -- NULL when UNVERIFIED
    reasons_json               JSON NOT NULL,                      -- ["Official source", "Same year"]
    evidence_metric_ids_json   JSON NOT NULL,
    summary_text               TEXT,
    rule_version               VARCHAR(20) NOT NULL,
    created_at                 DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (claim_id) REFERENCES claims(id) ON DELETE CASCADE
);

-- 8. Student voice: one row per post / comment / form answer -----------------
CREATE TABLE voice_items (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    college_id        INT NOT NULL,
    platform          ENUM('REDDIT','YOUTUBE','FORM','SAMPLE') NOT NULL,
    url               VARCHAR(1000) NULL,
    excerpt           TEXT NOT NULL,                    -- short, cleaned, no usernames
    posted_at         DATE NULL,
    collected_at      DATETIME NOT NULL,                -- used by tools/purge.py
    topics_json       JSON NULL,
    stance_json       JSON NULL,
    specificity       TINYINT NULL,                     -- 0 generic, 1 some detail, 2 concrete
    has_numbers       BOOLEAN NULL,
    key_detail        VARCHAR(300) NULL,
    dup_group_id      INT NULL,
    is_spam_or_abuse  BOOLEAN NOT NULL DEFAULT FALSE,
    data_origin       ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NOT NULL,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE
);

-- 9. Per college x topic counts (rebuilt by tools/build_summaries.py) ---------
CREATE TABLE topic_summaries (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    college_id      INT NOT NULL,
    topic           VARCHAR(40) NOT NULL,
    mentions        INT NOT NULL DEFAULT 0,
    positive        INT NOT NULL DEFAULT 0,
    negative        INT NOT NULL DEFAULT 0,
    mixed           INT NOT NULL DEFAULT 0,
    detailed        INT NOT NULL DEFAULT 0,
    year_min        SMALLINT NULL,
    year_max        SMALLINT NULL,
    quote_ids_json  JSON NULL,
    enough_data     BOOLEAN NOT NULL DEFAULT FALSE,
    refreshed_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY one_row_per_topic (college_id, topic),
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE
);

-- 10. Trust signals: for review, never verdicts ------------------------------
CREATE TABLE signals (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    college_id     INT NOT NULL,
    kind           ENUM('NEAR_DUPLICATES','BURST','GENERIC_EXTREME') NOT NULL,
    description    VARCHAR(300) NOT NULL,
    item_ids_json  JSON NOT NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE
);

-- 11. Photos, each with its source, credit and year ---------------------------
CREATE TABLE photos (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    college_id    INT NOT NULL,
    url_or_path   VARCHAR(1000) NOT NULL,
    platform      ENUM('WIKIMEDIA','REDDIT','YOUTUBE','FORM','PLACES','SAMPLE') NOT NULL,
    credit        VARCHAR(300) NULL,
    licence_note  VARCHAR(300) NULL,
    source_url    VARCHAR(1000) NULL,
    category      VARCHAR(60) NULL,                     -- 'Library', 'Hostel', ...
    year          SMALLINT NULL,
    data_origin   ENUM('OFFICIAL','INSTITUTION','REDDIT_API','YOUTUBE_API','SURVEY','COMMONS','USER','SAMPLE') NOT NULL,
    is_live_only  BOOLEAN NOT NULL DEFAULT FALSE,       -- Google Places: shown live, never stored
    FOREIGN KEY (college_id) REFERENCES colleges(id) ON DELETE CASCADE
);

-- 12. Cache of every AI call (same input -> same output, works offline) -------
CREATE TABLE ai_cache (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    kind         VARCHAR(40) NOT NULL,                  -- 'parse_claim', 'tag_voice', 'summary'
    input_hash   CHAR(64) NOT NULL,                     -- SHA-256 of the exact input
    output_json  JSON NOT NULL,
    model        VARCHAR(80) NOT NULL,
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY one_answer_per_input (kind, input_hash)
);

-- 13. "Help me decide" answers and results (no personal data) -----------------
CREATE TABLE decide_sessions (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    answers_json  JSON NOT NULL,
    result_json   JSON NOT NULL,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
