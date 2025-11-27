-- Migration: Add transcriptions table
-- This migration adds transcriptions table for storing processed transcriptions

CREATE TABLE IF NOT EXISTS transcriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    filename VARCHAR(500),
    s3_key VARCHAR(500),
    file_size BIGINT,
    duration INTEGER,  -- Duration in seconds
    raw_transcription TEXT,  -- Raw transcription from Vosk
    processed_transcription TEXT,  -- Processed transcription from LLM
    extraction_info TEXT,  -- JSON with information about what to extract
    status VARCHAR(50) DEFAULT 'pending',  -- pending, processing, completed, failed
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indices
CREATE INDEX IF NOT EXISTS idx_transcriptions_user_id ON transcriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_transcriptions_status ON transcriptions(status);
CREATE INDEX IF NOT EXISTS idx_transcriptions_created_at ON transcriptions(created_at DESC);

-- Comments
COMMENT ON TABLE transcriptions IS 'Stored transcriptions with LLM processing';
COMMENT ON COLUMN transcriptions.raw_transcription IS 'Raw transcription from Vosk';
COMMENT ON COLUMN transcriptions.processed_transcription IS 'Processed and formatted transcription from LLM';
COMMENT ON COLUMN transcriptions.extraction_info IS 'JSON with information about what to extract from transcription';
COMMENT ON COLUMN transcriptions.status IS 'Processing status: pending, processing, completed, failed';

