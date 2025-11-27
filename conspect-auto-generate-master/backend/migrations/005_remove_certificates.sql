-- Migration: Remove access certificates table
-- This migration removes the access certificate system

-- Drop indices first
DROP INDEX IF EXISTS idx_access_certificates_code;
DROP INDEX IF EXISTS idx_access_certificates_is_used;
DROP INDEX IF EXISTS idx_access_certificates_created_by;

-- Drop the access_certificates table
DROP TABLE IF EXISTS access_certificates;

