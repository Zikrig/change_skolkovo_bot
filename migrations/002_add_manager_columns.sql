-- Добавление недостающих столбцов в таблицу managers
ALTER TABLE managers ADD COLUMN full_name TEXT NOT NULL DEFAULT '';
ALTER TABLE managers ADD COLUMN is_active BOOLEAN DEFAULT 1;
ALTER TABLE managers ADD COLUMN is_admin BOOLEAN DEFAULT 0;
ALTER TABLE managers ADD COLUMN amo_id TEXT; 