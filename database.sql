-- ===================== DATABASE CREATION =====================
CREATE DATABASE IF NOT EXISTS cruise_management;
USE cruise_management;

-- ===================== TABLES =====================

-- Admin Login Table
CREATE TABLE IF NOT EXISTS admin_login (
    id VARCHAR(50) PRIMARY KEY,
    password VARCHAR(255) NOT NULL
);

-- Sample admin (plain password for now)
INSERT INTO admin_login (id, password) VALUES ('admin', 'admin123');

-- Passenger Registration Table
CREATE TABLE IF NOT EXISTS register (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255)
);

-- Passenger Details Table
CREATE TABLE IF NOT EXISTS passenger (
    passenger_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    passport_number VARCHAR(20) UNIQUE,
    country VARCHAR(100),
    phone_number VARCHAR(20),
    gender VARCHAR(10)
);

-- Port Table
CREATE TABLE IF NOT EXISTS port (
    port_id INT AUTO_INCREMENT PRIMARY KEY,
    port_name VARCHAR(100) NOT NULL,
    country VARCHAR(100)
);

-- Cruise Table
CREATE TABLE IF NOT EXISTS cruise (
    cruise_id INT AUTO_INCREMENT PRIMARY KEY,
    cruisename VARCHAR(100) NOT NULL,
    departure_port_id INT,
    arrival_port_id INT,
    departure_date DATE,
    arrival_date DATE,
    duration_of_days INT,
    cost DECIMAL(10,2),
    FOREIGN KEY (departure_port_id) REFERENCES port(port_id),
    FOREIGN KEY (arrival_port_id) REFERENCES port(port_id)
);

-- Booking Table
CREATE TABLE IF NOT EXISTS booking (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT,
    cruise_id INT,
    booking_date DATE NOT NULL,
    num_passengers INT NOT NULL DEFAULT 1,
    total_amount DECIMAL(10,2),
    payment_method ENUM('UPI','Credit Card','Debit Card') NOT NULL,
    status ENUM('PENDING','CONFIRMED','CANCELLED') NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (passenger_id) REFERENCES passenger(passenger_id),
    FOREIGN KEY (cruise_id) REFERENCES cruise(cruise_id)
);

-- Feedback Table
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT,
    feedback TEXT,
    rating INT,
    FOREIGN KEY (passenger_id) REFERENCES passenger(passenger_id)
);

-- ===================== SAMPLE DATA =====================

-- Sample Ports
INSERT INTO port (port_name, country) VALUES
('Port of Miami', 'USA'),
('Port of Barcelona', 'Spain'),
('Port of Singapore', 'Singapore');

-- Sample Cruises
INSERT INTO cruise (cruisename, departure_port_id, arrival_port_id, departure_date, arrival_date, duration_of_days, cost)
VALUES
('Caribbean Explorer', 1, 2, '2025-10-10', '2025-10-17', 7, 1200.00),
('Mediterranean Delight', 2, 3, '2025-11-05', '2025-11-12', 7, 1500.00);

-- Sample Passenger
INSERT INTO passenger (name, passport_number, country, phone_number, gender)
VALUES ('John Doe', 'P1234567', 'USA', '1234567890', 'Male');

-- Sample Registration (login credentials)
INSERT INTO register (name, email, password)
VALUES ('John Doe', 'john@example.com', '$2b$12$examplehashedpassword');
