CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS vector;

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'ideaguard_app') THEN
        CREATE ROLE ideaguard_app WITH LOGIN PASSWORD 'ideaguard_dev_pass';
    END IF;
END
$$;

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'mentor', 'judge', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS proposals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    owner_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    problem_statement TEXT NOT NULL,
    proposed_solution TEXT NOT NULL,
    core_features JSONB NOT NULL DEFAULT '[]'::jsonb,
    technology_stack JSONB NOT NULL DEFAULT '[]'::jsonb,
    target_users TEXT NOT NULL,
    implementation_approach TEXT NOT NULL,
    combined_embedding vector(384) NOT NULL,
    problem_embedding vector(384) NOT NULL,
    solution_embedding vector(384) NOT NULL,
    content_hash CHAR(64) UNIQUE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'indexed',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS similarity_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_proposal_id UUID REFERENCES proposals(id) ON DELETE CASCADE,
    requested_by_id UUID REFERENCES users(id) ON DELETE SET NULL,
    overall_max_similarity DOUBLE PRECISION NOT NULL,
    matches_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    llm_explanation JSONB NOT NULL DEFAULT '{}'::jsonb,
    differentiation_recommendations JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_fallback_deterministic BOOLEAN NOT NULL DEFAULT FALSE,
    processing_time_ms INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    endpoint VARCHAR(100) NOT NULL,
    scope_decision VARCHAR(30) NOT NULL,
    prompt_injection_detected BOOLEAN NOT NULL DEFAULT FALSE,
    tokens_used INTEGER NOT NULL DEFAULT 0,
    latency_ms INTEGER NOT NULL DEFAULT 0,
    status_code INTEGER NOT NULL DEFAULT 200,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_proposals_created_at ON proposals(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_proposals_title ON proposals(title);
CREATE INDEX IF NOT EXISTS idx_proposals_combined_vec ON proposals USING hnsw (combined_embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_proposals_problem_vec ON proposals USING hnsw (problem_embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_proposals_solution_vec ON proposals USING hnsw (solution_embedding vector_cosine_ops);
