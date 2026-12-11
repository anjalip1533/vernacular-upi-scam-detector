-- PostgreSQL / SQLite Database Schema for Vernacular UPI & Voice Scam Detection System
CREATE TABLE IF NOT EXISTS scan_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_text TEXT NOT NULL,
    input_type VARCHAR(20) DEFAULT 'SMS',
    is_scam BOOLEAN NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    confidence_score REAL NOT NULL,
    matched_keywords TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample initial audit logs
INSERT INTO scan_logs (message_text, input_type, is_scam, risk_level, confidence_score, matched_keywords)
VALUES 
('Aapke khate mein Rs 15000 credit hone wale hain receive karne ke liye UPI PIN daalein', 'SMS', 1, 'HIGH RISK', 94.5, 'pin, upi pin'),
('Rs. 1,250.00 credited to your A/c XX8910 via UPI from Rahul Sharma', 'SMS', 0, 'SAFE', 4.2, 'None');
