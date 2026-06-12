-- Скрипт для создания таблиц users_1 и orders

CREATE TABLE IF NOT EXISTS users_1 (
  id   SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  age  INT CHECK (age >= 0)
);

CREATE TABLE IF NOT EXISTS orders (
  id         SERIAL PRIMARY KEY,
  user_id    INT NOT NULL REFERENCES users_1(id) ON DELETE CASCADE,
  amount     NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);
