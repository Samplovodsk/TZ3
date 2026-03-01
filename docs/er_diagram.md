# ER-диаграмма БД

## Таблицы

**suppliers** (Поставщики)
- id, name, contact_person, phone, email, rating

**saunas** (Сауны)
- id, name, address, capacity, phone, manager_name

**products** (Товары)
- id, name, category, price, supplier_id, unit

**deliveries** (Поставки)
- id, sauna_id, delivery_date, status, total_amount, notes

**delivery_items** (Позиции поставки)
- id, delivery_id, product_id, quantity, price

**inventory** (Остатки)
- id, sauna_id, product_id, quantity, last_updated

**audit_log** (Аудит)
- id, table_name, operation, record_id, user_name, changed_at, old_data, new_data

## Связи

suppliers (1) → (N) products  
saunas (1) → (N) deliveries  
saunas (1) → (N) inventory  
products (1) → (N) delivery_items  
products (1) → (N) inventory  
deliveries (1) → (N) delivery_items

## Ограничения

**CHECK:**
- rating: 0-5
- capacity, price, quantity: > 0
- category: чипсы/напитки/снеки/другое
- status: запланирована/в пути/доставлена/отменена

**UNIQUE:**
- suppliers.name
- saunas.name
- (delivery_id, product_id)
- (sauna_id, product_id)

**FOREIGN KEY:**
- products.supplier_id → suppliers.id (RESTRICT)
- deliveries.sauna_id → saunas.id (RESTRICT)
- delivery_items.delivery_id → deliveries.id (CASCADE)
- delivery_items.product_id → products.id (RESTRICT)
- inventory.sauna_id → saunas.id (CASCADE)
- inventory.product_id → products.id (CASCADE)
