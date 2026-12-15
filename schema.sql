CREATE SCHEMA IF NOT EXISTS de_w3;
SET search_path TO de_w3, public;

DROP TABLE IF EXISTS fact_event CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_item CASCADE;
DROP TABLE IF EXISTS dim_branch CASCADE;
DROP TABLE IF EXISTS dim_person CASCADE;

CREATE TABLE dim_branch (
    branch_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    branch_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_person (
    person_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    person_id INTEGER NOT NULL,
    person_name TEXT NOT NULL,
    branch_sk BIGINT NOT NULL REFERENCES dim_branch(branch_sk),
    plan TEXT NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    is_current BOOLEAN NOT NULL,
    CONSTRAINT ck_person_valid_period CHECK (valid_from < valid_to),
    CONSTRAINT uq_person_version UNIQUE (person_id, valid_from)
);
CREATE UNIQUE INDEX uq_person_current
    ON dim_person(person_id) WHERE is_current = TRUE;

CREATE TABLE dim_item (
    item_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    item_id INTEGER NOT NULL UNIQUE,
    title TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('A','B','C','D')),
    unit_price NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0)
);

CREATE TABLE dim_date (
    date_sk INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year_num INTEGER NOT NULL,
    month_num INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    day_num INTEGER NOT NULL CHECK (day_num BETWEEN 1 AND 31),
    month_start DATE NOT NULL
);

CREATE TABLE fact_event (
    event_id INTEGER PRIMARY KEY,
    person_sk BIGINT NOT NULL REFERENCES dim_person(person_sk),
    item_sk BIGINT NOT NULL REFERENCES dim_item(item_sk),
    event_branch_sk BIGINT NOT NULL REFERENCES dim_branch(branch_sk),
    date_sk INTEGER NOT NULL REFERENCES dim_date(date_sk),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0),
    revenue NUMERIC(12,2) NOT NULL CHECK (revenue >= 0)
);

CREATE INDEX ix_fact_event_date ON fact_event(date_sk);
CREATE INDEX ix_fact_event_item_date ON fact_event(item_sk, date_sk);
CREATE INDEX ix_fact_event_person ON fact_event(person_sk);
