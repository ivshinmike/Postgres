-- Скрипт для выдачи прав на схему public
-- Выполните этот скрипт от имени суперпользователя (postgres)

-- Замените 'your_user' на имя вашего пользователя БД
-- Или используйте переменную, если запускаете через psql

-- Выдача прав на схему public
GRANT ALL ON SCHEMA public TO user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO user;

-- Выдача прав по умолчанию для будущих объектов
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO user;

-- Альтернативный вариант: выдача всех прав на базу данных
-- GRANT ALL PRIVILEGES ON DATABASE your_database TO your_user;
