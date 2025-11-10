CREATE DATABASE SE_DB;

USE SE_DB;

CREATE TABLE products (
    `Prod Name` VARCHAR(255) NOT NULL,
    `Prod ID` VARCHAR(10) PRIMARY KEY,
    `Manufacturer Name` VARCHAR(255) NOT NULL,
    `Manufactured Date` DATE,
    `Expiry Date` DATE,
    `Stocking Date` DATE,
    `MRP` DECIMAL(10, 2),
    `Price` DECIMAL(10, 2),
    `Quantity` INT,
    `Transaction Date` DATE,
    `Stock` INT
);

INSERT INTO products (`Prod Name`, `Prod ID`, `Manufacturer Name`, `Manufactured Date`, `Expiry Date`, `Stocking Date`, `MRP`, `Price`, `Quantity`, `Transaction Date`, `Stock`) VALUES
('Organic Green Tea', 'OGT-001', 'Nature''s Bounty', '2024-01-15', '2026-01-15', '2024-01-22', 12.99, 12.34, 150, '2025-03-14', 142),
('Whole Wheat Bread', 'WWB-002', 'Golden Grains Co.', '2025-09-10', '2025-10-25', '2025-09-15', 3.49, 3.32, 200, '2025-10-15', 185),
('Skimmed Milk', 'SKM-003', 'Dairy Fresh Ltd.', '2025-08-20', '2026-02-20', '2025-08-25', 4.99, 4.74, 180, '2025-10-22', 165),
('Premium Coffee Beans', 'PCB-004', 'Mountain Roasters', '2024-05-12', '2025-11-12', '2024-05-18', 24.99, 23.74, 120, '2025-09-08', 98),
('Greek Yogurt', 'GRY-005', 'Valley Dairy', '2025-09-25', '2025-11-25', '2025-10-02', 5.49, 5.22, 220, '2025-10-20', 201),
('Cheddar Cheese', 'CHC-006', 'Farmhouse Cheese Co.', '2025-07-14', '2026-01-14', '2025-07-20', 8.99, 8.54, 140, '2025-10-10', 128),
('Brown Rice', 'BRR-007', 'Harvest Mills', '2024-03-08', '2025-09-08', '2024-03-15', 6.99, 6.64, 250, '2025-08-25', 230),
('Olive Oil', 'OLO-008', 'Mediterranean Gold', '2024-11-22', '2026-11-22', '2024-11-28', 15.99, 15.19, 100, '2025-10-05', 89),
('Pasta Penne', 'PAS-009', 'Italian Kitchen', '2024-06-18', '2026-06-18', '2024-06-25', 4.49, 4.26, 280, '2025-09-18', 265),
('Tomato Ketchup', 'TMK-010', 'Red Table Foods', '2025-02-10', '2026-08-10', '2025-02-17', 3.99, 3.79, 190, '2025-10-12', 175),
('Orange Juice', 'ORJ-011', 'Fresh Valley', '2025-10-01', '2025-11-15', '2025-10-08', 6.49, 6.17, 160, '2025-10-25', 152),
('Almond Butter', 'ALB-012', 'Nutty Naturals', '2024-12-05', '2026-06-05', '2024-12-12', 18.99, 18.05, 85, '2025-10-20', 78),
('Chicken Breast', 'CHB-013', 'Poultry Prime', '2025-10-15', '2025-11-30', '2025-10-20', 12.99, 12.34, 95, '2025-10-26', 88),
('Salmon Fillet', 'SAF-014', 'Ocean Harvest', '2025-10-18', '2025-11-18', '2025-10-24', 22.99, 21.84, 70, '2025-10-27', 65),
('Granola Cereal', 'GRC-015', 'Morning Bliss', '2024-08-30', '2025-08-30', '2024-09-05', 7.99, 7.59, 200, '2025-10-01', 182),
('Potato Chips', 'POC-016', 'Crispy Snacks Inc.', '2025-07-20', '2026-01-20', '2025-07-26', 2.99, 2.84, 300, '2025-10-18', 278),
('Bottled Water', 'BOW-017', 'Pure Spring', '2025-08-15', '2027-08-15', '2025-08-22', 2.49, 2.37, 275, '2025-10-22', 260),
('Dark Chocolate', 'DAC-018', 'Sweet Temptations', '2024-10-10', '2025-10-10', '2024-10-18', 5.99, 5.69, 155, '2025-09-28', 140),
('Vanilla Ice Cream', 'VIC-019', 'Frozen Delights', '2025-09-05', '2026-03-05', '2025-09-12', 8.49, 8.07, 110, '2025-10-15', 98),
('Ground Beef', 'GRB-020', 'Prime Meats Co.', '2025-10-20', '2025-11-20', '2025-10-25', 14.99, 14.24, 80, '2025-10-27', 74),
('Honey', 'HON-021', 'Bee Pure', '2024-04-15', '2027-04-15', '2024-04-22', 11.99, 11.39, 130, '2025-10-10', 119),
('Green Beans', 'GRB-022', 'Garden Fresh Produce', '2025-10-22', '2025-11-22', '2025-10-27', 3.49, 3.32, 195, '2025-10-28', 195),
('Soy Sauce', 'SOY-023', 'Asian Flavors', '2025-01-08', '2027-01-08', '2025-01-15', 4.99, 4.74, 165, '2025-10-08', 152),
('Peanut Butter', 'PEB-024', 'Spread Goodness', '2024-09-12', '2026-03-12', '2024-09-19', 6.99, 6.64, 210, '2025-10-05', 195),
('Balsamic Vinegar', 'BAV-025', 'Gourmet Pantry', '2024-07-25', '2027-07-25', '2024-08-02', 13.99, 13.29, 95, '2025-09-22', 86),
('Maple Syrup', 'MAS-026', 'Canadian Harvest', '2024-11-18', '2026-11-18', '2024-11-24', 16.99, 16.14, 75, '2025-10-12', 68),
('Frozen Pizza', 'FRP-027', 'Quick Meal Foods', '2025-08-08', '2026-02-08', '2025-08-14', 9.99, 9.49, 135, '2025-10-20', 122),
('Bagels', 'BAG-028', 'Breakfast Bakery', '2025-10-10', '2025-11-10', '2025-10-16', 4.49, 4.26, 185, '2025-10-24', 172),
('Apple Juice', 'APJ-029', 'Orchard Select', '2025-09-18', '2025-12-18', '2025-09-25', 5.49, 5.22, 170, '2025-10-21', 158),
('Canned Tuna', 'CAT-030', 'Sea Catch', '2024-06-05', '2026-06-05', '2024-06-12', 3.99, 3.79, 240, '2025-10-11', 225),
('Corn Flakes', 'CRF-031', 'Breakfast Champions', '2025-05-22', '2026-05-22', '2025-05-30', 5.99, 5.69, 190, '2025-10-14', 176),
('Energy Drink', 'END-032', 'Power Boost', '2025-07-30', '2026-01-30', '2025-08-06', 2.99, 2.84, 265, '2025-10-19', 248),
('Tortilla Chips', 'TRC-033', 'Fiesta Foods', '2025-08-25', '2026-02-25', '2025-09-01', 3.49, 3.32, 230, '2025-10-16', 215),
('Sparkling Water', 'SPW-034', 'Fizzy Springs', '2025-09-12', '2027-09-12', '2025-09-18', 3.99, 3.79, 220, '2025-10-23', 205),
('Mozzarella Cheese', 'MOC-035', 'Italian Dairy', '2025-09-28', '2025-12-28', '2025-10-05', 7.99, 7.59, 145, '2025-10-26', 138),
('Strawberry Jam', 'STJ-036', 'Berry Best', '2024-12-20', '2026-12-20', '2024-12-27', 6.49, 6.17, 160, '2025-10-17', 147),
('White Bread', 'WHB-037', 'Daily Bakers', '2025-10-12', '2025-11-12', '2025-10-18', 2.99, 2.84, 205, '2025-10-25', 192),
('Coconut Milk', 'COM-038', 'Tropical Goodness', '2025-04-10', '2026-04-10', '2025-04-17', 5.49, 5.22, 125, '2025-10-09', 112),
('Bacon Strips', 'BAS-039', 'Smoky Meats', '2025-10-16', '2025-11-30', '2025-10-22', 11.99, 11.39, 90, '2025-10-27', 83),
('Black Pepper', 'BLP-040', 'Spice Route', '2024-08-15', '2027-08-15', '2024-08-22', 7.99, 7.59, 155, '2025-10-13', 142),
('Mixed Nuts', 'MXN-041', 'Healthy Snacks Co.', '2025-06-12', '2026-06-12', '2025-06-19', 14.99, 14.24, 110, '2025-10-10', 98),
('Lemonade', 'LEM-042', 'Summer Refreshers', '2025-09-20', '2025-12-20', '2025-09-27', 4.49, 4.26, 180, '2025-10-22', 167),
('Oat Milk', 'OTM-043', 'Plant Power', '2025-09-08', '2026-01-08', '2025-09-15', 6.99, 6.64, 140, '2025-10-18', 128),
('Blueberry Muffins', 'BLM-044', 'Sweet Morning', '2025-10-20', '2025-11-20', '2025-10-26', 5.99, 5.69, 100, '2025-10-27', 96),
('Mustard Sauce', 'MUS-045', 'Tangy Condiments', '2025-03-15', '2026-09-15', '2025-03-22', 3.49, 3.32, 195, '2025-10-14', 180),
('Pickles', 'PIC-046', 'Crunchy Preserves', '2024-11-08', '2026-05-08', '2024-11-15', 4.99, 4.74, 170, '2025-10-11', 158),
('Frozen Vegetables', 'FRV-047', 'Frost Garden', '2025-07-05', '2026-07-05', '2025-07-12', 6.49, 6.17, 215, '2025-10-20', 200),
('Protein Bar', 'PRB-048', 'Fit Nutrition', '2025-08-18', '2026-08-18', '2025-08-25', 2.49, 2.37, 260, '2025-10-21', 243),
('Cranberry Juice', 'CRJ-049', 'Berry Harvest', '2025-06-28', '2025-12-28', '2025-07-05', 5.99, 5.69, 150, '2025-10-15', 138),
('Hot Sauce', 'HOS-050', 'Fire Kitchen', '2024-10-22', '2026-10-22', '2024-10-29', 4.49, 4.26, 185, '2025-10-12', 172),
('Butter', 'BUT-051', 'Creamy Farms', '2025-10-08', '2025-12-08', '2025-10-14', 4.99, 4.74, 175, '2025-10-24', 162),
('Eggs', 'EGG-052', 'Happy Hens', '2025-10-18', '2025-11-18', '2025-10-23', 5.49, 5.22, 200, '2025-10-27', 188),
('Flour', 'FLR-053', 'Baking Essentials', '2024-05-20', '2025-11-20', '2024-05-27', 3.99, 3.79, 270, '2025-10-10', 252),
('Sugar', 'SUG-054', 'Sweet Supply', '2024-07-12', '2026-07-12', '2024-07-19', 2.99, 2.84, 285, '2025-10-16', 268),
('Avocados', 'AVO-055', 'Fresh Produce Co.', '2025-10-22', '2025-11-12', '2025-10-27', 6.99, 6.64, 120, '2025-10-28', 118),
('Bananas', 'BAN-056', 'Tropical Farms', '2025-10-24', '2025-11-14', '2025-10-28', 2.49, 2.37, 250, '2025-10-28', 248),
('Apples', 'APP-057', 'Orchard Valley', '2025-10-15', '2026-01-15', '2025-10-21', 4.99, 4.74, 230, '2025-10-26', 218),
('Carrots', 'CAR-058', 'Garden Roots', '2025-10-20', '2025-12-20', '2025-10-26', 2.99, 2.84, 210, '2025-10-27', 202),
('Broccoli', 'BRO-059', 'Green Valley Farms', '2025-10-21', '2025-11-21', '2025-10-27', 3.49, 3.32, 165, '2025-10-28', 163),
('Spinach', 'SPI-060', 'Leafy Greens Co.', '2025-10-23', '2025-11-13', '2025-10-28', 3.99, 3.79, 145, '2025-10-28', 144),
('Lettuce', 'LET-061', 'Fresh Leaf Farms', '2025-10-22', '2025-11-22', '2025-10-27', 2.49, 2.37, 190, '2025-10-28', 187),
('Tomatoes', 'TOM-062', 'Red Harvest', '2025-10-19', '2025-11-19', '2025-10-25', 3.99, 3.79, 200, '2025-10-27', 192),
('Cucumbers', 'CUC-063', 'Cool Greens', '2025-10-21', '2025-11-21', '2025-10-27', 2.99, 2.84, 180, '2025-10-28', 176),
('Onions', 'ONI-064', 'Farm Fresh Produce', '2025-10-10', '2026-02-10', '2025-10-16', 2.49, 2.37, 240, '2025-10-24', 228),
('Potatoes', 'POT-065', 'Earth Harvest', '2025-10-12', '2026-03-12', '2025-10-18', 3.49, 3.32, 260, '2025-10-25', 246),
('Bell Peppers', 'BEP-066', 'Rainbow Garden', '2025-10-20', '2025-11-20', '2025-10-26', 4.99, 4.74, 155, '2025-10-27', 148),
('Garlic', 'GAR-067', 'Spice Fields', '2025-09-15', '2026-03-15', '2025-09-22', 3.99, 3.79, 175, '2025-10-20', 162),
('Mushrooms', 'MUS-068', 'Forest Harvest', '2025-10-22', '2025-11-12', '2025-10-27', 5.49, 5.22, 130, '2025-10-28', 127),
('Lemons', 'LEM-069', 'Citrus Grove', '2025-10-18', '2026-01-18', '2025-10-24', 3.49, 3.32, 195, '2025-10-27', 185),
('Limes', 'LIM-070', 'Citrus Farm', '2025-10-17', '2026-01-17', '2025-10-23', 3.49, 3.32, 185, '2025-10-26', 176),
('Grapes', 'GRP-071', 'Vineyard Select', '2025-10-20', '2025-11-20', '2025-10-26', 5.99, 5.69, 140, '2025-10-27', 133),
('Oranges', 'ORA-072', 'Sunny Citrus', '2025-10-14', '2026-01-14', '2025-10-20', 4.49, 4.26, 220, '2025-10-25', 208),
('Pears', 'PEA-073', 'Orchard Premium', '2025-10-16', '2026-01-16', '2025-10-22', 4.99, 4.74, 165, '2025-10-26', 157),
('Pineapple', 'PIN-074', 'Tropical Select', '2025-10-19', '2025-12-19', '2025-10-25', 6.99, 6.64, 95, '2025-10-27', 90),
('Watermelon', 'WAT-075', 'Summer Harvest', '2025-10-21', '2025-11-21', '2025-10-27', 8.99, 8.54, 80, '2025-10-28', 78),
('Cantaloupe', 'CAN-076', 'Melon Fields', '2025-10-20', '2025-11-20', '2025-10-26', 5.99, 5.69, 105, '2025-10-27', 101),
('Strawberries', 'STR-077', 'Berry Farm', '2025-10-23', '2025-11-13', '2025-10-28', 6.49, 6.17, 115, '2025-10-28', 113),
('Raspberries', 'RAS-078', 'Wild Berry Co.', '2025-10-22', '2025-11-12', '2025-10-27', 7.99, 7.59, 85, '2025-10-28', 83),
('Blueberries', 'BLU-079', 'Berry Best Farms', '2025-10-23', '2025-11-13', '2025-10-28', 7.49, 7.12, 95, '2025-10-28', 93),
('Blackberries', 'BLA-080', 'Forest Berry', '2025-10-22', '2025-11-12', '2025-10-27', 7.99, 7.59, 75, '2025-10-28', 73),
('Cherries', 'CHE-081', 'Cherry Valley', '2025-10-20', '2025-11-20', '2025-10-26', 8.99, 8.54, 70, '2025-10-27', 67),
('Peaches', 'PEA-082', 'Stone Fruit Farm', '2025-10-18', '2025-11-18', '2025-10-24', 5.49, 5.22, 125, '2025-10-26', 119),
('Nectarines', 'NEC-083', 'Summer Stone Fruits', '2025-10-19', '2025-11-19', '2025-10-25', 5.49, 5.22, 110, '2025-10-27', 105),
('Plums', 'PLU-084', 'Orchard Harvest', '2025-10-17', '2025-11-17', '2025-10-23', 4.99, 4.74, 135, '2025-10-26', 128),
('Kiwi', 'KIW-085', 'Tropical Imports', '2025-10-15', '2026-01-15', '2025-10-21', 6.99, 6.64, 100, '2025-10-25', 95),
('Mango', 'MAN-086', 'Exotic Fruits', '2025-10-16', '2025-12-16', '2025-10-22', 7.99, 7.59, 90, '2025-10-26', 85),
('Papaya', 'PAP-087', 'Tropical Paradise', '2025-10-18', '2025-12-18', '2025-10-24', 6.49, 6.17, 85, '2025-10-27', 81),
('Green Tea Bags', 'GTB-088', 'Tea Garden', '2024-09-05', '2026-09-05', '2024-09-12', 9.99, 9.49, 160, '2025-10-15', 148),
('Black Tea Bags', 'BTB-089', 'Premium Tea Co.', '2024-08-20', '2026-08-20', '2024-08-27', 8.99, 8.54, 175, '2025-10-18', 162),
('Instant Coffee', 'INC-090', 'Quick Brew', '2025-02-14', '2026-08-14', '2025-02-21', 12.99, 12.34, 140, '2025-10-12', 128),
('Hot Chocolate Mix', 'HCM-091', 'Cozy Drinks', '2024-11-30', '2026-05-30', '2024-12-07', 7.99, 7.59, 150, '2025-10-16', 138),
('Coconut Water', 'COW-092', 'Island Refreshers', '2025-08-28', '2026-02-28', '2025-09-04', 4.49, 4.26, 165, '2025-10-20', 153),
('Ginger Ale', 'GIA-093', 'Fizzy Beverages', '2025-09-10', '2026-09-10', '2025-09-17', 3.49, 3.32, 210, '2025-10-22', 196),
('Cola', 'COL-094', 'Classic Soda Co.', '2025-07-22', '2026-07-22', '2025-07-29', 2.99, 2.84, 280, '2025-10-19', 263),
('Iced Tea', 'ICT-095', 'Cool Refreshers', '2025-09-05', '2026-01-05', '2025-09-12', 3.99, 3.79, 195, '2025-10-21', 182),
('Sports Drink', 'SPD-096', 'Athlete''s Choice', '2025-08-12', '2026-08-12', '2025-08-19', 3.49, 3.32, 225, '2025-10-17', 210),
('Protein Shake', 'PRS-097', 'Muscle Fuel', '2025-09-18', '2026-03-18', '2025-09-25', 6.99, 6.64, 125, '2025-10-20', 115),
('Almond Milk', 'ALM-098', 'Nut Harvest', '2025-09-22', '2026-01-22', '2025-09-29', 5.99, 5.69, 155, '2025-10-23', 144),
('Rice Milk', 'RIM-099', 'Grain Goodness', '2025-09-15', '2026-01-15', '2025-09-22', 5.49, 5.22, 135, '2025-10-21', 125),
('Soy Milk', 'SOM-100', 'Bean Pure', '2025-09-20', '2026-01-20', '2025-09-27', 4.99, 4.74, 170, '2025-10-22', 158);

