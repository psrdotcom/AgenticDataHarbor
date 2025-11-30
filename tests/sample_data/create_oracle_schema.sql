-- Sample Oracle E-Commerce Database Schema
-- For testing DBMigration system

-- Create Customers table
CREATE TABLE customers (
    customer_id NUMBER(10) PRIMARY KEY,
    first_name VARCHAR2(50) NOT NULL,
    last_name VARCHAR2(50) NOT NULL,
    email VARCHAR2(100) UNIQUE NOT NULL,
    phone VARCHAR2(20),
    created_date DATE DEFAULT SYSDATE
);

-- Create Products table
CREATE TABLE products (
    product_id NUMBER(10) PRIMARY KEY,
    product_name VARCHAR2(100) NOT NULL,
    description CLOB,
    price NUMBER(10,2) NOT NULL,
    stock_quantity NUMBER(10) DEFAULT 0,
    category VARCHAR2(50)
);

-- Create Orders table
CREATE TABLE orders (
    order_id NUMBER(10) PRIMARY KEY,
    customer_id NUMBER(10) NOT NULL,
    order_date DATE DEFAULT SYSDATE,
    total_amount NUMBER(10,2),
    status VARCHAR2(20) DEFAULT 'PENDING',
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Create Order Items table
CREATE TABLE order_items (
    order_item_id NUMBER(10) PRIMARY KEY,
    order_id NUMBER(10) NOT NULL,
    product_id NUMBER(10) NOT NULL,
    quantity NUMBER(5) NOT NULL,
    unit_price NUMBER(10,2) NOT NULL,
    CONSTRAINT fk_orderitems_order FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_orderitems_product FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Create Addresses table
CREATE TABLE addresses (
    address_id NUMBER(10) PRIMARY KEY,
    customer_id NUMBER(10) NOT NULL,
    street_address VARCHAR2(200),
    city VARCHAR2(50),
    state VARCHAR2(50),
    postal_code VARCHAR2(20),
    country VARCHAR2(50),
    CONSTRAINT fk_addresses_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Create Reviews table
CREATE TABLE reviews (
    review_id NUMBER(10) PRIMARY KEY,
    product_id NUMBER(10) NOT NULL,
    customer_id NUMBER(10) NOT NULL,
    rating NUMBER(1) CHECK (rating BETWEEN 1 AND 5),
    review_text CLOB,
    review_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_reviews_product FOREIGN KEY (product_id) REFERENCES products(product_id),
    CONSTRAINT fk_reviews_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Create sequences
CREATE SEQUENCE customer_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE product_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE order_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE order_item_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE address_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE review_seq START WITH 1 INCREMENT BY 1;

-- Insert sample data

-- Customers
INSERT INTO customers VALUES (customer_seq.NEXTVAL, 'John', 'Doe', 'john.doe@email.com', '555-0101', SYSDATE);
INSERT INTO customers VALUES (customer_seq.NEXTVAL, 'Jane', 'Smith', 'jane.smith@email.com', '555-0102', SYSDATE);
INSERT INTO customers VALUES (customer_seq.NEXTVAL, 'Bob', 'Johnson', 'bob.johnson@email.com', '555-0103', SYSDATE);
INSERT INTO customers VALUES (customer_seq.NEXTVAL, 'Alice', 'Williams', 'alice.williams@email.com', '555-0104', SYSDATE);
INSERT INTO customers VALUES (customer_seq.NEXTVAL, 'Charlie', 'Brown', 'charlie.brown@email.com', '555-0105', SYSDATE);

-- Products
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Laptop Pro 15', 'High-performance laptop with 16GB RAM', 1299.99, 50, 'Electronics');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Wireless Mouse', 'Ergonomic wireless mouse', 29.99, 200, 'Electronics');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'USB-C Cable', '6ft USB-C charging cable', 19.99, 500, 'Accessories');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Monitor 27"', '4K UHD monitor', 449.99, 75, 'Electronics');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Keyboard Mechanical', 'RGB mechanical keyboard', 129.99, 100, 'Electronics');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Webcam HD', '1080p webcam with microphone', 79.99, 150, 'Electronics');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Desk Lamp LED', 'Adjustable LED desk lamp', 39.99, 300, 'Office');
INSERT INTO products VALUES (product_seq.NEXTVAL, 'Office Chair', 'Ergonomic office chair', 299.99, 50, 'Furniture');

-- Orders
INSERT INTO orders VALUES (order_seq.NEXTVAL, 1, SYSDATE-10, 1329.98, 'COMPLETED');
INSERT INTO orders VALUES (order_seq.NEXTVAL, 2, SYSDATE-8, 449.99, 'COMPLETED');
INSERT INTO orders VALUES (order_seq.NEXTVAL, 3, SYSDATE-5, 159.98, 'SHIPPED');
INSERT INTO orders VALUES (order_seq.NEXTVAL, 1, SYSDATE-3, 299.99, 'PENDING');
INSERT INTO orders VALUES (order_seq.NEXTVAL, 4, SYSDATE-1, 79.99, 'PROCESSING');

-- Order Items
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 1, 1, 1, 1299.99);
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 1, 2, 1, 29.99);
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 2, 4, 1, 449.99);
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 3, 5, 1, 129.99);
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 3, 2, 1, 29.99);
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 4, 8, 1, 299.99);
INSERT INTO order_items VALUES (order_item_seq.NEXTVAL, 5, 6, 1, 79.99);

-- Addresses
INSERT INTO addresses VALUES (address_seq.NEXTVAL, 1, '123 Main St', 'New York', 'NY', '10001', 'USA');
INSERT INTO addresses VALUES (address_seq.NEXTVAL, 2, '456 Oak Ave', 'Los Angeles', 'CA', '90001', 'USA');
INSERT INTO addresses VALUES (address_seq.NEXTVAL, 3, '789 Pine Rd', 'Chicago', 'IL', '60601', 'USA');
INSERT INTO addresses VALUES (address_seq.NEXTVAL, 4, '321 Elm St', 'Houston', 'TX', '77001', 'USA');
INSERT INTO addresses VALUES (address_seq.NEXTVAL, 5, '654 Maple Dr', 'Phoenix', 'AZ', '85001', 'USA');

-- Reviews
INSERT INTO reviews VALUES (review_seq.NEXTVAL, 1, 1, 5, 'Excellent laptop! Very fast and reliable.', SYSDATE-5);
INSERT INTO reviews VALUES (review_seq.NEXTVAL, 2, 1, 4, 'Good mouse, comfortable to use.', SYSDATE-5);
INSERT INTO reviews VALUES (review_seq.NEXTVAL, 4, 2, 5, 'Amazing monitor! Crystal clear display.', SYSDATE-3);
INSERT INTO reviews VALUES (review_seq.NEXTVAL, 5, 3, 4, 'Great keyboard, love the RGB lighting.', SYSDATE-2);
INSERT INTO reviews VALUES (review_seq.NEXTVAL, 6, 4, 3, 'Webcam is okay, could be better in low light.', SYSDATE-1);

COMMIT;

-- Display summary
SELECT 'Customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'Products', COUNT(*) FROM products
UNION ALL
SELECT 'Orders', COUNT(*) FROM orders
UNION ALL
SELECT 'Order Items', COUNT(*) FROM order_items
UNION ALL
SELECT 'Addresses', COUNT(*) FROM addresses
UNION ALL
SELECT 'Reviews', COUNT(*) FROM reviews;
