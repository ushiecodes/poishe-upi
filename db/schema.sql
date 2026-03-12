-- Poishe UPI - Database Schema
-- Run this once to initialize the database

CREATE DATABASE IF NOT EXISTS poishe_upi;
USE poishe_upi;

CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    upi_id      VARCHAR(11) NOT NULL UNIQUE,   -- format: 'AB 82 1D 13'
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(15),
    upi_pin     VARCHAR(255) NOT NULL,          -- bcrypt hashed
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bank_accounts (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL UNIQUE,            -- 1 account per user
    balance     DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS transactions (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    sender_upi      VARCHAR(11) NOT NULL,
    receiver_upi    VARCHAR(11) NOT NULL,
    amount          DECIMAL(12, 2) NOT NULL,
    status          ENUM('SUCCESS', 'FAILED') NOT NULL DEFAULT 'SUCCESS',
    note            VARCHAR(255),
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for fast lookups
CREATE INDEX idx_sender   ON transactions(sender_upi);
CREATE INDEX idx_receiver ON transactions(receiver_upi);
