BEGIN;
CREATE SCHEMA IF NOT EXISTS cp;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cp_owner') THEN CREATE ROLE cp_owner NOLOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cp_loader') THEN CREATE ROLE cp_loader LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cp_scorer') THEN CREATE ROLE cp_scorer LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cp_dashboard') THEN CREATE ROLE cp_dashboard LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cp_evaluator') THEN CREATE ROLE cp_evaluator LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='cp_rule_admin') THEN CREATE ROLE cp_rule_admin LOGIN; END IF;
END $$;

CREATE TABLE cp.pipeline_runs (
 run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 source_file TEXT NOT NULL,
 source_split VARCHAR(10) NOT NULL CHECK (source_split IN ('train','test')),
 source_sha256 CHAR(64) NOT NULL CHECK (source_sha256 ~ '^[0-9a-fA-F]{64}$'),
 file_size_bytes BIGINT NOT NULL CHECK (file_size_bytes > 0),
 started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
 finished_at TIMESTAMPTZ,
 rows_read INTEGER NOT NULL DEFAULT 0 CHECK (rows_read >= 0),
 rows_loaded INTEGER NOT NULL DEFAULT 0 CHECK (rows_loaded >= 0),
 rows_quarantined INTEGER NOT NULL DEFAULT 0 CHECK (rows_quarantined >= 0),
 status VARCHAR(20) NOT NULL DEFAULT 'running' CHECK (status IN ('running','success','partial','failed')),
 initiated_by TEXT NOT NULL DEFAULT CURRENT_USER,
 error_summary TEXT,
 CHECK (finished_at IS NULL OR finished_at >= started_at),
 CHECK (rows_loaded <= rows_read),
 CHECK (rows_quarantined <= rows_read)
);

CREATE TABLE cp.payment_instruments (
 payment_instrument_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 instrument_key_hash CHAR(64) NOT NULL UNIQUE CHECK (instrument_key_hash ~ '^[0-9a-fA-F]{64}$'),
 -- Solo atributos anonimizados permitidos; nunca PAN completo ni CVV.
 card_attributes JSONB NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(card_attributes)='object'),
 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cp.rule_catalog (
 rule_code VARCHAR(50) NOT NULL,
 version VARCHAR(30) NOT NULL,
 rule_name VARCHAR(100) NOT NULL,
 description TEXT NOT NULL,
 points SMALLINT NOT NULL CHECK (points BETWEEN 0 AND 100),
 parameters JSONB NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(parameters)='object'),
 enabled BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
 created_by TEXT NOT NULL DEFAULT CURRENT_USER,
 approved_at TIMESTAMPTZ,
 approved_by TEXT,
 PRIMARY KEY (rule_code, version),
 CHECK ((approved_at IS NULL AND approved_by IS NULL) OR (approved_at IS NOT NULL AND approved_by IS NOT NULL))
);

CREATE TABLE cp.transactions (
 transaction_id BIGINT PRIMARY KEY,
 transaction_dt BIGINT NOT NULL CHECK (transaction_dt >= 0),
 transaction_amount NUMERIC(18,2) NOT NULL CHECK (transaction_amount >= 0),
 product_cd VARCHAR(10),
 payment_instrument_id BIGINT NOT NULL REFERENCES cp.payment_instruments(payment_instrument_id),
 addr1 VARCHAR(32),
 addr2 VARCHAR(32),
 p_emaildomain VARCHAR(255),
 r_emaildomain VARCHAR(255),
 source_split VARCHAR(10) NOT NULL CHECK (source_split IN ('train','test')),
 ingestion_run_id BIGINT NOT NULL REFERENCES cp.pipeline_runs(run_id),
 ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK (p_emaildomain IS NULL OR p_emaildomain=lower(trim(p_emaildomain))),
 CHECK (r_emaildomain IS NULL OR r_emaildomain=lower(trim(r_emaildomain)))
);

