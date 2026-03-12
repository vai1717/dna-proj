-- DML Script: DNA Project Sample Data
-- Inserts representative rows into every table.

USE dna_project;

-- -------------------------------------------------------------------------
-- researchers
-- -------------------------------------------------------------------------
INSERT INTO researchers (name, email, institution) VALUES
    ('Alice Nguyen',   'alice.nguyen@genomics-lab.org',   'Genomics Research Institute'),
    ('Bob Martinez',   'bob.martinez@biotech-uni.edu',    'BioTech University'),
    ('Carol Schmidt',  'carol.schmidt@dna-center.de',     'DNA Analysis Center');

-- -------------------------------------------------------------------------
-- samples
-- -------------------------------------------------------------------------
INSERT INTO samples (sample_name, species, collection_date, researcher_id) VALUES
    ('SMPL-001', 'Homo sapiens',        '2024-01-10', 1),
    ('SMPL-002', 'Mus musculus',        '2024-02-15', 1),
    ('SMPL-003', 'Arabidopsis thaliana','2024-03-05', 2),
    ('SMPL-004', 'Homo sapiens',        '2024-04-20', 3),
    ('SMPL-005', 'Drosophila melanogaster','2024-05-12', 2);

-- -------------------------------------------------------------------------
-- sequences
-- -------------------------------------------------------------------------
INSERT INTO sequences (sample_id, sequence_data, length, gc_content) VALUES
    (1, 'ATCGGCTAGCTAGCTAGCTAGCATCGATCG', 30, 50.00),
    (1, 'GCTAGCATCGATCGATCGATCGATCGATCG', 30, 53.33),
    (2, 'TTAACCGGTTAACCGGTTAACCGGTTAACC', 30, 40.00),
    (3, 'GCGCGCATATATGCGCGCATATATGCGCGC', 30, 56.67),
    (4, 'AATTCCGGAATTCCGGAATTCCGGAATTCC', 30, 46.67),
    (5, 'CGATCGATCGATCGATCGATCGATCGATCG', 30, 50.00);

-- -------------------------------------------------------------------------
-- experiments
-- -------------------------------------------------------------------------
INSERT INTO experiments (name, description, start_date, end_date, researcher_id) VALUES
    ('CRISPR Knock-out Study',
     'Investigating gene knock-out effects in human cell lines.',
     '2024-01-15', '2024-06-30', 1),
    ('Mouse Genome Comparative Analysis',
     'Comparative genomics between lab mouse strains.',
     '2024-02-20', NULL, 1),
    ('Plant Stress Response',
     'Arabidopsis gene expression under drought conditions.',
     '2024-03-10', '2024-09-15', 2),
    ('Human Variant Profiling',
     'Identifying SNPs in cardiac-disease cohort.',
     '2024-04-25', NULL, 3);

-- -------------------------------------------------------------------------
-- experiment_samples (many-to-many)
-- -------------------------------------------------------------------------
INSERT INTO experiment_samples (experiment_id, sample_id) VALUES
    (1, 1),
    (1, 4),
    (2, 2),
    (3, 3),
    (3, 5),
    (4, 1),
    (4, 4);

-- -------------------------------------------------------------------------
-- results
-- -------------------------------------------------------------------------
INSERT INTO results (experiment_id, sequence_id, analysis_type, result_data) VALUES
    (1, 1, 'BLAST',         'Score: 198; E-value: 2e-54; Identity: 98%'),
    (1, 2, 'BLAST',         'Score: 175; E-value: 5e-48; Identity: 95%'),
    (2, 3, 'Alignment',     'Aligned 28/30 bases; 2 mismatches at positions 7,19'),
    (3, 4, 'Expression',    'FPKM: 34.7; Fold-change: 2.1 vs. control'),
    (4, 5, 'SNP Calling',   '3 SNPs detected: A12G, C18T, G25A'),
    (4, 1, 'Variant Effect','Missense mutation in BRCA1 exon 11');
