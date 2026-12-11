-- =============================================================================
-- Example data.  Loaded into both shop_db (operational) and shop_test_db
-- (testing).  Run schema.sql first.
-- Customer e-mails match the Keycloak users in keycloak/realm-shop.json so a
-- login links to the existing customer row.
-- =============================================================================

INSERT INTO "Category" ("CAT_Name", "CAT_Desc") VALUES
 ('Electronics', 'Phones, audio, computing and accessories'),
 ('Books',       'Fiction, non-fiction and technical titles'),
 ('Home',        'Kitchen, furniture and home decor'),
 ('Sports',      'Outdoor, fitness and team sports'),
 ('Toys',        'Games, puzzles and toys for all ages');

INSERT INTO "Product" ("PRD_CAT_Id", "PRD_Sku", "PRD_Name", "PRD_Desc", "PRD_Price", "PRD_Stock", "PRD_ImageUrl", "PRD_IsActive") VALUES
 (1, 'ELE-0001', 'Wireless Headphones',     'Over-ear Bluetooth headphones with noise cancelling.',     129.99,  40, 'https://picsum.photos/seed/ELE-0001/400/300', TRUE),
 (1, 'ELE-0002', 'USB-C Charger 65W',       'Compact GaN charger for laptops and phones.',               39.50, 120, 'https://picsum.photos/seed/ELE-0002/400/300', TRUE),
 (1, 'ELE-0003', 'Mechanical Keyboard',     'Tenkeyless keyboard with brown switches.',                  89.00,  25, 'https://picsum.photos/seed/ELE-0003/400/300', TRUE),
 (1, 'ELE-0004', '27in 4K Monitor',         'IPS panel, USB-C input, height-adjustable stand.',         349.00,  10, 'https://picsum.photos/seed/ELE-0004/400/300', TRUE),
 (1, 'ELE-0005', 'Wireless Mouse',          'Ergonomic mouse with silent clicks.',                       24.99,  75, 'https://picsum.photos/seed/ELE-0005/400/300', TRUE),
 (1, 'ELE-0006', 'Portable Speaker',        'Waterproof speaker, 12 hour battery.',                      59.99,   0, 'https://picsum.photos/seed/ELE-0006/400/300', TRUE),
 (2, 'BOO-0001', 'Clean Architecture',      'A guide to software structure and design.',                 32.00,  30, 'https://picsum.photos/seed/BOO-0001/400/300', TRUE),
 (2, 'BOO-0002', 'The Pragmatic Programmer','20th anniversary edition.',                                 35.50,  18, 'https://picsum.photos/seed/BOO-0002/400/300', TRUE),
 (2, 'BOO-0003', 'Designing Data Apps',     'Reliable, scalable and maintainable systems.',              42.00,  22, 'https://picsum.photos/seed/BOO-0003/400/300', TRUE),
 (2, 'BOO-0004', 'Mystery at Midnight',     'A page-turning detective novel.',                           12.99,  60, 'https://picsum.photos/seed/BOO-0004/400/300', TRUE),
 (2, 'BOO-0005', 'Cooking for Everyone',    'Simple recipes for every day of the week.',                 19.95,  14, 'https://picsum.photos/seed/BOO-0005/400/300', TRUE),
 (3, 'HOM-0001', 'Cast Iron Skillet',       'Pre-seasoned 28cm skillet.',                                34.99,  35, 'https://picsum.photos/seed/HOM-0001/400/300', TRUE),
 (3, 'HOM-0002', 'French Press',            '1 litre glass and steel coffee press.',                     22.50,  50, 'https://picsum.photos/seed/HOM-0002/400/300', TRUE),
 (3, 'HOM-0003', 'Desk Lamp',               'LED lamp with adjustable colour temperature.',              29.00,  28, 'https://picsum.photos/seed/HOM-0003/400/300', TRUE),
 (3, 'HOM-0004', 'Throw Blanket',           'Soft knitted blanket, 130x170cm.',                          27.49,  44, 'https://picsum.photos/seed/HOM-0004/400/300', TRUE),
 (3, 'HOM-0005', 'Old Style Clock',         'Discontinued wall clock.',                                  15.00,   3, 'https://picsum.photos/seed/HOM-0005/400/300', FALSE),
 (4, 'SPO-0001', 'Yoga Mat',                'Non-slip 6mm mat with carry strap.',                        25.00,  80, 'https://picsum.photos/seed/SPO-0001/400/300', TRUE),
 (4, 'SPO-0002', 'Adjustable Dumbbells',    'Pair, 2-24kg each.',                                       199.00,   8, 'https://picsum.photos/seed/SPO-0002/400/300', TRUE),
 (4, 'SPO-0003', 'Football',                'Size 5 match ball.',                                        19.99,  65, 'https://picsum.photos/seed/SPO-0003/400/300', TRUE),
 (4, 'SPO-0004', 'Running Water Bottle',    'Insulated 750ml bottle.',                                   14.50,  90, 'https://picsum.photos/seed/SPO-0004/400/300', TRUE),
 (5, 'TOY-0001', '1000 Piece Puzzle',       'Mountain landscape jigsaw puzzle.',                         16.99,  33, 'https://picsum.photos/seed/TOY-0001/400/300', TRUE),
 (5, 'TOY-0002', 'Building Blocks Set',     '500 piece creative building set.',                          44.99,  20, 'https://picsum.photos/seed/TOY-0002/400/300', TRUE),
 (5, 'TOY-0003', 'Board Game Night',        'Strategy board game for 2-5 players.',                      38.00,  15, 'https://picsum.photos/seed/TOY-0003/400/300', TRUE),
 (5, 'TOY-0004', 'Remote Control Car',      'Off-road RC car, rechargeable.',                            54.95,  12, 'https://picsum.photos/seed/TOY-0004/400/300', TRUE);

