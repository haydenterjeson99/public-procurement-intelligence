-- Public procurement intelligence warehouse, schema version 1 (2026-12-06).
-- Built from scratch on every run by pipeline/build.py, so loads are repeatable.

CREATE TABLE schema_version (version INTEGER, built_at TIMESTAMP, notes VARCHAR);

-- Places. A village sits inside a town; both sit inside a county.
CREATE TABLE jurisdictions (
    jurisdiction_id   VARCHAR PRIMARY KEY,      -- e.g. ny-county-albany, ny-town-bethlehem
    name              VARCHAR NOT NULL,
    kind              VARCHAR NOT NULL CHECK (kind IN ('state','county','planning_region','city','town','township','gore','village','borough','municipality')),
    county_id         VARCHAR,                  -- county or planning region the place lies in (NULL for states and those)
    contained_in_id   VARCHAR,                  -- town that contains a village or borough; NULL otherwise
    fips              VARCHAR,
    boundary_source   VARCHAR,                  -- NYS civil boundaries, or Census boundaries for other states
    boundary_vintage  VARCHAR,
    notes             VARCHAR,
    state             VARCHAR NOT NULL          -- ny, ct, ... (pipeline/states.yaml)
);

-- Every town and county a place lies in, from NYS civil boundaries. A village can span
-- several towns and a city several counties; contained_in_id above keeps only the first.
CREATE TABLE jurisdiction_within (
    jurisdiction_id   VARCHAR NOT NULL,
    within_id         VARCHAR NOT NULL,
    source            VARCHAR NOT NULL
);

-- Governments, state agencies and companies.
CREATE TABLE organizations (
    org_id            VARCHAR PRIMARY KEY,      -- e.g. org-albany-county, org-nys-its, org-sanborn
    name              VARCHAR NOT NULL,
    kind              VARCHAR NOT NULL CHECK (kind IN ('local_government','state_agency','city_government','vendor','authority','other')),
    jurisdiction_id   VARCHAR,                  -- the place a government governs
    notes             VARCHAR,
    state             VARCHAR                   -- home state of a regional group that governs no single place
);

-- Names as they appear in sources, mapped to one organization.
CREATE TABLE org_aliases (alias VARCHAR PRIMARY KEY, org_id VARCHAR NOT NULL);

-- Every document or dataset checked.
CREATE TABLE source_documents (
    source_id         VARCHAR PRIMARY KEY,      -- e.g. S-ALB-003
    jurisdiction_label VARCHAR,
    publisher         VARCHAR,
    source_type       VARCHAR,
    title             VARCHAR,
    url               VARCHAR NOT NULL,
    date_checked      DATE,
    access_method     VARCHAR,
    robots_txt        VARCHAR,
    format            VARCHAR,
    sha256_16         VARCHAR,                  -- first 16 hex chars of the file's SHA-256
    needs_ocr         BOOLEAN,
    notes             VARCHAR,
    state             VARCHAR NOT NULL          -- the state whose records it belongs to
);

-- One row per fetch. Session 1 recorded one fetch per source.
CREATE TABLE retrievals (
    source_id         VARCHAR NOT NULL,
    retrieved_on      DATE NOT NULL,
    sha256_16         VARCHAR
);

-- A procurement: one purchase followed across documents.
CREATE TABLE projects (
    project_id        VARCHAR PRIMARY KEY,      -- e.g. alb-2024-ortho-upgrade, ob-x000827
    title             VARCHAR NOT NULL,
    buyer_org_id      VARCHAR NOT NULL,
    product_category  VARCHAR NOT NULL CHECK (product_category IN ('orthoimagery','orthoimagery_upgrade','oblique_imagery','orthoimagery_and_oblique','planimetric','change_detection','lidar','imagery_and_lidar','other')),
    product_description VARCHAR,
    area_value        DOUBLE,                   -- documented survey area, only if a source states it
    area_unit         VARCHAR,
    area_source_id    VARCHAR,
    origin            VARCHAR NOT NULL CHECK (origin IN ('curated','import')),
    notes             VARCHAR
);

-- Where the work covers. Separate from who paid.
CREATE TABLE project_service_areas (
    project_id        VARCHAR NOT NULL,
    jurisdiction_id   VARCHAR NOT NULL,
    coverage          VARCHAR NOT NULL CHECK (coverage IN ('full','partial','unknown')),
    source_id         VARCHAR NOT NULL
);

