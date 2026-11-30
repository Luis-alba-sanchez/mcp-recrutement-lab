CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS job_offers (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE RESTRICT,
    job_description TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS interviews (
    id SERIAL PRIMARY KEY,
    job_offer_id INTEGER NOT NULL REFERENCES job_offers(id) ON DELETE RESTRICT,
    step_order INTEGER NOT NULL,
    interview_date TIMESTAMPTZ NOT NULL,
    contacts TEXT NOT NULL,
    interview_type TEXT NOT NULL,
    conclusion TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_job_offer_step_order UNIQUE (job_offer_id, step_order)
);