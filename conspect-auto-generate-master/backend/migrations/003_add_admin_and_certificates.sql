-- Migration: Add admin functionality and access certificates
-- This migration adds admin users and access certificate system for registration

-- Add is_admin column to users table
ALTER TABLE users ADD COLUMN IF NOT EXISTS is_admin BOOLEAN DEFAULT FALSE;

-- Create index on is_admin for fast admin lookups
CREATE INDEX IF NOT EXISTS idx_users_is_admin ON users(is_admin);

-- Create access_certificates table
CREATE TABLE IF NOT EXISTS access_certificates (
    id SERIAL PRIMARY KEY,
    certificate_code VARCHAR(255) UNIQUE NOT NULL,
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    is_used BOOLEAN DEFAULT FALSE,
    used_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    notes TEXT
);

-- Create indices for access_certificates
CREATE INDEX IF NOT EXISTS idx_access_certificates_code ON access_certificates(certificate_code);
CREATE INDEX IF NOT EXISTS idx_access_certificates_is_used ON access_certificates(is_used);
CREATE INDEX IF NOT EXISTS idx_access_certificates_created_by ON access_certificates(created_by);

-- Comments
COMMENT ON COLUMN users.is_admin IS 'Whether user has admin privileges';
COMMENT ON TABLE access_certificates IS 'Access certificates required for user registration';
COMMENT ON COLUMN access_certificates.certificate_code IS 'Unique certificate code';
COMMENT ON COLUMN access_certificates.is_used IS 'Whether certificate has been used for registration';
COMMENT ON COLUMN access_certificates.used_by IS 'User ID who used this certificate';
COMMENT ON COLUMN access_certificates.expires_at IS 'Optional expiration date';

