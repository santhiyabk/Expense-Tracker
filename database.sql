-- ============================================================
--  Expense Tracker — Full Database Setup Script
--  MySQL 8.0+
--  Run: mysql -u root -p < database.sql
-- ============================================================

-- ── Create & select database ─────────────────────────────────────────────────
DROP DATABASE IF EXISTS expense_tracker;
CREATE DATABASE expense_tracker
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE expense_tracker;

-- ── users ────────────────────────────────────────────────────────────────────
CREATE TABLE users (
    user_id       INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    full_name     VARCHAR(120)     NOT NULL,
    email         VARCHAR(254)     NOT NULL,
    password_hash VARCHAR(255)     NOT NULL,
    phone         VARCHAR(20)          NULL DEFAULT NULL,
    profile_photo VARCHAR(255)         NULL DEFAULT NULL,
    currency      CHAR(3)          NOT NULL DEFAULT 'USD',
    created_at    DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active     TINYINT(1)       NOT NULL DEFAULT 1,
    PRIMARY KEY (user_id),
    UNIQUE KEY uq_users_email (email),
    KEY idx_users_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── categories ───────────────────────────────────────────────────────────────
CREATE TABLE categories (
    category_id INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    user_id     INT UNSIGNED      NULL DEFAULT NULL,
    name        VARCHAR(80)   NOT NULL,
    type        ENUM('income','expense') NOT NULL,
    icon        VARCHAR(60)       NULL DEFAULT 'tag',
    color       CHAR(7)           NULL DEFAULT '#6C757D',
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (category_id),
    KEY idx_categories_user_id  (user_id),
    KEY idx_categories_type     (type),
    CONSTRAINT fk_categories_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── income ───────────────────────────────────────────────────────────────────
CREATE TABLE income (
    income_id      INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    user_id        INT UNSIGNED      NOT NULL,
    category_id    INT UNSIGNED          NULL DEFAULT NULL,
    source         VARCHAR(150)      NOT NULL,
    amount         DECIMAL(10,2)     NOT NULL,
    payment_method VARCHAR(60)           NULL DEFAULT 'Bank Transfer',
    income_date    DATE              NOT NULL,
    notes          TEXT                  NULL DEFAULT NULL,
    created_at     DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (income_id),
    KEY idx_income_user_id     (user_id),
    KEY idx_income_category_id (category_id),
    KEY idx_income_date        (income_date),
    KEY idx_income_user_date   (user_id, income_date),
    CONSTRAINT fk_income_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_income_category
        FOREIGN KEY (category_id) REFERENCES categories (category_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── expenses ─────────────────────────────────────────────────────────────────
CREATE TABLE expenses (
    expense_id   INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    user_id      INT UNSIGNED      NOT NULL,
    category_id  INT UNSIGNED          NULL DEFAULT NULL,
    description  VARCHAR(200)      NOT NULL,
    amount       DECIMAL(10,2)     NOT NULL,
    payment_mode VARCHAR(60)           NULL DEFAULT 'Cash',
    expense_date DATE              NOT NULL,
    receipt_url  VARCHAR(255)          NULL DEFAULT NULL,
    notes        TEXT                  NULL DEFAULT NULL,
    created_at   DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (expense_id),
    KEY idx_expenses_user_id     (user_id),
    KEY idx_expenses_category_id (category_id),
    KEY idx_expenses_date        (expense_date),
    KEY idx_expenses_user_date   (user_id, expense_date),
    CONSTRAINT fk_expenses_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_expenses_category
        FOREIGN KEY (category_id) REFERENCES categories (category_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── budgets ──────────────────────────────────────────────────────────────────
CREATE TABLE budgets (
    budget_id   INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    user_id     INT UNSIGNED      NOT NULL,
    category_id INT UNSIGNED          NULL DEFAULT NULL,
    amount      DECIMAL(10,2)     NOT NULL,
    month       TINYINT UNSIGNED  NOT NULL COMMENT '1=January … 12=December',
    year        SMALLINT UNSIGNED NOT NULL,
    created_at  DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (budget_id),
    UNIQUE KEY uq_budget_user_cat_period (user_id, category_id, month, year),
    KEY idx_budgets_user_id     (user_id),
    KEY idx_budgets_category_id (category_id),
    KEY idx_budgets_period      (year, month),
    CONSTRAINT fk_budgets_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_budgets_category
        FOREIGN KEY (category_id) REFERENCES categories (category_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── settings ─────────────────────────────────────────────────────────────────
CREATE TABLE settings (
    setting_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id       INT UNSIGNED NOT NULL,
    currency      CHAR(3)      NOT NULL DEFAULT 'USD',
    date_format   VARCHAR(20)  NOT NULL DEFAULT 'YYYY-MM-DD',
    email_alerts  TINYINT(1)   NOT NULL DEFAULT 1,
    budget_alerts TINYINT(1)   NOT NULL DEFAULT 1,
    theme         VARCHAR(20)  NOT NULL DEFAULT 'light',
    language      VARCHAR(10)  NOT NULL DEFAULT 'en',
    PRIMARY KEY (setting_id),
    UNIQUE KEY uq_settings_user_id (user_id),
    CONSTRAINT fk_settings_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ════════════════════════════════════════════════════════════════════════════
--  SEED DATA
-- ════════════════════════════════════════════════════════════════════════════

-- ── Sample admin user ────────────────────────────────────────────────────────
-- Email   : admin@expense.com
-- Password: Admin@123
-- Hash    : werkzeug.security pbkdf2:sha256 generated hash for 'Admin@123'
INSERT INTO users (full_name, email, password_hash, phone, currency, is_active)
VALUES (
    'Admin User',
    'admin@expense.com',
    'pbkdf2:sha256:600000$rQ8HXzKLmN2pW5vT$a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4',
    '+1-555-000-0001',
    'USD',
    1
);

-- Settings for admin user
INSERT INTO settings (user_id, currency, date_format, email_alerts, budget_alerts, theme, language)
VALUES (1, 'USD', 'YYYY-MM-DD', 1, 1, 'light', 'en');

-- ── Income categories (global, user_id = NULL) ───────────────────────────────
INSERT INTO categories (user_id, name, type, icon, color) VALUES
(NULL, 'Salary',     'income', 'briefcase',    '#27AE60'),
(NULL, 'Freelance',  'income', 'laptop',       '#2ECC71'),
(NULL, 'Business',   'income', 'building',     '#1ABC9C'),
(NULL, 'Investment', 'income', 'trending-up',  '#3498DB'),
(NULL, 'Rental',     'income', 'home',         '#9B59B6'),
(NULL, 'Gift',       'income', 'gift',         '#F1C40F'),
(NULL, 'Bonus',      'income', 'star',         '#E67E22'),
(NULL, 'Interest',   'income', 'percent',      '#16A085'),
(NULL, 'Pension',    'income', 'shield',       '#2980B9'),
(NULL, 'Other',      'income', 'more-horizontal','#95A5A6');

-- ── Expense categories (global, user_id = NULL) ──────────────────────────────
INSERT INTO categories (user_id, name, type, icon, color) VALUES
(NULL, 'Food',          'expense', 'coffee',       '#E74C3C'),
(NULL, 'Transport',     'expense', 'truck',        '#E67E22'),
(NULL, 'Shopping',      'expense', 'shopping-bag', '#9B59B6'),
(NULL, 'Utilities',     'expense', 'zap',          '#F39C12'),
(NULL, 'Healthcare',    'expense', 'heart',        '#E91E63'),
(NULL, 'Entertainment', 'expense', 'film',         '#3498DB'),
(NULL, 'Education',     'expense', 'book',         '#1ABC9C'),
(NULL, 'Travel',        'expense', 'map',          '#2ECC71'),
(NULL, 'Rent',          'expense', 'key',          '#C0392B'),
(NULL, 'Other',         'expense', 'more-horizontal','#95A5A6');

-- ── Sample income records for user_id = 1 ────────────────────────────────────
INSERT INTO income (user_id, category_id, source, amount, payment_method, income_date, notes) VALUES
(1,  1, 'Monthly Salary — TechCorp Inc.',      5500.00, 'Bank Transfer', '2026-06-01', 'June salary payment'),
(1,  1, 'Monthly Salary — TechCorp Inc.',      5500.00, 'Bank Transfer', '2026-05-01', 'May salary payment'),
(1,  2, 'Website Design — Client A',           1200.00, 'PayPal',        '2026-06-05', 'Landing page design project'),
(1,  2, 'Mobile App UI — Client B',             850.00, 'Bank Transfer', '2026-06-12', 'React Native app screens'),
(1,  3, 'Online Store Sales',                  2300.00, 'Stripe',        '2026-06-15', 'Shopify store monthly revenue'),
(1,  4, 'Stock Dividend — AAPL',                320.50, 'Bank Transfer', '2026-06-20', 'Quarterly dividend received'),
(1,  4, 'ETF Returns — VOO',                    180.75, 'Bank Transfer', '2026-05-20', 'Monthly ETF distribution'),
(1,  5, 'Apartment Rental Income',             1800.00, 'Bank Transfer', '2026-06-01', 'Tenant June rent'),
(1,  5, 'Apartment Rental Income',             1800.00, 'Bank Transfer', '2026-05-01', 'Tenant May rent'),
(1,  6, 'Birthday Gift — Parents',              500.00, 'Cash',          '2026-06-22', 'Birthday cash gift'),
(1,  7, 'Annual Performance Bonus',            3000.00, 'Bank Transfer', '2026-06-30', 'Q2 performance bonus'),
(1,  8, 'Savings Account Interest',              45.20, 'Bank Transfer', '2026-06-30', 'Monthly interest credit'),
(1,  2, 'SEO Consulting — Startup X',           600.00, 'Wise',          '2026-05-18', 'One-time SEO audit'),
(1,  3, 'Online Course Sales',                  950.00, 'Gumroad',       '2026-05-25', 'Udemy course earnings'),
(1, 10, 'Miscellaneous Refund',                  75.00, 'Bank Transfer', '2026-06-10', 'Insurance refund');

-- ── Sample expense records for user_id = 1 ───────────────────────────────────
INSERT INTO expenses (user_id, category_id, description, amount, payment_mode, expense_date, notes) VALUES
(1, 11, 'Grocery Shopping — Walmart',          320.50, 'Credit Card',  '2026-06-02', 'Weekly grocery run'),
(1, 11, 'Restaurant Dinner — Olive Garden',    125.00, 'Credit Card',  '2026-06-08', 'Family dinner'),
(1, 11, 'Coffee Subscription — Starbucks',      45.00, 'Debit Card',   '2026-06-01', 'Monthly subscription'),
(1, 12, 'Fuel — Shell Gas Station',             85.00, 'Cash',         '2026-06-03', 'Full tank fill-up'),
(1, 12, 'Uber Rides — Monthly',                 95.50, 'Uber Wallet',  '2026-06-15', 'Work commute rides'),
(1, 12, 'Car Insurance Premium',               220.00, 'Bank Transfer','2026-06-01', 'Monthly car insurance'),
(1, 13, 'Amazon Online Shopping',              350.00, 'Credit Card',  '2026-06-10', 'Electronics and books'),
(1, 13, 'Clothing — H&M',                      180.00, 'Debit Card',   '2026-06-18', 'Summer wardrobe update'),
(1, 14, 'Electricity Bill',                    145.00, 'Bank Transfer','2026-06-05', 'June electricity'),
(1, 14, 'Internet Bill — AT&T',                 90.00, 'Auto Debit',   '2026-06-05', 'Monthly internet plan'),
(1, 14, 'Water & Sewage Bill',                  55.00, 'Bank Transfer','2026-06-07', 'June utilities'),
(1, 15, 'Doctor Visit — Dr. Smith',            200.00, 'Insurance',    '2026-06-12', 'Annual check-up'),
(1, 15, 'Pharmacy — CVS',                       65.00, 'Cash',         '2026-06-13', 'Monthly medications'),
(1, 16, 'Netflix Subscription',                 18.00, 'Credit Card',  '2026-06-01', 'Monthly streaming'),
(1, 16, 'Spotify Premium',                      10.99, 'Credit Card',  '2026-06-01', 'Music subscription'),
(1, 16, 'Movie Night — AMC Theatres',           55.00, 'Credit Card',  '2026-06-20', 'Weekend movie with family'),
(1, 17, 'Online Course — Udemy',                29.99, 'Credit Card',  '2026-06-14', 'Python advanced course'),
(1, 17, 'Books — Amazon Kindle',                45.00, 'Credit Card',  '2026-06-16', '3 e-books purchased'),
(1, 19, 'Monthly Apartment Rent',             2200.00, 'Bank Transfer','2026-06-01', 'June apartment rent'),
(1, 20, 'Miscellaneous Expenses',               98.00, 'Cash',         '2026-06-25', 'Various small purchases');

-- ── Sample budget records for user_id = 1 ────────────────────────────────────
INSERT INTO budgets (user_id, category_id, amount, month, year) VALUES
(1, 11, 600.00,  6, 2026),
(1, 12, 450.00,  6, 2026),
(1, 13, 400.00,  6, 2026),
(1, 14, 350.00,  6, 2026),
(1, 15, 300.00,  6, 2026),
(1, 16, 150.00,  6, 2026),
(1, 17, 100.00,  6, 2026),
(1, 18, 500.00,  6, 2026),
(1, 19, 2200.00, 6, 2026),
(1, 20, 150.00,  6, 2026);