SELECT * FROM PRODUCTS;

CREATE VIEW vw_product_shelf_life AS
SELECT
    `Prod ID` AS SKU,
    `Prod Name` AS ProductName,
    `Expiry Date` AS ExpiryDate
FROM products;

CREATE USER 'perishables_management'@'localhost' IDENTIFIED BY 'SoftwareEngineering';
GRANT ALL PRIVILEGES ON SE_DB.vw_product_shelf_life TO 'perishables_management'@'localhost';
FLUSH PRIVILEGES;

CREATE OR REPLACE VIEW vw_product_shelf_life_with_price AS
SELECT
    `Prod ID`       AS SKU,
    `Prod Name`     AS ProductName,
    `Price`         AS Price,
    `Expiry Date`   AS ExpiryDate
FROM products;

GRANT ALL PRIVILEGES ON SE_DB.vw_product_shelf_life_with_price TO 'perishables_management'@'localhost';
FLUSH PRIVILEGES;

CREATE OR REPLACE VIEW vw_product_suppliers AS
SELECT
    `Prod ID`,
    `Prod Name`,
    `Manufacturer Name`
FROM
    products;

GRANT SELECT ON SE_DB.vw_product_suppliers TO 'perishables_management'@'localhost';
FLUSH PRIVILEGES;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(200),
    phone VARCHAR(20),
    password VARCHAR(500),
    role VARCHAR(50)
);
INSERT INTO users (username, password, role) VALUES 
('Admin', 'password', 'manager'), 
('cust', 'password', 'staff'),
('test_staff', 'password', 'staff');

