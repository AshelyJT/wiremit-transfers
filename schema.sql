DROP TABLE IF EXISTS transfers;
DROP TABLE IF EXISTS recipients;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE recipients (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    full_name VARCHAR(120) NOT NULL,
    account_number VARCHAR(50) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE transfers (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    recipient_id INT NOT NULL REFERENCES recipients(id) ON DELETE RESTRICT,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount >= 10.00 AND amount <= 1000.00),
    fee NUMERIC(12, 2) NOT NULL CHECK (fee >= 2.00),
    total NUMERIC(12, 2) NOT NULL CHECK (total > 0),
    status VARCHAR(20) NOT NULL CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3 Customers
INSERT INTO customers (full_name, email) VALUES
    ('Tariro Moyo', 'tariro.moyo@example.com'),
    ('Farai Sibanda', 'farai.sibanda@example.com'),
    ('Rudo Chikwanha', 'rudo.chikwanha@example.com');

-- 4 Recipients
INSERT INTO recipients (customer_id, full_name, account_number) VALUES
    (1, 'Tatenda Moyo', 'ACC-1001'),
    (1, 'Nyasha Dube', 'ACC-1002'),
    (2, 'Chipo Ndlovu', 'ACC-2001'),
    (3, 'Kundai Zhou', 'ACC-3001');

-- 10 Transfers (mix of statuses and dates; Customer 3 has none)
INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1, 100.00, 3.00, 103.00, 'PENDING', NOW() - INTERVAL '3 hours'),
    (1, 2, 50.00, 2.00, 52.00, 'PENDING', NOW() - INTERVAL '15 minutes'),
    (1, 1, 200.00, 6.00, 206.00, 'PAID', NOW() - INTERVAL '1 day'),
    (1, 2, 66.67, 2.00, 68.67, 'PAID', NOW() - INTERVAL '2 days'),
    (2, 3, 500.00, 15.00, 515.00, 'PAID', NOW() - INTERVAL '1 day'),
    (2, 3, 150.00, 4.50, 154.50, 'PAID', NOW() - INTERVAL '3 days'),
    (1, 1, 80.00, 2.40, 82.40, 'FAILED', NOW() - INTERVAL '4 days'),
    (2, 3, 120.00, 3.60, 123.60, 'CANCELLED', NOW() - INTERVAL '2 days'),
    (1, 1, 300.00, 9.00, 309.00, 'PAID', DATE_TRUNC('month', NOW()) - INTERVAL '5 days'),
    (2, 3, 250.00, 7.50, 257.50, 'PAID', DATE_TRUNC('month', NOW()) - INTERVAL '10 days');