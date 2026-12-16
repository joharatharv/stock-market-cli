CREATE TABLE addresses (
  street VARCHAR(255) NOT NULL,
  city VARCHAR(255) NOT NULL,
  state VARCHAR(255) NOT NULL,
  country VARCHAR(255) NOT NULL,
  postal_code VARCHAR(255) NOT NULL,
  PRIMARY KEY (street, city, state)
);

CREATE TABLE stock_exchange (
  exchange_id INT NOT NULL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  market_type VARCHAR(255) NOT NULL,
  street VARCHAR(255) NOT NULL,
  city VARCHAR(255) NOT NULL,
  state VARCHAR(255) NOT NULL,
  UNIQUE (street),
  FOREIGN KEY (street, city, state) REFERENCES addresses(street, city, state)
);

CREATE TABLE broker (
  broker_id INT NOT NULL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  license VARCHAR(255) NOT NULL,
  firm VARCHAR(255) NOT NULL,
  commission_rate DECIMAL(10, 2) NOT NULL,
  s_broker_id INT,
  exchange_id INT NOT NULL,
  FOREIGN KEY (s_broker_id) REFERENCES broker(broker_id),
  FOREIGN KEY (exchange_id) REFERENCES stock_exchange(exchange_id)
);

CREATE TABLE investor (
  investor_id INT NOT NULL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  account_type VARCHAR(255) NOT NULL,
  broker_id INT NOT NULL,
  FOREIGN KEY (broker_id) REFERENCES broker(broker_id)
);

CREATE TABLE portfolio_ages (
  creation_day INT NOT NULL,
  creation_month INT NOT NULL,
  creation_year INT NOT NULL,
  age INT NOT NULL,
  PRIMARY KEY (creation_day, creation_month, creation_year)
);

CREATE TABLE portfolio (
  portfolio_id INT NOT NULL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  value DECIMAL(10, 2) NOT NULL,
  creation_day INT NOT NULL,
  creation_month INT NOT NULL,
  creation_year INT NOT NULL,
  investor_id INT NOT NULL,
  FOREIGN KEY (creation_day, creation_month, creation_year) REFERENCES portfolio_ages(creation_day, creation_month, creation_year),
  FOREIGN KEY (investor_id) REFERENCES investor(investor_id)
);

CREATE TABLE price_per_vols (
  price DECIMAL(10, 2) NOT NULL,
  volume INT NOT NULL,
  price_per_vol DECIMAL(10, 2) NOT NULL,
  PRIMARY KEY (price, volume)
);

CREATE TABLE stock (
  stock_id INT NOT NULL PRIMARY KEY,
  price DECIMAL(10, 2) NOT NULL,
  volume INT NOT NULL,
  FOREIGN KEY (price, volume) REFERENCES price_per_vols(price, volume)
);

CREATE TABLE company (
  company_id INT NOT NULL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  ceo VARCHAR(255) NOT NULL,
  market_cap DECIMAL(15, 2) NOT NULL,
  stock_symbol VARCHAR(255) NOT NULL UNIQUE,
  sector VARCHAR(255) NOT NULL,
  stock_id INT NOT NULL,
  FOREIGN KEY (stock_id) REFERENCES stock(stock_id)
);

CREATE TABLE funds (
  institution_no INT NOT NULL PRIMARY KEY,
  fund_size DECIMAL(15, 2) NOT NULL
);

CREATE TABLE institutional_trader (
  broker_id INT NOT NULL PRIMARY KEY,
  registration_no VARCHAR(255) NOT NULL,
  institution_no INT NOT NULL,
  FOREIGN KEY (broker_id) REFERENCES broker(broker_id),
  FOREIGN KEY (institution_no) REFERENCES funds(institution_no)
);

CREATE TABLE price_ranges (
  lowest_p DECIMAL(10, 2) NOT NULL,
  highest_p DECIMAL(10, 2) NOT NULL,
  p_range DECIMAL(10, 2) NOT NULL,
  PRIMARY KEY (lowest_p, highest_p)
);