-- Create sales table (from your sales_orders_transaction_tables.sql)
CREATE TABLE sales (
    sale_id INT NOT NULL,
    product_id VARCHAR(10) NOT NULL,
    quantity_sold INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_value DECIMAL(10, 2) NOT NULL,
    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    customer_type VARCHAR(50),
    payment_method VARCHAR(50),
    sold_by VARCHAR(50),
    id INT AUTO_INCREMENT PRIMARY KEY,
    subtotal DECIMAL(10,2),
    discount_applied DECIMAL(10,2),
    tax_collected DECIMAL(10,2),
    final_total DECIMAL(10,2),
    discount_percent DECIMAL(5,2),
    FOREIGN KEY (product_id) REFERENCES products(`Prod ID`),
    FOREIGN KEY (sold_by) REFERENCES users(username)
);

-- Insert sales data
INSERT INTO sales (sale_id, product_id, quantity_sold, unit_price, total_value, sale_date, customer_type, payment_method, sold_by) VALUES
(1, 'ALB-012', 5, 18.05, 90.25, '2025-11-01 10:30:00', 'Walk-in', 'Cash', 'Admin'),
(2, 'ALM-098', 10, 5.69, 56.90, '2025-11-01 11:45:00', 'Online', 'UPI', 'Admin'),
(3, 'APJ-029', 8, 5.22, 41.76, '2025-11-01 14:20:00', 'Walk-in', 'Card', 'cust'),
(4, 'APP-057', 15, 4.74, 71.10, '2025-11-02 09:15:00', 'Corporate', 'Credit', 'Admin'),
(5, 'AVO-055', 6, 6.64, 39.84, '2025-11-02 10:30:00', 'Walk-in', 'Cash', 'Admin'),
(6, 'BAG-028', 12, 4.26, 51.12, '2025-11-02 15:45:00', 'Online', 'UPI', 'cust'),
(7, 'BAN-056', 20, 2.37, 47.40, '2025-11-03 08:30:00', 'Walk-in', 'Card', 'Admin'),
(8, 'BAS-039', 7, 11.39, 79.73, '2025-11-03 11:00:00', 'Corporate', 'Credit', 'Admin'),
(9, 'BAV-025', 4, 13.29, 53.16, '2025-11-03 13:20:00', 'Walk-in', 'Cash', 'cust'),
(10, 'BEP-066', 9, 4.74, 42.66, '2025-11-04 09:45:00', 'Online', 'UPI', 'Admin'),
(11, 'BLA-080', 5, 7.59, 37.95, '2025-11-04 12:30:00', 'Walk-in', 'Card', 'Admin'),
(12, 'BLM-044', 8, 5.69, 45.52, '2025-11-04 14:15:00', 'Corporate', 'Credit', 'cust'),
(13, 'BLP-040', 6, 7.59, 45.54, '2025-11-05 10:00:00', 'Walk-in', 'Cash', 'Admin'),
(14, 'BLU-079', 7, 7.12, 49.84, '2025-11-05 11:30:00', 'Online', 'UPI', 'Admin'),
(15, 'BOW-017', 25, 2.37, 59.25, '2025-11-05 13:45:00', 'Walk-in', 'Card', 'cust'),
(16, 'BRO-059', 10, 3.32, 33.20, '2025-11-06 09:20:00', 'Corporate', 'Credit', 'Admin'),
(17, 'BTB-089', 8, 8.54, 68.32, '2025-11-06 11:00:00', 'Walk-in', 'Cash', 'Admin'),
(18, 'BUT-051', 12, 4.74, 56.88, '2025-11-06 14:30:00', 'Online', 'UPI', 'cust'),
(19, 'CAN-076', 4, 5.69, 22.76, '2025-11-07 10:15:00', 'Walk-in', 'Card', 'Admin');