CREATE TABLE cp.transaction_identity (
 transaction_id BIGINT PRIMARY KEY REFERENCES cp.transactions(transaction_id) ON DELETE CASCADE,
 device_type VARCHAR(50),
 device_info TEXT,
 identity_attributes JSONB NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(identity_attributes)='object'),
 identity_available BOOLEAN NOT NULL DEFAULT FALSE,
 CHECK (identity_available OR (device_type IS NULL AND device_info IS NULL AND identity_attributes='{}'::jsonb))
);

CREATE TABLE cp.payment_instrument_profiles (
 payment_instrument_id BIGINT PRIMARY KEY REFERENCES cp.payment_instruments(payment_instrument_id),
 transaction_count INTEGER NOT NULL DEFAULT 0 CHECK (transaction_count >= 0),
 amount_mean NUMERIC(18,4) CHECK (amount_mean >= 0),
 amount_stddev NUMERIC(18,4) CHECK (amount_stddev >= 0),
 amount_median NUMERIC(18,4) CHECK (amount_median >= 0),
 amount_mad NUMERIC(18,4) CHECK (amount_mad >= 0),
 frequency_stats JSONB NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(frequency_stats)='object'),
 known_devices JSONB NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(known_devices)='array'),
 known_addresses JSONB NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(known_addresses)='array'),
 known_email_domains JSONB NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(known_email_domains)='array'),
 last_seen_transaction_dt BIGINT CHECK (last_seen_transaction_dt >= 0),
 profile_status VARCHAR(20) NOT NULL DEFAULT 'provisional'
   CHECK (profile_status IN ('provisional','active','insufficient_history')),
 profile_version INTEGER NOT NULL DEFAULT 1 CHECK (profile_version > 0),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cp.transaction_features (
 transaction_id BIGINT PRIMARY KEY REFERENCES cp.transactions(transaction_id) ON DELETE CASCADE,
 profile_version INTEGER NOT NULL CHECK (profile_version > 0),
 profile_as_of_dt BIGINT CHECK (profile_as_of_dt >= 0),
 amount_deviation NUMERIC(18,6),
 amount_to_median_ratio NUMERIC(18,6),
 count_1d INTEGER CHECK (count_1d >= 0),
 count_7d INTEGER CHECK (count_7d >= 0),
 count_30d INTEGER CHECK (count_30d >= 0),
 is_new_device BOOLEAN,
 is_new_address BOOLEAN,
 is_new_email_domain BOOLEAN,
 feature_quality JSONB NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(feature_quality)='object'),
 calculated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cp.risk_assessments (
 assessment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 transaction_id BIGINT NOT NULL REFERENCES cp.transactions(transaction_id),
 risk_score SMALLINT NOT NULL CHECK (risk_score BETWEEN 0 AND 100),
 risk_level VARCHAR(10) NOT NULL CHECK (risk_level IN ('LOW','MEDIUM','HIGH')),
 decision VARCHAR(20) NOT NULL CHECK (decision IN ('APPROVED','MANUAL_REVIEW','BLOCKED')),
 profile_version INTEGER NOT NULL CHECK (profile_version > 0),
 rule_set_version VARCHAR(30) NOT NULL,
 evaluated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
 explanation TEXT,
 UNIQUE (transaction_id, profile_version, rule_set_version),
 CHECK (
  (risk_score BETWEEN 0 AND 29 AND risk_level='LOW' AND decision='APPROVED') OR
  (risk_score BETWEEN 30 AND 69 AND risk_level='MEDIUM' AND decision='MANUAL_REVIEW') OR
  (risk_score BETWEEN 70 AND 100 AND risk_level='HIGH' AND decision='BLOCKED')
 )
);

CREATE TABLE cp.risk_rule_hits (
 rule_hit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 assessment_id BIGINT NOT NULL REFERENCES cp.risk_assessments(assessment_id) ON DELETE CASCADE,
 rule_code VARCHAR(50) NOT NULL,
 rule_version VARCHAR(30) NOT NULL,
 rule_name VARCHAR(100) NOT NULL,
 points_awarded SMALLINT NOT NULL CHECK (points_awarded BETWEEN 0 AND 100),
 observed_value TEXT,
 baseline_value TEXT,
 reason TEXT,
 FOREIGN KEY (rule_code,rule_version) REFERENCES cp.rule_catalog(rule_code,version),
 UNIQUE (assessment_id,rule_code,rule_version)
);