CREATE TABLE stock_price_history (
  year INT NOT NULL,
  month INT NOT NULL,
  day INT NOT NULL,
  comp_id INT NOT NULL,
  opening_p DECIMAL(10, 2) NOT NULL,
  closing_p DECIMAL(10, 2) NOT NULL,
  lowest_p DECIMAL(10, 2) NOT NULL,
  highest_p DECIMAL(10, 2) NOT NULL,
  vol INT NOT NULL,
  PRIMARY KEY (year, month, day, comp_id),
  FOREIGN KEY (comp_id) REFERENCES company(company_id),
  FOREIGN KEY (lowest_p, highest_p) REFERENCES price_ranges(lowest_p, highest_p)
);

CREATE TABLE portfolio_assets (
  portfolio_id INT NOT NULL,
  stock_symbol VARCHAR(255) NOT NULL,
  quantity_held INT NOT NULL,
  avg_buy_price DECIMAL(10, 2) NOT NULL,
  updated_year INT NOT NULL,
  updated_month INT NOT NULL,
  updated_day INT NOT NULL,
  PRIMARY KEY (portfolio_id, stock_symbol),
  FOREIGN KEY (portfolio_id) REFERENCES portfolio(portfolio_id),
  FOREIGN KEY (stock_symbol) REFERENCES company(stock_symbol)
);

CREATE TABLE stock_company_lists (
  exchange_id INT NOT NULL,
  company_id INT NOT NULL,
  listing_year INT NOT NULL,
  listing_month INT NOT NULL,
  listing_day INT NOT NULL,
  PRIMARY KEY (exchange_id, company_id),
  FOREIGN KEY (exchange_id) REFERENCES stock_exchange(exchange_id),
  FOREIGN KEY (company_id) REFERENCES company(company_id)
);

CREATE TABLE company_investors (
  investor_id INT NOT NULL,
  company_id INT NOT NULL,
  investment_year INT NOT NULL,
  investment_month INT NOT NULL,
  investment_day INT NOT NULL,
  PRIMARY KEY (investor_id, company_id),
  FOREIGN KEY (investor_id) REFERENCES investor(investor_id),
  FOREIGN KEY (company_id) REFERENCES company(company_id)
);

CREATE TABLE phone_numbers (
  investor_id INT NOT NULL,
  phone_number VARCHAR(255) NOT NULL,
  PRIMARY KEY (investor_id, phone_number),
  FOREIGN KEY (investor_id) REFERENCES investor(investor_id)
);

CREATE TABLE licenses (
  broker_id INT NOT NULL,
  license_name VARCHAR(255) NOT NULL,
  PRIMARY KEY (broker_id, license_name),
  FOREIGN KEY (broker_id) REFERENCES broker(broker_id)
);

CREATE TABLE predictions (
  investor_id INT NOT NULL,
  stock_exchange_id INT NOT NULL,
  company_id INT NOT NULL,
  PRIMARY KEY (investor_id, stock_exchange_id, company_id),
  FOREIGN KEY (investor_id) REFERENCES investor(investor_id),
  FOREIGN KEY (stock_exchange_id) REFERENCES stock_exchange(exchange_id),
  FOREIGN KEY (company_id) REFERENCES company(company_id)
);

INSERT INTO addresses (street, city, state, country, postal_code)
VALUES 
('123 Wall Street', 'New York', 'NY', 'USA', '10005'),
('456 Dalal Street', 'Mumbai', 'MH', 'India', '400001'),
('789 Bay Street', 'Toronto', 'ON', 'Canada', 'M5J2X5');

INSERT INTO stock_exchange (exchange_id, name, market_type, street, city, state)
VALUES 
(1, 'NYSE', 'Equity', '123 Wall Street', 'New York', 'NY'),
(2, 'BSE', 'Equity', '456 Dalal Street', 'Mumbai', 'MH'),
(3, 'TSX', 'Equity', '789 Bay Street', 'Toronto', 'ON');

INSERT INTO broker (broker_id, name, license, firm, commission_rate, s_broker_id, exchange_id)
VALUES 
(1, 'John Doe', 'BRK-123', 'Alpha Brokers', 1.5, NULL, 1),
(2, 'Amit Patel', 'BRK-456', 'Beta Brokers', 2.0, 1, 2),
(3, 'Emily Clark', 'BRK-789', 'Gamma Brokers', 1.2, NULL, 3);

