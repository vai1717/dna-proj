-- DDL Script: DNA Project Database Schema
-- Creates all tables with foreign keys to enforce strict referential integrity.

CREATE DATABASE IF NOT EXISTS dna_project
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE dna_project;

-- -------------------------------------------------------------------------
-- researchers: scientists who collect samples and run experiments
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS researchers (
    researcher_id  INT            UNSIGNED NOT NULL AUTO_INCREMENT,
    name           VARCHAR(120)   NOT NULL,
    email          VARCHAR(254)   NOT NULL,
    institution    VARCHAR(200)   NOT NULL,
    created_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
                                           ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (researcher_id),
    UNIQUE KEY uq_researchers_email (email)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------------
-- samples: biological specimens from which DNA is extracted
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS samples (
    sample_id       INT            UNSIGNED NOT NULL AUTO_INCREMENT,
    sample_name     VARCHAR(120)   NOT NULL,
    species         VARCHAR(200)   NOT NULL,
    collection_date DATE           NOT NULL,
    researcher_id   INT            UNSIGNED NOT NULL,
    created_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
                                            ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (sample_id),
    CONSTRAINT fk_samples_researcher
        FOREIGN KEY (researcher_id)
        REFERENCES researchers (researcher_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE INDEX idx_samples_researcher ON samples (researcher_id);

-- -------------------------------------------------------------------------
-- sequences: DNA sequences extracted from samples
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sequences (
    sequence_id     INT            UNSIGNED NOT NULL AUTO_INCREMENT,
    sample_id       INT            UNSIGNED NOT NULL,
    sequence_data   LONGTEXT       NOT NULL,
    length          INT            UNSIGNED NOT NULL,
    gc_content      DECIMAL(5, 2)  NOT NULL
                                   COMMENT 'GC content as a percentage (0.00–100.00)',
    created_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
                                            ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (sequence_id),
    CONSTRAINT fk_sequences_sample
        FOREIGN KEY (sample_id)
        REFERENCES samples (sample_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_gc_content CHECK (gc_content >= 0 AND gc_content <= 100)
) ENGINE=InnoDB;

CREATE INDEX idx_sequences_sample ON sequences (sample_id);

-- -------------------------------------------------------------------------
-- experiments: analysis experiments run by researchers
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id  INT            UNSIGNED NOT NULL AUTO_INCREMENT,
    name           VARCHAR(200)   NOT NULL,
    description    TEXT,
    start_date     DATE           NOT NULL,
    end_date       DATE,
    researcher_id  INT            UNSIGNED NOT NULL,
    created_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
                                           ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (experiment_id),
    CONSTRAINT fk_experiments_researcher
        FOREIGN KEY (researcher_id)
        REFERENCES researchers (researcher_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_experiment_dates CHECK (end_date IS NULL OR end_date >= start_date)
) ENGINE=InnoDB;

CREATE INDEX idx_experiments_researcher ON experiments (researcher_id);

-- -------------------------------------------------------------------------
-- experiment_samples: many-to-many junction between experiments and samples
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS experiment_samples (
    experiment_id  INT  UNSIGNED NOT NULL,
    sample_id      INT  UNSIGNED NOT NULL,
    PRIMARY KEY (experiment_id, sample_id),
    CONSTRAINT fk_expsamp_experiment
        FOREIGN KEY (experiment_id)
        REFERENCES experiments (experiment_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_expsamp_sample
        FOREIGN KEY (sample_id)
        REFERENCES samples (sample_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- -------------------------------------------------------------------------
-- results: analysis output for a given experiment / sequence pair
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS results (
    result_id      INT            UNSIGNED NOT NULL AUTO_INCREMENT,
    experiment_id  INT            UNSIGNED NOT NULL,
    sequence_id    INT            UNSIGNED NOT NULL,
    analysis_type  VARCHAR(100)   NOT NULL,
    result_data    TEXT           NOT NULL,
    created_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
                                           ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (result_id),
    CONSTRAINT fk_results_experiment
        FOREIGN KEY (experiment_id)
        REFERENCES experiments (experiment_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_results_sequence
        FOREIGN KEY (sequence_id)
        REFERENCES sequences (sequence_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE INDEX idx_results_experiment ON results (experiment_id);
CREATE INDEX idx_results_sequence   ON results (sequence_id);
