-- Initial database setup for container bootstrap.
-- Keep this file safe to run before application tables are created.

-- Create pgvector extension for vector operations.
CREATE EXTENSION IF NOT EXISTS vector;
