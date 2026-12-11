-- Run schema.sql, commerce_schema.sql, then this file.
SET search_path TO prja, public;

INSERT INTO users (name, email, phone) VALUES
 ('Nikhil Sharma','nikhil@example.com','+91 98765 43210'),
 ('Priya Menon','priya@example.com','+91 99887 77665'),
 ('Arjun Rao','arjun@example.com','+91 91234 56789')
ON CONFLICT (email) DO UPDATE SET phone = EXCLUDED.phone;

INSERT INTO addresses (user_id,label,line1,city,state,postal_code,country)
SELECT u.id,'Home','42 MG Road','Bengaluru','Karnataka','560001','India' FROM users u WHERE u.email='nikhil@example.com'
AND NOT EXISTS (SELECT 1 FROM addresses a WHERE a.user_id=u.id AND a.label='Home');
INSERT INTO addresses (user_id,label,line1,city,state,postal_code,country)
SELECT u.id,'Office','12 Anna Salai','Chennai','Tamil Nadu','600002','India' FROM users u WHERE u.email='priya@example.com'
AND NOT EXISTS (SELECT 1 FROM addresses a WHERE a.user_id=u.id AND a.label='Office');

INSERT INTO products (name,category,description,price,stock_quantity,rating,image_url) VALUES
 ('Echo Dot 5th Gen','Electronics','Compact smart speaker with Alexa and improved sound.',4499,24,4.4,'https://placehold.co/640x480/eff6ff/1d4ed8?text=Echo+Dot'),
 ('Mechanical Keyboard','Computers','Hot-swappable RGB keyboard for work and gaming.',3299,18,4.6,'https://placehold.co/640x480/fef3c7/92400e?text=Keyboard'),
 ('Insulated Water Bottle','Home','Stainless steel bottle that keeps drinks cold for 24 hours.',899,60,4.2,'https://placehold.co/640x480/ecfdf5/047857?text=Bottle'),
 ('The Pragmatic Programmer','Books','A practical guide to software craftsmanship.',799,31,4.8,'https://placehold.co/640x480/fdf2f8/9d174d?text=Book'),
 ('Running Shoes','Fashion','Lightweight everyday running shoes with cushioned sole.',2499,12,4.1,'https://placehold.co/640x480/f3e8ff/7e22ce?text=Shoes')
ON CONFLICT DO NOTHING;

INSERT INTO orders (user_id,address_id,status,total_amount)
SELECT u.id,a.id,'shipped',5298 FROM users u JOIN addresses a ON a.user_id=u.id WHERE u.email='nikhil@example.com' AND a.label='Home'
AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id=u.id AND o.total_amount=5298);
INSERT INTO orders (user_id,address_id,status,total_amount)
SELECT u.id,a.id,'delivered',4098 FROM users u JOIN addresses a ON a.user_id=u.id WHERE u.email='priya@example.com' AND a.label='Office'
AND NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id=u.id AND o.total_amount=4098);

INSERT INTO order_items (order_id,product_id,quantity,unit_price)
SELECT o.id,p.id,1,p.price FROM orders o JOIN users u ON u.id=o.user_id CROSS JOIN products p
WHERE u.email='nikhil@example.com' AND o.total_amount=5298 AND p.name='Echo Dot 5th Gen'
AND NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id=o.id AND i.product_id=p.id);
INSERT INTO order_items (order_id,product_id,quantity,unit_price)
SELECT o.id,p.id,1,p.price FROM orders o JOIN users u ON u.id=o.user_id CROSS JOIN products p
WHERE u.email='priya@example.com' AND o.total_amount=4098 AND p.name='Mechanical Keyboard'
AND NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id=o.id AND i.product_id=p.id);

INSERT INTO support_issues (user_id,order_id,subject,description,status,priority)
SELECT u.id,o.id,'Package is arriving late','The tracking page has not changed since yesterday.','open','high'
FROM users u JOIN orders o ON o.user_id=u.id WHERE u.email='nikhil@example.com' AND o.total_amount=5298
AND NOT EXISTS (SELECT 1 FROM support_issues s WHERE s.subject='Package is arriving late');
