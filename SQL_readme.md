-- 手机销售管理系统数据库设计
进入数据库容器的方法是：
docker run --name opengauss --privileged=true -d -e GS_PASSWORD=Abcd@1234 -p 8888:5432 opengauss:7.0.0-rc1
登入数据库的方法是：
docker exec -it opengauss bash -c "su - omm -c 'gsql -d postgres -p 5432'"

##注意opengauss数据不支持omm用户直接连接，并且opengauss中表名和属性名是默认小写的
下述内容中已经定义应用程序连接的专用用户
-- 创建应用程序专用用户
CREATE USER app_user WITH PASSWORD 'App@1234';

-- 授予连接权限
GRANT CONNECT ON DATABASE postgres TO app_user;

-- 授予所有表的权限
GRANT USAGE ON SCHEMA public TO app_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO app_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO app_user;

-- 设置默认权限，使未来创建的表也自动授权给app_user
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT ALL PRIVILEGES ON TABLES TO app_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT ALL PRIVILEGES ON SEQUENCES TO app_user;
$$

此外，这个用户表user只用户进行简单的登入操作，不和手机销售管理系统的核心部分进行交互，只是登入后会跳转到核心部分
-- 创建用户表（不进行密码哈希处理，不推荐）
CREATE TABLE Users (
    UserID SERIAL PRIMARY KEY,
    Username VARCHAR(50) UNIQUE NOT NULL,
    Password VARCHAR(100) NOT NULL -
);

-- 插入用户数据
INSERT INTO Users (Username, Password)
VALUES
('admin', 'admin123'),
('user', 'user123');

-- 基于 OpenGauss 数据库，包含表结构、视图、触发器、存储过程和示例查询

-- 创建品牌表
CREATE TABLE Brand (
BrandID SERIAL PRIMARY KEY,
BrandName VARCHAR(100) UNIQUE NOT NULL,
Manufacturer VARCHAR(100) NOT NULL,
IsFamous BOOLEAN NOT NULL,
FoundingYear INTEGER CHECK (FoundingYear > 1800 AND FoundingYear <= EXTRACT(YEAR FROM CURRENT_DATE)),
Logo BYTEA
);

-- 创建手机表
CREATE TABLE Phone (
PhoneID SERIAL PRIMARY KEY,
Model VARCHAR(100) NOT NULL,
Price NUMERIC(10,2) NOT NULL CHECK (Price >= 0),
LaunchDate DATE NOT NULL,
BrandID INTEGER NOT NULL,
Photo BYTEA,
FOREIGN KEY (BrandID) REFERENCES Brand(BrandID),
UNIQUE (BrandID, Model)
);

-- 创建客户表，修改 Email 和 PhoneNumber 为 BYTEA
CREATE TABLE Customer (
CustomerID SERIAL PRIMARY KEY,
Name VARCHAR(100) NOT NULL,
Gender CHAR(1) CHECK (Gender IN ('M', 'F', 'O')),
PhoneNumber VARCHAR,  
 Email VARCHAR UNIQUE,  
 IsVIP BOOLEAN NOT NULL DEFAULT FALSE
);

-- 创建订单表
CREATE TABLE SalesOrder (
OrderID SERIAL PRIMARY KEY,
CustomerID INTEGER NOT NULL,
OrderDate DATE NOT NULL DEFAULT CURRENT_DATE,
TotalAmount NUMERIC(10,2) NOT NULL CHECK (TotalAmount >= 0),
FOREIGN KEY (CustomerID) REFERENCES Customer(CustomerID)
);

-- 创建订单详情表
CREATE TABLE OrderDetail (
OrderID INTEGER NOT NULL,
PhoneID INTEGER NOT NULL,
Quantity INTEGER NOT NULL CHECK (Quantity > 0),
UnitPrice NUMERIC(10,2) NOT NULL CHECK (UnitPrice >= 0),
PRIMARY KEY (OrderID, PhoneID),
FOREIGN KEY (OrderID) REFERENCES SalesOrder(OrderID),
FOREIGN KEY (PhoneID) REFERENCES Phone(PhoneID)
);

