-- inventory_management_schema.sql
-- Database schema for B2B Inventory Management System

CREATE TABLE Company (
    company_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL UNIQUE,
    address VARCHAR(255)
);

CREATE TABLE Warehouse (
    warehouse_id INT PRIMARY KEY AUTO_INCREMENT,
    company_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    FOREIGN KEY (company_id) REFERENCES Company(company_id)
);

CREATE TABLE Product (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    sku VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(255),
    description TEXT,
    price DECIMAL(10, 2),
    is_bundle BOOLEAN DEFAULT FALSE
);

CREATE TABLE Inventory (
    inventory_id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    warehouse_id INT NOT NULL,
    quantity INT DEFAULT 0,
    UNIQUE (product_id, warehouse_id),
    FOREIGN KEY (product_id) REFERENCES Product(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES Warehouse(warehouse_id)
);

CREATE TABLE InventoryChange (
    change_id INT PRIMARY KEY AUTO_INCREMENT,
    inventory_id INT NOT NULL,
    change_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    change_type ENUM('addition', 'removal', 'sale', 'adjustment') NOT NULL,
    quantity_changed INT NOT NULL,
    note TEXT,
    FOREIGN KEY (inventory_id) REFERENCES Inventory(inventory_id)
);

CREATE TABLE Supplier (
    supplier_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255),
    phone VARCHAR(50)
);

CREATE TABLE SupplierProduct (
    supplier_product_id INT PRIMARY KEY AUTO_INCREMENT,
    supplier_id INT NOT NULL,
    product_id INT NOT NULL,
    supplier_sku VARCHAR(100),
    supplier_price DECIMAL(10, 2),
    FOREIGN KEY (supplier_id) REFERENCES Supplier(supplier_id),
    FOREIGN KEY (product_id) REFERENCES Product(product_id)
);

CREATE TABLE ProductBundle (
    bundle_id INT PRIMARY KEY AUTO_INCREMENT,
    parent_product_id INT NOT NULL,
    component_product_id INT NOT NULL,
    quantity INT NOT NULL,
    FOREIGN KEY (parent_product_id) REFERENCES Product(product_id),
    FOREIGN KEY (component_product_id) REFERENCES Product(product_id)
);
