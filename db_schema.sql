-- ============================================================
--  Food Delivery DB — пустая схема для MS SQL Server
--  Открыть в SQL Server Management Studio 22,
--  выбрать нужный сервер и выполнить (F5 или кнопка Execute)
-- ============================================================

-- 1. Создать базу данных (если не существует)
IF NOT EXISTS (
    SELECT name FROM sys.databases WHERE name = N'food_delivery_db'
)
BEGIN
    CREATE DATABASE food_delivery_db
        COLLATE Cyrillic_General_CI_AS;   -- поддержка кириллицы
END
GO

USE food_delivery_db;
GO

-- ─────────────────────── Служебные таблицы Django ────────────────────────

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'django_migrations')
CREATE TABLE django_migrations (
    id      BIGINT        NOT NULL IDENTITY(1,1) PRIMARY KEY,
    app     NVARCHAR(255) NOT NULL,
    name    NVARCHAR(255) NOT NULL,
    applied DATETIME2     NOT NULL
);
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'auth_user')
CREATE TABLE auth_user (
    id           INT           NOT NULL IDENTITY(1,1) PRIMARY KEY,
    password     NVARCHAR(128) NOT NULL,
    last_login   DATETIME2     NULL,
    is_superuser BIT           NOT NULL DEFAULT 0,
    username     NVARCHAR(150) NOT NULL,
    first_name   NVARCHAR(150) NOT NULL DEFAULT '',
    last_name    NVARCHAR(150) NOT NULL DEFAULT '',
    email        NVARCHAR(254) NOT NULL DEFAULT '',
    is_staff     BIT           NOT NULL DEFAULT 0,
    is_active    BIT           NOT NULL DEFAULT 1,
    date_joined  DATETIME2     NOT NULL,
    CONSTRAINT UQ_auth_user_username UNIQUE (username)
);
GO

-- ─────────────────────── Предметная область ──────────────────────────────

-- Категории блюд (Пицца, Суши, Бургеры …)
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'api_v1_category')
CREATE TABLE api_v1_category (
    id          BIGINT        NOT NULL IDENTITY(1,1) PRIMARY KEY,
    name        NVARCHAR(100) NOT NULL,   -- Пицца / Суши / Бургеры
    description NVARCHAR(MAX) NOT NULL DEFAULT '',
    CONSTRAINT UQ_category_name UNIQUE (name)
);
GO

-- Рестораны-партнёры
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'api_v1_restaurant')
CREATE TABLE api_v1_restaurant (
    id         BIGINT        NOT NULL IDENTITY(1,1) PRIMARY KEY,
    name       NVARCHAR(255) NOT NULL,          -- Название ресторана
    address    NVARCHAR(500) NOT NULL,          -- Физический адрес
    phone      NVARCHAR(20)  NOT NULL DEFAULT '',
    rating     DECIMAL(3,2)  NOT NULL DEFAULT 0.00, -- 0.00–5.00
    is_open    BIT           NOT NULL DEFAULT 1,    -- открыт прямо сейчас
    created_at DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);
GO

-- Позиции меню (блюда)
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'api_v1_menuitem')
CREATE TABLE api_v1_menuitem (
    id            BIGINT        NOT NULL IDENTITY(1,1) PRIMARY KEY,
    name          NVARCHAR(255) NOT NULL,          -- Название блюда
    description   NVARCHAR(MAX) NOT NULL DEFAULT '',
    price         DECIMAL(8,2)  NOT NULL,          -- Цена в рублях
    weight_grams  INT           NULL,              -- Вес порции, г
    is_available  BIT           NOT NULL DEFAULT 1,
    created_at    DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    restaurant_id BIGINT        NOT NULL,
    category_id   BIGINT        NULL,

    CONSTRAINT FK_menuitem_restaurant
        FOREIGN KEY (restaurant_id) REFERENCES api_v1_restaurant(id)
        ON DELETE CASCADE,

    CONSTRAINT FK_menuitem_category
        FOREIGN KEY (category_id) REFERENCES api_v1_category(id)
        ON DELETE SET NULL
);
GO

