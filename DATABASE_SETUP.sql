-- AI Alchemist MSP Security Co-Pilot
-- PostgreSQL Database Schema
-- Production-Ready Multi-Tenant Architecture

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- CLIENTS / TENANTS
-- ============================================================================
CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255),
    api_key VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'suspended', 'trial', 'inactive')),
    plan VARCHAR(50) DEFAULT 'basic' CHECK (plan IN ('basic', 'professional', 'enterprise')),
    max_events_per_day INTEGER DEFAULT 10000,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    settings JSONB DEFAULT '{}'::jsonb,
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50)
);

CREATE INDEX idx_clients_api_key ON clients(api_key);
CREATE INDEX idx_clients_status ON clients(status);

-- ============================================================================
-- USERS
-- ============================================================================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('super_admin', 'msp_admin', 'msp_analyst', 'client_admin', 'client_user')),
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    last_login TIMESTAMP,
    preferences JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_client_id ON users(client_id);
CREATE INDEX idx_users_role ON users(role);

-- ============================================================================
-- SECURITY EVENTS (Normalized Logs)
-- ============================================================================
CREATE TABLE security_events (
    id BIGSERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low', 'info')),
    source_ip INET,
    source_port INTEGER,
    destination_ip INET,
    destination_port INTEGER,
    user_identifier VARCHAR(255),
    user_agent TEXT,
    timestamp TIMESTAMP NOT NULL,
    raw_log TEXT,
    parsed_data JSONB,
    ai_confidence FLOAT CHECK (ai_confidence >= 0 AND ai_confidence <= 1),
    is_anomaly BOOLEAN DEFAULT FALSE,
    threat_score INTEGER CHECK (threat_score >= 0 AND threat_score <= 100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_events_client_timestamp ON security_events(client_id, timestamp DESC);
CREATE INDEX idx_events_severity ON security_events(severity);
CREATE INDEX idx_events_event_type ON security_events(event_type);
CREATE INDEX idx_events_is_anomaly ON security_events(is_anomaly) WHERE is_anomaly = TRUE;
CREATE INDEX idx_events_source_ip ON security_events(source_ip);
CREATE INDEX idx_events_user ON security_events(user_identifier);

-- Partitioning by month for better performance (optional but recommended)
-- CREATE TABLE security_events_2024_01 PARTITION OF security_events
-- FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

-- ============================================================================
-- ALERTS (AI-Detected Threats)
-- ============================================================================
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE NOT NULL,
    event_id BIGINT REFERENCES security_events(id) ON DELETE SET NULL,
    alert_type VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low')),
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    status VARCHAR(50) DEFAULT 'open' CHECK (status IN ('open', 'investigating', 'resolved', 'false_positive', 'ignored')),
    assigned_to INTEGER REFERENCES users(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    resolved_at TIMESTAMP,
    resolution_notes TEXT,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_alerts_client_id ON alerts(client_id);
CREATE INDEX idx_alerts_status ON alerts(status);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_created_at ON alerts(created_at DESC);
CREATE INDEX idx_alerts_assigned_to ON alerts(assigned_to);

-- ============================================================================
-- PLAYBOOK EXECUTIONS
-- ============================================================================
CREATE TABLE playbook_executions (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE NOT NULL,
    alert_id INTEGER REFERENCES alerts(id) ON DELETE SET NULL,
    playbook_name VARCHAR(255) NOT NULL,
    playbook_version VARCHAR(50),
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,
    executed_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    actions_taken JSONB DEFAULT '[]'::jsonb,
    result JSONB DEFAULT '{}'::jsonb,
    error_message TEXT
);

CREATE INDEX idx_playbook_client_id ON playbook_executions(client_id);
CREATE INDEX idx_playbook_status ON playbook_executions(status);
CREATE INDEX idx_playbook_started_at ON playbook_executions(started_at DESC);

-- ============================================================================
-- AI MODELS (Per Client)
-- ============================================================================
CREATE TABLE ai_models (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE NOT NULL,
    model_type VARCHAR(100) NOT NULL CHECK (model_type IN ('anomaly_detection', 'threat_classification', 'behavioral_analysis')),
    model_version VARCHAR(50),
    model_data BYTEA, -- Serialized model (or store in S3 and keep reference)
    model_path VARCHAR(500), -- Path to model file if stored externally
    accuracy FLOAT CHECK (accuracy >= 0 AND accuracy <= 1),
    precision_score FLOAT,
    recall_score FLOAT,
    f1_score FLOAT,
    trained_at TIMESTAMP,
    training_duration_seconds INTEGER,
    events_processed INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_models_client_id ON ai_models(client_id);
CREATE INDEX idx_models_type ON ai_models(model_type);
CREATE INDEX idx_models_active ON ai_models(is_active) WHERE is_active = TRUE;

-- ============================================================================
-- USER PREFERENCES
-- ============================================================================
CREATE TABLE user_preferences (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    dark_mode BOOLEAN DEFAULT FALSE,
    notifications_enabled BOOLEAN DEFAULT TRUE,
    email_notifications BOOLEAN DEFAULT TRUE,
    notification_frequency VARCHAR(50) DEFAULT 'realtime' CHECK (notification_frequency IN ('realtime', 'hourly', 'daily', 'weekly')),
    dashboard_layout JSONB DEFAULT '{}'::jsonb,
    updated_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP DEFAULT NOW() + INTERVAL '30 days'
);

-- ============================================================================
-- NOTIFICATIONS
-- ============================================================================
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE NOT NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL CHECK (type IN ('alert', 'playbook', 'system', 'info')),
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low', 'info')),
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_is_read ON notifications(is_read) WHERE is_read = FALSE;
CREATE INDEX idx_notifications_created_at ON notifications(created_at DESC);

-- ============================================================================
-- AUDIT LOG
-- ============================================================================
CREATE TABLE audit_log (
    id BIGSERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100),
    resource_id VARCHAR(100),
    ip_address INET,
    user_agent TEXT,
    details JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_user_id ON audit_log(user_id);
CREATE INDEX idx_audit_client_id ON audit_log(client_id);
CREATE INDEX idx_audit_created_at ON audit_log(created_at DESC);
CREATE INDEX idx_audit_action ON audit_log(action);

-- ============================================================================
-- API USAGE TRACKING
-- ============================================================================
CREATE TABLE api_usage (
    id BIGSERIAL PRIMARY KEY,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE NOT NULL,
    endpoint VARCHAR(255) NOT NULL,
    method VARCHAR(10) NOT NULL,
    status_code INTEGER,
    response_time_ms INTEGER,
    events_count INTEGER DEFAULT 0,
    timestamp TIMESTAMP DEFAULT NOW(),
    date DATE DEFAULT CURRENT_DATE
);

CREATE INDEX idx_api_usage_client_date ON api_usage(client_id, date);
CREATE INDEX idx_api_usage_timestamp ON api_usage(timestamp DESC);

-- ============================================================================
-- FUNCTIONS & TRIGGERS
-- ============================================================================

-- Update updated_at timestamp automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_clients_updated_at BEFORE UPDATE ON clients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_alerts_updated_at BEFORE UPDATE ON alerts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- INITIAL DATA
-- ============================================================================

-- Create demo client
INSERT INTO clients (name, domain, api_key, status, plan, contact_email)
VALUES 
    ('Demo Corporation', 'demo.example.com', 'demo_api_key_12345', 'active', 'enterprise', 'admin@demo.example.com'),
    ('TechCorp Solutions', 'techcorp.com', 'techcorp_api_key_67890', 'active', 'professional', 'security@techcorp.com');

-- Create demo users
INSERT INTO users (email, password_hash, role, client_id, first_name, last_name)
VALUES 
    ('admin@ai-alchemist.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWEgEjqK', 'super_admin', NULL, 'Admin', 'User'),
    ('demo_user@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWEgEjqK', 'client_admin', 1, 'Demo', 'User'),
    ('analyst@techcorp.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWEgEjqK', 'client_user', 2, 'Sarah', 'Chen');

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- Active alerts per client
CREATE VIEW v_active_alerts AS
SELECT 
    c.id as client_id,
    c.name as client_name,
    COUNT(*) as active_alerts,
    SUM(CASE WHEN a.severity = 'critical' THEN 1 ELSE 0 END) as critical_count,
    SUM(CASE WHEN a.severity = 'high' THEN 1 ELSE 0 END) as high_count
FROM clients c
LEFT JOIN alerts a ON c.id = a.client_id AND a.status = 'open'
GROUP BY c.id, c.name;

-- Daily event statistics
CREATE VIEW v_daily_event_stats AS
SELECT 
    client_id,
    DATE(timestamp) as event_date,
    COUNT(*) as total_events,
    SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END) as anomaly_count,
    COUNT(DISTINCT user_identifier) as unique_users
FROM security_events
GROUP BY client_id, DATE(timestamp);

-- ============================================================================
-- GRANTS (Adjust based on your user setup)
-- ============================================================================

-- Create application user
-- CREATE USER ai_alchemist_app WITH PASSWORD 'your_secure_password';
-- GRANT CONNECT ON DATABASE ai_alchemist TO ai_alchemist_app;
-- GRANT USAGE ON SCHEMA public TO ai_alchemist_app;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ai_alchemist_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ai_alchemist_app;

-- ============================================================================
-- MAINTENANCE
-- ============================================================================

-- Clean up old events (run periodically)
-- DELETE FROM security_events WHERE timestamp < NOW() - INTERVAL '90 days' AND severity IN ('low', 'info');

-- Vacuum and analyze
-- VACUUM ANALYZE;

COMMIT;
