-- ============================================================================
-- init.sql — Datos dummy de demostración comercial para PYMEs (v1.0.0)
--
-- Se ejecuta automáticamente la primera vez que arranca el contenedor
-- `postgres` del entorno demo (docker-compose.demo.yml). Contiene esquema y
-- datos de ejemplo de stock, pedidos y facturas para demostraciones comerciales.
-- ============================================================================

CREATE TABLE IF NOT EXISTS stock (
    product_code  VARCHAR(20)     PRIMARY KEY,
    product_name  VARCHAR(120)    NOT NULL,
    category      VARCHAR(60)     NOT NULL,
    quantity      INTEGER         NOT NULL CHECK (quantity >= 0),
    unit_price    NUMERIC(12, 2)  NOT NULL CHECK (unit_price >= 0),
    supplier      VARCHAR(120)    NOT NULL
);

CREATE TABLE IF NOT EXISTS pedidos (
    order_id     SERIAL          PRIMARY KEY,
    customer     VARCHAR(120)    NOT NULL,
    product_code VARCHAR(20)     NOT NULL REFERENCES stock(product_code),
    quantity     INTEGER         NOT NULL CHECK (quantity > 0),
    order_date   DATE            NOT NULL DEFAULT CURRENT_DATE,
    status       VARCHAR(20)     NOT NULL DEFAULT 'pendiente'
);

CREATE TABLE IF NOT EXISTS facturas (
    invoice_id   SERIAL          PRIMARY KEY,
    order_id     INTEGER         REFERENCES pedidos(order_id),
    customer     VARCHAR(120)    NOT NULL,
    total_amount NUMERIC(12, 2)  NOT NULL CHECK (total_amount >= 0),
    vat          NUMERIC(12, 2)  NOT NULL DEFAULT 0 CHECK (vat >= 0),
    issue_date   DATE            NOT NULL DEFAULT CURRENT_DATE,
    status       VARCHAR(20)     NOT NULL DEFAULT 'emitida'
);

-- ----------------------------------------------------------------------------
-- Datos de ejemplo: stock
-- ----------------------------------------------------------------------------
INSERT INTO stock (product_code, product_name, category, quantity, unit_price, supplier) VALUES
    ('STK-001', 'Aceite de oliva virgen extra 5L', 'Alimentación', 240, 28.50, 'Mayorista del Sur'),
    ('STK-002', 'Café molido 1kg',                'Alimentación', 180, 12.90, 'Mayorista del Sur'),
    ('STK-003', 'Vino tinto Rioja 0,75L',        'Bebidas',      320,  9.75, 'Distribuciones Norte SL'),
    ('STK-004', 'Agua mineral 1,5L (pack 24)',   'Bebidas',      150,  5.60, 'Distribuciones Norte SL'),
    ('STK-005', 'Detergente 3L',                  'Limpieza',      96,  7.20, 'Logística Express'),
    ('STK-006', 'Papel A4 500 uds',               'Papelería',    500,  4.85, 'Suministros Industriales'),
    ('STK-007', 'Tóner impresora láser',          'Electrónica',   60, 45.00, 'Suministros Industriales'),
    ('STK-008', 'Auriculares USB',                'Electrónica',  120, 18.30, 'Logística Express')
ON CONFLICT (product_code) DO NOTHING;

-- ----------------------------------------------------------------------------
-- Datos de ejemplo: pedidos
-- ----------------------------------------------------------------------------
INSERT INTO pedidos (order_id, customer, product_code, quantity, order_date, status) VALUES
    (1,  'Panadería San José',     'STK-001', 40,  DATE '2026-11-03', 'entregado'),
    (2,  'Cafetería La Plaza',     'STK-002', 25,  DATE '2026-11-05', 'entregado'),
    (3,  'Restaurante El Rincón',  'STK-003', 60,  DATE '2026-11-10', 'entregado'),
    (4,  'Hotel Bahía Norte',      'STK-004', 90,  DATE '2026-11-14', 'enviado'),
    (5,  'Gimnasio FitLife',       'STK-005', 30,  DATE '2026-11-18', 'pendiente'),
    (6,  'Oficinas Comerciales SL','STK-006', 120, DATE '2026-11-20', 'entregado'),
    (7,  'Consultora Digital',     'STK-007', 12,  DATE '2026-11-25', 'enviado'),
    (8,  'CEIP Los Robles',        'STK-006', 80,  DATE '2026-11-28', 'pendiente'),
    (9,  'Tienda TechZone',        'STK-008', 45,  DATE '2026-12-02', 'enviado'),
    (10, 'Panadería San José',     'STK-002', 15,  DATE '2026-12-05', 'pendiente')
ON CONFLICT (order_id) DO NOTHING;

-- ----------------------------------------------------------------------------
-- Datos de ejemplo: facturas (IVA 21 %)
-- ----------------------------------------------------------------------------
INSERT INTO facturas (invoice_id, order_id, customer, total_amount, vat, issue_date, status) VALUES
    (1,  1,  'Panadería San José',      1140.00, 239.40, DATE '2026-11-04', 'pagada'),
    (2,  2,  'Cafetería La Plaza',       322.50,  67.73, DATE '2026-11-06', 'pagada'),
    (3,  3,  'Restaurante El Rincón',    585.00, 122.85, DATE '2026-11-11', 'pagada'),
    (4,  4,  'Hotel Bahía Norte',        504.00, 105.84, DATE '2026-11-15', 'pendiente'),
    (5,  5,  'Gimnasio FitLife',         216.00,  45.36, DATE '2026-11-19', 'pendiente'),
    (6,  6,  'Oficinas Comerciales SL',  582.00, 122.22, DATE '2026-11-21', 'pagada'),
    (7,  7,  'Consultora Digital',       540.00, 113.40, DATE '2026-11-26', 'pendiente'),
    (8,  8,  'CEIP Los Robles',          388.00,  81.48, DATE '2026-11-29', 'pendiente'),
    (9,  9,  'Tienda TechZone',          823.50, 172.94, DATE '2026-12-03', 'pagada'),
    (10, 10, 'Panadería San José',       193.50,  40.64, DATE '2026-12-06', 'pendiente')
ON CONFLICT (invoice_id) DO NOTHING;