-- One step in a procurement. Planned, budgeted, approved, contracted, amended and paid
-- are separate rows; a payment is never inferred from an award or contract.
CREATE TABLE events (
    event_id          VARCHAR PRIMARY KEY,
    project_id        VARCHAR NOT NULL,
    stage             VARCHAR NOT NULL CHECK (stage IN ('planned','budgeted','solicited','approved','awarded','contracted','amended','paid','delivered')),
    event_date        DATE,
    date_precision    VARCHAR CHECK (date_precision IN ('day','month','year')),
    amount            DECIMAL(14,2),
    amount_type       VARCHAR CHECK (amount_type IN ('estimate','appropriation','budget_amendment','authorization_ceiling','contract_amount','amendment','payment','contribution_ceiling','other')),
    currency          VARCHAR DEFAULT 'USD',
    identifier        VARCHAR,                  -- resolution or contract number
    deadline          DATE,                     -- for solicitations
    term_start        DATE,
    term_end          DATE,
    link              VARCHAR NOT NULL CHECK (link IN ('documented','inferred')),  -- how the event is tied to its project
    status            VARCHAR NOT NULL CHECK (status IN ('verified','candidate')),
    last_checked      DATE NOT NULL,
    notes             VARCHAR
);

CREATE TABLE event_parties (
    event_id          VARCHAR NOT NULL,
    org_id            VARCHAR NOT NULL,
    role              VARCHAR NOT NULL CHECK (role IN ('buyer','seller','vendor','contributor','approver'))
);

-- Field-level citations. Every verified event needs at least one row here.
CREATE TABLE evidence (
    evidence_id       VARCHAR PRIMARY KEY,
    event_id          VARCHAR NOT NULL,
    field             VARCHAR NOT NULL,         -- which event field this supports (amount, event_date, stage, ...)
    source_id         VARCHAR NOT NULL,
    passage           VARCHAR NOT NULL,         -- exact text from the source
    locator           VARCHAR,                  -- page, row or API field
    original_value    VARCHAR                   -- value as written before normalizing
);

-- Facts proposed by the extraction role, kept apart from verified facts (Session 2 roles).
CREATE TABLE candidates (
    candidate_id      VARCHAR PRIMARY KEY,
    source_id         VARCHAR NOT NULL,
    role_run          VARCHAR,
    proposed          JSON,
    created_at        TIMESTAMP
);

-- What has been searched where, and what is still missing.
CREATE TABLE coverage (
    jurisdiction_id   VARCHAR NOT NULL,
    source_type       VARCHAR NOT NULL,
    date_from         DATE,
    date_to           DATE,
    last_success      DATE,
    status            VARCHAR NOT NULL CHECK (status IN ('reviewed','partial','not_started','blocked')),
    gaps              VARCHAR
);

CREATE TABLE searches (
    search_date DATE, tool VARCHAR, query VARCHAR, target VARCHAR,
    result_count VARCHAR, useful VARCHAR, notes VARCHAR
);

CREATE TABLE leads (
    lead_id VARCHAR PRIMARY KEY, opened DATE, jurisdiction VARCHAR, question VARCHAR,
    why_it_matters VARCHAR, next_source VARCHAR, foil_only VARCHAR, status VARCHAR, state VARCHAR NOT NULL
);

-- The state each purchase belongs to: the state its buyer governs in, or a regional group's home state.
CREATE VIEW project_states AS
SELECT p.project_id, coalesce(j.state, o.state) AS state
FROM projects p JOIN organizations o ON o.org_id = p.buyer_org_id LEFT JOIN jurisdictions j ON j.jurisdiction_id = o.jurisdiction_id;

-- Each contract counted once, however many documents mention it.
CREATE VIEW contracts AS
SELECT e.identifier AS contract_number,
       p.project_id,
       any_value(p.buyer_org_id) AS buyer_org_id,
       any_value(p.product_category) AS product_category,
       sum(CASE WHEN e.stage = 'contracted' THEN e.amount ELSE 0 END) AS original_amount,
       sum(CASE WHEN e.stage = 'amended' THEN coalesce(e.amount, 0) ELSE 0 END) AS amendment_amount,
       min(e.term_start) AS term_start,
       max(e.term_end) AS term_end,
       count(*) AS event_rows,
       any_value(s.state) AS state
FROM events e JOIN projects p USING (project_id) JOIN project_states s USING (project_id)
WHERE e.stage IN ('contracted','amended') AND e.identifier IS NOT NULL
GROUP BY e.identifier, p.project_id;  -- contract numbers repeat across agencies, so key on the project too

-- Unit prices only where a source documents both the price and the area.
CREATE VIEW comparable_prices AS
SELECT p.project_id, p.title, c.contract_number, c.original_amount + c.amendment_amount AS total_amount,
       p.area_value, p.area_unit,
       (c.original_amount + c.amendment_amount) / p.area_value AS price_per_area_unit, c.state
FROM projects p JOIN contracts c USING (project_id)
WHERE p.area_value IS NOT NULL AND p.area_source_id IS NOT NULL;

-- Solicitations still open on the day the warehouse is queried. A bid is open only
-- when a dated official source gives a deadline that has not passed.
CREATE VIEW open_solicitations AS
SELECT e.*, p.buyer_org_id, p.product_category, s.state
FROM events e JOIN projects p USING (project_id) JOIN project_states s USING (project_id)
WHERE e.stage = 'solicited' AND e.deadline IS NOT NULL AND e.deadline >= current_date;