-- 创建视图：手机与品牌信息
CREATE VIEW PhoneWithBrand AS
SELECT p.PhoneID, p.Model, p.Price, p.LaunchDate, b.BrandName, b.Manufacturer
FROM Phone p JOIN Brand b ON p.BrandID = b.BrandID;

-- 创建视图：客户订单信息
CREATE VIEW CustomerOrders AS
SELECT c.CustomerID, c.Name, o.OrderID, o.OrderDate, o.TotalAmount
FROM Customer c JOIN SalesOrder o ON c.CustomerID = o.CustomerID;

-- 创建索引以优化性能
CREATE INDEX idx_phone_brandid ON Phone(BrandID);
CREATE INDEX idx_orderdetail_orderid ON OrderDetail(OrderID);

-- 触发器函数：更新订单总金额
CREATE OR REPLACE FUNCTION update_total_amount()
RETURNS TRIGGER AS $$
BEGIN
UPDATE SalesOrder
SET TotalAmount = (SELECT SUM(Quantity \* UnitPrice) FROM OrderDetail WHERE OrderID = NEW.OrderID)
WHERE OrderID = NEW.OrderID;
RETURN NEW;
END;

$$
LANGUAGE plpgsql;


-- 触发器：在订单详情插入后更新订单总金额
CREATE TRIGGER after_orderdetail_insert
AFTER INSERT ON OrderDetail
FOR EACH ROW
EXECUTE FUNCTION update_total_amount();

-- 触发器函数：检查手机上市日期
CREATE OR REPLACE FUNCTION check_launch_date()
RETURNS TRIGGER AS
$$

BEGIN
IF NEW.LaunchDate > CURRENT_DATE THEN
RAISE EXCEPTION '上市日期不能为未来日期';
END IF;
RETURN NEW;
END;

$$
LANGUAGE plpgsql;

-- 触发器：在插入手机前检查上市日期
CREATE TRIGGER before_phone_insert
BEFORE INSERT ON Phone
FOR EACH ROW
EXECUTE FUNCTION check_launch_date();

-- 存储过程：下订单
CREATE OR REPLACE PROCEDURE place_order(
    p_customer_id INTEGER,
    p_phone_id INTEGER,
    p_quantity INTEGER,
    p_unit_price NUMERIC
)
LANGUAGE plpgsql
AS
$$

DECLARE
v_order_id INTEGER;
BEGIN
INSERT INTO SalesOrder (CustomerID, OrderDate, TotalAmount)
VALUES (p_customer_id, CURRENT_DATE, p_quantity \* p_unit_price)
RETURNING OrderID INTO v_order_id;

    INSERT INTO OrderDetail (OrderID, PhoneID, Quantity, UnitPrice)
    VALUES (v_order_id, p_phone_id, p_quantity, p_unit_price);

END;

$$
;
-- 存储过程：按品牌查询手机
CREATE OR REPLACE PROCEDURE get_phones_by_brand(
    p_brand_name VARCHAR,
    OUT p_result REFCURSOR
)
LANGUAGE plpgsql
AS
$$

BEGIN
OPEN p_result FOR
SELECT p.PhoneID, p.Model, p.Price, p.LaunchDate
FROM Phone p JOIN Brand b ON p.BrandID = b.BrandID
WHERE b.BrandName = p_brand_name;
END;
$$
;

-- 存储过程：更新VIP状态
CREATE OR REPLACE PROCEDURE update_vip_status()
LANGUAGE plpgsql
AS
$$

BEGIN
UPDATE Customer c
SET IsVIP = TRUE
WHERE (SELECT SUM(o.TotalAmount) FROM SalesOrder o WHERE o.CustomerID = c.CustomerID) > 1000;
END;

$$
;