CREATE TABLE cp.cp_labels (
 transaction_id BIGINT PRIMARY KEY REFERENCES cp.transactions(transaction_id) ON DELETE CASCADE,
 is_cp BOOLEAN NOT NULL,
 label_source VARCHAR(30) NOT NULL DEFAULT 'IEEE-CIS',
 loaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Requisito adicional: auditoría de cambios en políticas/reglas.
CREATE TABLE cp.rule_catalog_audit (
 audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 rule_code VARCHAR(50) NOT NULL,
 rule_version VARCHAR(30) NOT NULL,
 action VARCHAR(20) NOT NULL CHECK (action IN ('INSERT','UPDATE','ENABLE','DISABLE','APPROVE')),
 changed_by TEXT NOT NULL DEFAULT CURRENT_USER,
 changed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
 change_reason TEXT NOT NULL,
 old_values JSONB,
 new_values JSONB
);

CREATE INDEX idx_transactions_instrument_dt ON cp.transactions(payment_instrument_id,transaction_dt);
CREATE INDEX idx_transactions_dt ON cp.transactions(transaction_dt);
CREATE INDEX idx_transactions_ingestion_run ON cp.transactions(ingestion_run_id);
CREATE INDEX idx_assessments_transaction_time ON cp.risk_assessments(transaction_id,evaluated_at DESC);
CREATE INDEX idx_assessments_decision_time ON cp.risk_assessments(decision,evaluated_at DESC);
CREATE INDEX idx_rule_hits_assessment ON cp.risk_rule_hits(assessment_id);
CREATE INDEX idx_pipeline_runs_started_at ON cp.pipeline_runs(started_at DESC);

ALTER SCHEMA cp OWNER TO cp_owner;
GRANT USAGE ON SCHEMA cp TO cp_loader,cp_scorer,cp_dashboard,cp_evaluator,cp_rule_admin;

-- Ingesta: carga transacciones, identidad y lotes.
GRANT SELECT,INSERT,UPDATE ON cp.pipeline_runs,cp.payment_instruments,
 cp.transactions,cp.transaction_identity TO cp_loader;
-- Solo INSERT para etiquetas; no permite consultarlas durante la ingesta/scoring.
GRANT INSERT ON cp.cp_labels TO cp_loader;

-- Scoring: puede leer señales/perfiles y escribir perfiles, features y resultados.
GRANT SELECT ON cp.transactions,cp.payment_instruments,cp.transaction_identity,
 cp.rule_catalog TO cp_scorer;
GRANT SELECT,INSERT,UPDATE ON cp.payment_instrument_profiles,cp.transaction_features TO cp_scorer;
GRANT SELECT,INSERT ON cp.risk_assessments,cp.risk_rule_hits TO cp_scorer;

-- Dashboard: lectura limitada; no se exponen etiquetas ni explicaciones detalladas de reglas.
GRANT SELECT ON cp.transactions,cp.risk_assessments TO cp_dashboard;

-- Evaluación offline: acceso explícito a las etiquetas.
GRANT SELECT ON cp.transactions,cp.risk_assessments,cp.cp_labels,
 cp.risk_rule_hits TO cp_evaluator;

-- Administración de reglas: permisos distintos de los del scoring.
GRANT SELECT,INSERT ON cp.rule_catalog TO cp_rule_admin;
-- Las versiones publicadas son inmutables: cambios = nueva versión.
GRANT SELECT,INSERT ON cp.rule_catalog_audit TO cp_rule_admin;

REVOKE ALL ON ALL TABLES IN SCHEMA cp FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA cp FROM PUBLIC;
COMMIT;