INSERT INTO investor (investor_id, name, email, account_type, broker_id)
VALUES 
(1, 'Alice Johnson', 'alice.johnson@example.com', 'Individual', 1),
(2, 'Rahul Sharma', 'rahul.sharma@example.com', 'Individual', 2),
(3, 'Sofia Martinez', 'sofia.martinez@example.com', 'Corporate', 3);

INSERT INTO portfolio_ages (creation_day, creation_month, creation_year, age)
VALUES 
(1, 1, 2020, 4),
(15, 6, 2018, 6),
(30, 9, 2021, 3);

INSERT INTO portfolio (portfolio_id, name, value, creation_day, creation_month, creation_year, investor_id)
VALUES 
(1, 'Growth Fund', 1000000.00, 1, 1, 2020, 1),
(2, 'Value Fund', 500000.00, 15, 6, 2018, 2),
(3, 'Balanced Fund', 750000.00, 30, 9, 2021, 3);

INSERT INTO price_per_vols (price, volume, price_per_vol)
VALUES 
(100.00, 1000, 0.10),
(200.00, 500, 0.40),
(300.00, 750, 0.40);

INSERT INTO stock (stock_id, price, volume)
VALUES 
(1, 100.00, 1000),
(2, 200.00, 500),
(3, 300.00, 750);

INSERT INTO company (company_id, name, ceo, market_cap, stock_symbol, sector, stock_id)
VALUES 
(1, 'Apple', 'Tim Cook', 2500000000000.00, 'AAPL', 'Technology', 1),
(2, 'Reliance', 'Mukesh Ambani', 200000000000.00, 'RELIANCE', 'Energy', 2),
(3, 'Shopify', 'Harley Finkelstein', 75000000000.00, 'SHOP', 'E-commerce', 3);

INSERT INTO funds (institution_no, fund_size)
VALUES 
(1, 50000000.00),
(2, 75000000.00),
(3, 100000000.00);

INSERT INTO institutional_trader (broker_id, registration_no, institution_no)
VALUES 
(1, 'REG-001', 1),
(2, 'REG-002', 2),
(3, 'REG-003', 3);

INSERT INTO price_ranges (lowest_p, highest_p, p_range)
VALUES 
(90.00, 110.00, 20.00),
(190.00, 210.00, 20.00),
(290.00, 310.00, 20.00);

INSERT INTO stock_price_history (year, month, day, comp_id, opening_p, closing_p, lowest_p, highest_p, vol)
VALUES 
(2024, 11, 1, 1, 95.00, 105.00, 90.00, 110.00, 1200),
(2024, 11, 2, 2, 195.00, 205.00, 190.00, 210.00, 800),
(2024, 11, 3, 3, 295.00, 305.00, 290.00, 310.00, 600);

INSERT INTO portfolio_assets (portfolio_id, stock_symbol, quantity_held, avg_buy_price, updated_year, updated_month, updated_day)
VALUES 
(1, 'AAPL', 50, 95.00, 2024, 10, 30),
(2, 'RELIANCE', 100, 185.00, 2024, 10, 28),
(3, 'SHOP', 75, 285.00, 2024, 10, 25);

INSERT INTO stock_company_lists (exchange_id, company_id, listing_year, listing_month, listing_day)
VALUES 
(1, 1, 1980, 12, 12),
(2, 2, 1995, 1, 1),
(3, 3, 2015, 5, 21);

INSERT INTO company_investors (investor_id, company_id, investment_year, investment_month, investment_day)
VALUES 
(1, 1, 2022, 5, 10),
(2, 2, 2023, 3, 15),
(3, 3, 2024, 7, 25);

INSERT INTO phone_numbers (investor_id, phone_number)
VALUES 
(1, '+1-555-123-4567'),
(2, '+91-98765-43210'),
(3, '+1-416-555-9876');

INSERT INTO licenses (broker_id, license_name)
VALUES 
(1, 'US Securities License'),
(2, 'India SEBI License'),
(3, 'Canadian Regulatory License');

INSERT INTO predictions (investor_id, stock_exchange_id, company_id)
VALUES 
(1, 1, 1),
(2, 2, 2),
(3, 3, 3);