INSERT INTO "Customer" ("CUS_Email", "CUS_FirstName", "CUS_LastName", "CUS_Phone", "CUS_Address") VALUES
 ('admin@shop.local',     'Alice', 'Admin',    '+44 7700 900001', '1 Admin Street, London, AB1 2CD'),
 ('customer1@shop.local', 'Chris', 'Customer', '+44 7700 900002', '22 Market Road, Leeds, LS1 4AB'),
 ('customer2@shop.local', 'Dana',  'Buyer',    '+44 7700 900003', '7 High Street, York, YO1 7EF'),
 ('erin@example.com',     'Erin',  'Walker',   '+44 7700 900004', '15 Park Lane, Bath, BA1 1AA'),
 ('frank@example.com',    'Frank', 'Moss',     NULL,              '3 Mill Close, Derby, DE1 3GH');

INSERT INTO "Order" ("ORD_CUS_Id", "ORD_Number", "ORD_Status", "ORD_Total", "ORD_ShipAddress", "ORD_CreatedAt") VALUES
 (2, 'ORD-SEED-0001', 'Delivered', 169.49, '22 Market Road, Leeds, LS1 4AB', now() - interval '30 days'),
 (2, 'ORD-SEED-0002', 'Shipped',    66.99, '22 Market Road, Leeds, LS1 4AB', now() - interval '5 days'),
 (3, 'ORD-SEED-0003', 'Paid',      349.00, '7 High Street, York, YO1 7EF',   now() - interval '2 days'),
 (4, 'ORD-SEED-0004', 'Pending',    40.48, '15 Park Lane, Bath, BA1 1AA',    now() - interval '1 day'),
 (5, 'ORD-SEED-0005', 'Cancelled',  25.00, '3 Mill Close, Derby, DE1 3GH',   now() - interval '10 days');

INSERT INTO "OrderItem" ("ORI_ORD_Id", "ORI_PRD_Id", "ORI_Quantity", "ORI_UnitPrice", "ORI_LineTotal") VALUES
 (1,  1, 1, 129.99, 129.99),
 (1,  2, 1,  39.50,  39.50),
 (2,  7, 1,  32.00,  32.00),
 (2, 12, 1,  34.99,  34.99),
 (3,  4, 1, 349.00, 349.00),
 (4, 10, 2,  12.99,  25.98),
 (4, 20, 1,  14.50,  14.50),
 (5, 17, 1,  25.00,  25.00);
