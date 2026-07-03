-- Drop existing tables if they exist (for clean migrations)
DROP TABLE IF EXISTS eval_results CASCADE;
DROP TABLE IF EXISTS prospects CASCADE;
DROP TABLE IF EXISTS contacts CASCADE;
DROP TABLE IF EXISTS companies CASCADE;
DROP TABLE IF EXISTS runs CASCADE;
DROP TABLE IF EXISTS plugins CASCADE;
DROP TABLE IF EXISTS agent_tool_settings CASCADE;
DROP TABLE IF EXISTS tool_registry CASCADE;
DROP TABLE IF EXISTS agent_configs CASCADE;
DROP TABLE IF EXISTS icp_configs CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Enable UUID extension if on PostgreSQL
-- CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Users
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ICP Configurations
CREATE TABLE icp_configs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    industry TEXT[],
    company_size_min INT,
    company_size_max INT,
    funding_stages TEXT[],
    geographies TEXT[],
    trigger_types TEXT[],
    target_personas TEXT[],
    tech_stack TEXT[],
    icp_score_threshold INT DEFAULT 60,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Agent Configurations (Agent Builder)
CREATE TABLE agent_configs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    name VARCHAR(255),
    role VARCHAR(255),
    goal TEXT,
    backstory TEXT,
    llm_provider VARCHAR(50) DEFAULT 'claude',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tool Registry
CREATE TABLE tool_registry (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    mcp_server_url VARCHAR(500),
    required_api_key VARCHAR(100),
    is_globally_enabled BOOLEAN DEFAULT TRUE,
    health_status VARCHAR(20) DEFAULT 'unknown',
    last_health_check TIMESTAMP
);

-- Per-Agent Tool Settings
CREATE TABLE agent_tool_settings (
    id VARCHAR(36) PRIMARY KEY,
    agent_config_id VARCHAR(36) REFERENCES agent_configs(id),
    tool_name VARCHAR(100) REFERENCES tool_registry(name),
    is_enabled BOOLEAN DEFAULT TRUE,
    UNIQUE(agent_config_id, tool_name)
);

-- Plugin Marketplace
CREATE TABLE plugins (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    author VARCHAR(255),
    version VARCHAR(50),
    mcp_server_url VARCHAR(500),
    category VARCHAR(100),
    downloads INT DEFAULT 0,
    rating DECIMAL(3,2),
    is_published BOOLEAN DEFAULT FALSE,
    published_by VARCHAR(36) REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Discovery Runs
CREATE TABLE runs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    icp_config_id VARCHAR(36) REFERENCES icp_configs(id),
    status VARCHAR(50) DEFAULT 'pending',
    current_agent VARCHAR(100),
    companies_found INT DEFAULT 0,
    contacts_found INT DEFAULT 0,
    prospects_approved INT DEFAULT 0,
    llm_tokens_used INT DEFAULT 0,
    excel_file_path VARCHAR(500),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Companies
CREATE TABLE companies (
    id VARCHAR(36) PRIMARY KEY,
    run_id VARCHAR(36) REFERENCES runs(id),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255),
    industry VARCHAR(100),
    employee_count INT,
    hq_location VARCHAR(255),
    funding_stage VARCHAR(50),
    funding_amount BIGINT,
    tech_stack TEXT[],
    linkedin_url VARCHAR(500),
    website VARCHAR(500),
    trigger_type VARCHAR(100),
    trigger_description TEXT,
    icp_score INT,
    icp_score_breakdown JSON,
    confidence_score DECIMAL(3,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Contacts
CREATE TABLE contacts (
    id VARCHAR(36) PRIMARY KEY,
    company_id VARCHAR(36) REFERENCES companies(id),
    run_id VARCHAR(36) REFERENCES runs(id),
    full_name VARCHAR(255),
    job_title VARCHAR(255),
    seniority VARCHAR(50),
    email VARCHAR(255),
    email_verified BOOLEAN DEFAULT FALSE,
    phone VARCHAR(50),
    linkedin_url VARCHAR(500),
    recent_activity TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Prospects (approved company + contact combos)
CREATE TABLE prospects (
    id VARCHAR(36) PRIMARY KEY,
    run_id VARCHAR(36) REFERENCES runs(id),
    company_id VARCHAR(36) REFERENCES companies(id),
    contact_id VARCHAR(36) REFERENCES contacts(id),
    status VARCHAR(50) DEFAULT 'pending',
    executive_summary TEXT,
    outreach_angle TEXT,
    next_best_action VARCHAR(100),
    suggested_subject_line VARCHAR(500),
    icp_match_reasons TEXT[],
    reviewer_notes TEXT,
    reviewed_by VARCHAR(36) REFERENCES users(id),
    reviewed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Eval Results
CREATE TABLE eval_results (
    id VARCHAR(36) PRIMARY KEY,
    run_id VARCHAR(36) REFERENCES runs(id),
    agent_name VARCHAR(100),
    faithfulness_score DECIMAL(4,3),
    relevancy_score DECIMAL(4,3),
    hallucination_score DECIMAL(4,3),
    contextual_precision DECIMAL(4,3),
    overall_score DECIMAL(4,3),
    eval_details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