-- Заказы клиентов
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'api_v1_order')
CREATE TABLE api_v1_order (
    id               BIGINT        NOT NULL IDENTITY(1,1) PRIMARY KEY,
    delivery_address NVARCHAR(500) NOT NULL,   -- Адрес доставки
    -- Статус: pending | confirmed | cooking | delivering | delivered | cancelled
    status           NVARCHAR(20)  NOT NULL DEFAULT 'pending',
    total_price      DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    comment          NVARCHAR(MAX) NOT NULL DEFAULT '',
    created_at       DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    updated_at       DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    customer_id      INT           NULL,       -- NULL = анонимный / гость
    restaurant_id    BIGINT        NOT NULL,

    CONSTRAINT FK_order_customer
        FOREIGN KEY (customer_id) REFERENCES auth_user(id)
        ON DELETE SET NULL,

    CONSTRAINT FK_order_restaurant
        FOREIGN KEY (restaurant_id) REFERENCES api_v1_restaurant(id)
        ON DELETE CASCADE,

    CONSTRAINT CHK_order_status CHECK (
        status IN ('pending','confirmed','cooking','delivering','delivered','cancelled')
    )
);
GO

-- Позиции внутри заказа
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'api_v1_orderitem')
CREATE TABLE api_v1_orderitem (
    id           BIGINT       NOT NULL IDENTITY(1,1) PRIMARY KEY,
    quantity     INT          NOT NULL DEFAULT 1 CHECK (quantity > 0),
    unit_price   DECIMAL(8,2) NOT NULL,   -- цена на момент оформления заказа
    order_id     BIGINT       NOT NULL,
    menu_item_id BIGINT       NOT NULL,

    CONSTRAINT FK_orderitem_order
        FOREIGN KEY (order_id) REFERENCES api_v1_order(id)
        ON DELETE CASCADE,

    CONSTRAINT FK_orderitem_menuitem
        FOREIGN KEY (menu_item_id) REFERENCES api_v1_menuitem(id)
        ON DELETE NO ACTION   -- нельзя удалить блюдо, пока есть заказы с ним
);
GO

-- Отзывы на рестораны (анонимные и авторизованные)
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'api_v1_review')
CREATE TABLE api_v1_review (
    id            BIGINT        NOT NULL IDENTITY(1,1) PRIMARY KEY,
    rating        SMALLINT      NOT NULL DEFAULT 5,   -- 1–5
    text          NVARCHAR(MAX) NOT NULL,
    created_at    DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    restaurant_id BIGINT        NOT NULL,
    author_id     INT           NULL,   -- NULL = анонимный отзыв

    CONSTRAINT FK_review_restaurant
        FOREIGN KEY (restaurant_id) REFERENCES api_v1_restaurant(id)
        ON DELETE CASCADE,

    CONSTRAINT FK_review_author
        FOREIGN KEY (author_id) REFERENCES auth_user(id)
        ON DELETE SET NULL,

    CONSTRAINT CHK_review_rating CHECK (rating BETWEEN 1 AND 5)
);
GO

-- ─────────────────────── Индексы ─────────────────────────────────────────

CREATE INDEX IDX_menuitem_restaurant ON api_v1_menuitem (restaurant_id);
CREATE INDEX IDX_menuitem_category   ON api_v1_menuitem (category_id);
CREATE INDEX IDX_order_customer      ON api_v1_order    (customer_id);
CREATE INDEX IDX_order_restaurant    ON api_v1_order    (restaurant_id);
CREATE INDEX IDX_order_status        ON api_v1_order    (status);
CREATE INDEX IDX_review_restaurant   ON api_v1_review   (restaurant_id);
GO

-- ─────────────────────── Проверка ────────────────────────────────────────
-- После выполнения скрипта выполните этот SELECT, чтобы убедиться,
-- что все 7 таблиц созданы:
SELECT TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;
GO