-- 创建视图：手机与品牌信息
CREATE VIEW PhoneWithBrand AS
SELECT p.PhoneID, p.Model, p.Price, p.LaunchDate, b.BrandName, b.Manufacturer
FROM Phone p JOIN Brand b ON p.BrandID = b.BrandID;

-- 创建视图：客户订单信息
CREATE VIEW CustomerOrders AS
SELECT c.CustomerID, c.Name, o.OrderID, o.OrderDate, o.TotalAmount
FROM Customer c JOIN SalesOrder o ON c.CustomerID = o.CustomerID;


-- 启用pgcrypto扩展用于加密
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 插入品牌数据（Logo为空）
INSERT INTO Brand (BrandName, Manufacturer, IsFamous, FoundingYear, Logo)
VALUES
('Apple', 'Apple Inc.', TRUE, 1976, NULL),
('Samsung', 'Samsung Electronics', TRUE, 1969, NULL),
('Xiaomi', 'Xiaomi Corporation', FALSE, 2010, NULL),
('Huawei', 'Huawei Technologies', TRUE, 1987, NULL);

-- 插入手机数据（Photo为空）
INSERT INTO Phone (Model, Price, LaunchDate, BrandID, Photo)
VALUES
('iPhone 13', 999.00, '2021-09-24', 1, NULL),
('iPhone 14', 1099.00, '2022-09-16', 1, NULL),
('Galaxy S22', 799.00, '2022-02-09', 2, NULL),
('Galaxy Z Flip4', 999.00, '2022-08-19', 2, NULL),
('Mi 11', 699.00, '2021-01-01', 3, NULL),
('Mi 12', 799.00, '2022-01-01', 3, NULL),
('Mate 40', 1099.00, '2020-10-22', 4, NULL),
('P50', 899.00, '2021-07-29', 4, NULL);

-- 插入客户数据（Email 和 PhoneNumber 使用 OpenGauss 内建加密函数）
INSERT INTO Customer (Name, Gender, PhoneNumber, Email, IsVIP)
VALUES
('John Doe', 'M', gs_encrypt_aes128('1234567890', 'MyKey123!'), gs_encrypt_aes128('john.doe@example.com', 'MyKey123!'), FALSE),
('Jane Smith', 'F', gs_encrypt_aes128('0987654321', 'MyKey123!'), gs_encrypt_aes128('jane.smith@example.com', 'MyKey123!'), TRUE),
('Alice Johnson', 'F', gs_encrypt_aes128('1122334455', 'MyKey123!'), gs_encrypt_aes128('alice.johnson@example.com', 'MyKey123!'), FALSE),
('Bob Brown', 'M', gs_encrypt_aes128('9988776655', 'MyKey123!'), gs_encrypt_aes128('bob.brown@example.com', 'MyKey123!'), TRUE);

-- 插入订单数据（TotalAmount初始为0，触发器更新）
INSERT INTO SalesOrder (CustomerID, OrderDate, TotalAmount)
VALUES
(1, '2023-01-15', 0),
(2, '2023-02-20', 0),
(3, '2023-03-10', 0),
(4, '2023-04-05', 0),
(1, '2023-05-01', 0);

-- 插入订单详情数据（触发器自动更新TotalAmount）
INSERT INTO OrderDetail (OrderID, PhoneID, Quantity, UnitPrice)
VALUES
(1, 1, 2, 999.00),  -- Order 1: 2 x iPhone 13
(1, 2, 1, 1099.00), -- Order 1: 1 x iPhone 14
(2, 3, 1, 799.00),  -- Order 2: 1 x Galaxy S22
(3, 5, 3, 699.00),  -- Order 3: 3 x Mi 11
(4, 7, 1, 1099.00), -- Order 4: 1 x Mate 40
(5, 4, 1, 999.00),  -- Order 5: 1 x Galaxy Z Flip4
(5, 6, 2, 799.00),  -- Order 5: 2 x Mi 12
(5, 8, 1, 899.00);  -- Order 5: 1 x P50






