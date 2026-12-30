// ============================================================================
// init-mongo.js — Datos dummy de demostración comercial para PYMEs (v1.0.0)
//
// Se ejecuta automáticamente la primera vez que arranca el contenedor `mongo`
// del entorno demo (docker-compose.demo.yml). Crea la base `pymes_demo` y
// siembra las colecciones `stock`, `pedidos` y `facturas` con los mismos datos
// de ejemplo que el seed de PostgreSQL (scripts/init.sql).
// ============================================================================

db = db.getSiblingDB("pymes_demo");

db.stock.insertMany([
    { productCode: "STK-001", productName: "Aceite de oliva virgen extra 5L", category: "Alimentación", quantity: 240, unitPrice: 28.50, supplier: "Mayorista del Sur" },
    { productCode: "STK-002", productName: "Café molido 1kg",                category: "Alimentación", quantity: 180, unitPrice: 12.90, supplier: "Mayorista del Sur" },
    { productCode: "STK-003", productName: "Vino tinto Rioja 0,75L",         category: "Bebidas",       quantity: 320, unitPrice: 9.75,  supplier: "Distribuciones Norte SL" },
    { productCode: "STK-004", productName: "Agua mineral 1,5L (pack 24)",   category: "Bebidas",       quantity: 150, unitPrice: 5.60,  supplier: "Distribuciones Norte SL" },
    { productCode: "STK-005", productName: "Detergente 3L",                  category: "Limpieza",      quantity: 96,  unitPrice: 7.20,  supplier: "Logística Express" },
    { productCode: "STK-006", productName: "Papel A4 500 uds",               category: "Papelería",     quantity: 500, unitPrice: 4.85,  supplier: "Suministros Industriales" },
    { productCode: "STK-007", productName: "Tóner impresora láser",          category: "Electrónica",   quantity: 60,  unitPrice: 45.00, supplier: "Suministros Industriales" },
    { productCode: "STK-008", productName: "Auriculares USB",                category: "Electrónica",   quantity: 120, unitPrice: 18.30, supplier: "Logística Express" },
]);

db.pedidos.insertMany([
    { orderId: 1,  customer: "Panadería San José",      productCode: "STK-001", quantity: 40,  orderDate: ISODate("2026-11-03"), status: "entregado" },
    { orderId: 2,  customer: "Cafetería La Plaza",      productCode: "STK-002", quantity: 25,  orderDate: ISODate("2026-11-05"), status: "entregado" },
    { orderId: 3,  customer: "Restaurante El Rincón",   productCode: "STK-003", quantity: 60,  orderDate: ISODate("2026-11-10"), status: "entregado" },
    { orderId: 4,  customer: "Hotel Bahía Norte",       productCode: "STK-004", quantity: 90,  orderDate: ISODate("2026-11-14"), status: "enviado" },
    { orderId: 5,  customer: "Gimnasio FitLife",        productCode: "STK-005", quantity: 30,  orderDate: ISODate("2026-11-18"), status: "pendiente" },
    { orderId: 6,  customer: "Oficinas Comerciales SL", productCode: "STK-006", quantity: 120, orderDate: ISODate("2026-11-20"), status: "entregado" },
    { orderId: 7,  customer: "Consultora Digital",      productCode: "STK-007", quantity: 12,  orderDate: ISODate("2026-11-25"), status: "enviado" },
    { orderId: 8,  customer: "CEIP Los Robles",         productCode: "STK-006", quantity: 80,  orderDate: ISODate("2026-11-28"), status: "pendiente" },
    { orderId: 9,  customer: "Tienda TechZone",         productCode: "STK-008", quantity: 45,  orderDate: ISODate("2026-12-02"), status: "enviado" },
    { orderId: 10, customer: "Panadería San José",     productCode: "STK-002", quantity: 15,  orderDate: ISODate("2026-12-05"), status: "pendiente" },
]);

db.facturas.insertMany([
    { invoiceId: 1,  orderId: 1,  customer: "Panadería San José",       totalAmount: 1140.00, vat: 239.40, issueDate: ISODate("2026-11-04"), status: "pagada" },
    { invoiceId: 2,  orderId: 2,  customer: "Cafetería La Plaza",        totalAmount: 322.50,  vat: 67.73,  issueDate: ISODate("2026-11-06"), status: "pagada" },
    { invoiceId: 3,  orderId: 3,  customer: "Restaurante El Rincón",     totalAmount: 585.00,  vat: 122.85, issueDate: ISODate("2026-11-11"), status: "pagada" },
    { invoiceId: 4,  orderId: 4,  customer: "Hotel Bahía Norte",         totalAmount: 504.00,  vat: 105.84, issueDate: ISODate("2026-11-15"), status: "pendiente" },
    { invoiceId: 5,  orderId: 5,  customer: "Gimnasio FitLife",          totalAmount: 216.00,  vat: 45.36,  issueDate: ISODate("2026-11-19"), status: "pendiente" },
    { invoiceId: 6,  orderId: 6,  customer: "Oficinas Comerciales SL",   totalAmount: 582.00,  vat: 122.22, issueDate: ISODate("2026-11-21"), status: "pagada" },
    { invoiceId: 7,  orderId: 7,  customer: "Consultora Digital",        totalAmount: 540.00,  vat: 113.40, issueDate: ISODate("2026-11-26"), status: "pendiente" },
    { invoiceId: 8,  orderId: 8,  customer: "CEIP Los Robles",           totalAmount: 388.00,  vat: 81.48,  issueDate: ISODate("2026-11-29"), status: "pendiente" },
    { invoiceId: 9,  orderId: 9,  customer: "Tienda TechZone",           totalAmount: 823.50,  vat: 172.94, issueDate: ISODate("2026-12-03"), status: "pagada" },
    { invoiceId: 10, orderId: 10, customer: "Panadería San José",        totalAmount: 193.50,  vat: 40.64,  issueDate: ISODate("2026-12-06"), status: "pendiente" },
]);