-- Create waste tables
CREATE TABLE waste_causes (cause_id INT PRIMARY KEY, cause_name VARCHAR(100));
INSERT INTO waste_causes VALUES (1, 'Expired'), (2, 'Damaged'), (3, 'Spoiled'), (4, 'Other');

CREATE TABLE waste_log (
    waste_id INT AUTO_INCREMENT PRIMARY KEY,
    `Prod ID` VARCHAR(10),
    quantity_wasted INT,
    unit_cost DECIMAL(10, 2),
    total_value DECIMAL(10, 2),
    waste_cause_id INT,
    waste_date DATE,
    expiry_date DATE,
    logged_by VARCHAR(50),
    logged_at DATETIME,
    notes TEXT,
    FOREIGN KEY (`Prod ID`) REFERENCES products(`Prod ID`),
    FOREIGN KEY (waste_cause_id) REFERENCES waste_causes(cause_id)
);

-- Insert waste data
INSERT INTO waste_log (waste_id, `Prod ID`, quantity_wasted, unit_cost, total_value, waste_cause_id, waste_date, expiry_date, logged_by, logged_at, notes) VALUES
(1, 'ALB-012', 10, 18.05, 180.50, 2, '2025-11-04', '2026-06-05', 'admin', '2025-11-04 08:52:39', 'due to earthquake'),
(2, 'ALB-012', 10, 18.05, 180.50, 2, '2025-11-04', '2026-06-05', 'admin', '2025-11-04 08:54:14', 'due to earthquake'),
(3, 'BAN-056', 10, 2.37, 23.70, 3, '2025-11-04', '2025-11-14', 'admin', '2025-11-04 09:11:26', NULL),
(4, 'ALM-098', 5, 5.69, 28.45, 4, '2025-11-04', '2026-01-22', 'admin', '2025-11-04 09:13:49', '-'),
(17, 'BAG-028', 3, 4.26, 12.78, 2, '2025-11-10', '2025-12-05', 'test_staff', '2025-11-10 00:50:25', '-'),
(18, 'BAG-028', 2, 4.26, 8.52, 3, '2025-11-10', '2025-11-10', 'test_staff', '2025-11-10 00:52:24', '-');

-- Create the application user with its password
CREATE USER 'pms_user'@'localhost' IDENTIFIED BY 'Legendary101#';

-- Grant this user all privileges on the SE_DB database
GRANT ALL PRIVILEGES ON SE_DB.* TO 'pms_user'@'localhost';

-- Apply the changes
FLUSH PRIVILEGES;