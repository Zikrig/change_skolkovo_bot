-- Миграция для добавления связи между обратной связью и заявками
ALTER TABLE feedback ADD COLUMN booking_id INTEGER REFERENCES bookings(id);
ALTER TABLE feedback ADD COLUMN comment TEXT; 