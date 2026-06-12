"""
Примерный проект с использованием PostgresDriver.
Демонстрирует работу с базой данных пользователей.
"""

from postgres_driver import PostgresDriver
from typing import Optional, List, Dict
import sys
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


class UserService:
    """Сервис для работы с пользователями в базе данных."""
    
    def __init__(self, db: PostgresDriver):
        """
        Инициализация сервиса.
        
        Args:
            db: Экземпляр PostgresDriver
        """
        self.db = db
    
    def create_user(self, name: str, email: str, age: int) -> Optional[int]:
        """
        Создает нового пользователя.
        
        Args:
            name: Имя пользователя
            email: Email пользователя
            age: Возраст пользователя
        
        Returns:
            ID созданного пользователя или None при ошибке
        """
        try:
            user_id = self.db.insert(
                table='users',
                data={
                    'name': name,
                    'email': email,
                    'age': age
                },
                returning='id'
            )
            print(f"✓ Пользователь создан с ID: {user_id}")
            return user_id
        except Exception as e:
            print(f"✗ Ошибка при создании пользователя: {e}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """
        Получает пользователя по ID.
        
        Args:
            user_id: ID пользователя
        
        Returns:
            Словарь с данными пользователя или None
        """
        try:
            user = self.db.select_one(
                table='users',
                where={'id': user_id},
                as_dict=True
            )
            return user
        except Exception as e:
            print(f"✗ Ошибка при получении пользователя: {e}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """
        Получает пользователя по email.
        
        Args:
            email: Email пользователя
        
        Returns:
            Словарь с данными пользователя или None
        """
        try:
            user = self.db.select_one(
                table='users',
                where={'email': email},
                as_dict=True
            )
            return user
        except Exception as e:
            print(f"✗ Ошибка при получении пользователя: {e}")
            return None
    
    def get_all_users(self, limit: Optional[int] = None, offset: int = 0) -> List[Dict]:
        """
        Получает список всех пользователей.
        
        Args:
            limit: Максимальное количество записей
            offset: Смещение для пагинации
        
        Returns:
            Список пользователей
        """
        try:
            users = self.db.select(
                table='users',
                order_by='id ASC',
                limit=limit,
                offset=offset,
                as_dict=True
            )
            return users
        except Exception as e:
            print(f"✗ Ошибка при получении пользователей: {e}")
            return []
    
    def update_user(self, user_id: int, name: Optional[str] = None,
                   email: Optional[str] = None, age: Optional[int] = None) -> bool:
        """
        Обновляет данные пользователя.
        
        Args:
            user_id: ID пользователя
            name: Новое имя (опционально)
            email: Новый email (опционально)
            age: Новый возраст (опционально)
        
        Returns:
            True при успехе, False при ошибке
        """
        try:
            # Формируем словарь только с переданными значениями
            update_data = {}
            if name is not None:
                update_data['name'] = name
            if email is not None:
                update_data['email'] = email
            if age is not None:
                update_data['age'] = age
            
            if not update_data:
                print("✗ Нет данных для обновления")
                return False
            
            self.db.update(
                table='users',
                data=update_data,
                where={'id': user_id}
            )
            print(f"✓ Пользователь с ID {user_id} обновлен")
            return True
        except Exception as e:
            print(f"✗ Ошибка при обновлении пользователя: {e}")
            return False
    
    def delete_user(self, user_id: int) -> bool:
        """
        Удаляет пользователя.
        
        Args:
            user_id: ID пользователя
        
        Returns:
            True при успехе, False при ошибке
        """
        try:
            self.db.delete(
                table='users',
                where={'id': user_id}
            )
            print(f"✓ Пользователь с ID {user_id} удален")
            return True
        except Exception as e:
            print(f"✗ Ошибка при удалении пользователя: {e}")
            return False
    
    def get_users_count(self) -> int:
        """
        Получает общее количество пользователей.
        
        Returns:
            Количество пользователей
        """
        try:
            result = self.db.execute_query(
                "SELECT COUNT(*) as total FROM users",
                as_dict=True
            )
            return result[0]['total'] if result else 0
        except Exception as e:
            print(f"✗ Ошибка при подсчете пользователей: {e}")
            return 0
    
    def get_users_by_age_range(self, min_age: int, max_age: int) -> List[Dict]:
        """
        Получает пользователей в указанном диапазоне возрастов.
        
        Args:
            min_age: Минимальный возраст
            max_age: Максимальный возраст
        
        Returns:
            Список пользователей
        """
        try:
            result = self.db.execute_query(
                "SELECT * FROM users WHERE age >= %s AND age <= %s ORDER BY age ASC",
                params=(min_age, max_age),
                as_dict=True
            )
            return result
        except Exception as e:
            print(f"✗ Ошибка при получении пользователей: {e}")
            return []


def init_database(db: PostgresDriver):
    """
    Инициализирует базу данных - создает таблицу users если её нет.
    
    Args:
        db: Экземпляр PostgresDriver
    """
    try:
        # Создаем таблицу users
        db.execute_raw("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                age INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Таблица users создана или уже существует")
    except Exception as e:
        print(f"✗ Ошибка при создании таблицы: {e}")


def main():
    """Основная функция приложения."""
    print("=" * 60)
    print("Примерный проект с использованием PostgresDriver")
    print("=" * 60)
    print()
    
    # Создаем экземпляр драйвера
    db = PostgresDriver()
    
    # Подключаемся к базе данных
    try:
        if not db.connect():
            print("✗ Не удалось подключиться к базе данных")
            print("Проверьте настройки подключения в файле .env")
            sys.exit(1)
        
        print("✓ Подключение к базе данных установлено")
        print()
    except psycopg2.Error as e:
        print(f"✗ Ошибка при подключении к базе данных: {e}")
        print("Проверьте настройки подключения в файле .env")
        sys.exit(1)
    
    try:
        # Инициализируем базу данных
        init_database(db)
        print()
        
        # Создаем сервис для работы с пользователями
        user_service = UserService(db)
        
        # Демонстрация работы с пользователями
        print("--- Создание пользователей ---")
        user1_id = user_service.create_user("Иван Иванов", "ivan@example.com", 30)
        user2_id = user_service.create_user("Петр Петров", "petr@example.com", 25)
        user3_id = user_service.create_user("Мария Сидорова", "maria@example.com", 28)
        print()
        
        # Получение пользователя по ID
        print("--- Получение пользователя по ID ---")
        user = user_service.get_user_by_id(user1_id)
        if user:
            print(f"Найден пользователь: {user}")
        print()
        
        # Получение пользователя по email
        print("--- Получение пользователя по email ---")
        user = user_service.get_user_by_email("petr@example.com")
        if user:
            print(f"Найден пользователь: {user}")
        print()
        
        # Получение всех пользователей
        print("--- Список всех пользователей ---")
        users = user_service.get_all_users()
        for user in users:
            print(f"  - {user['name']} ({user['email']}), возраст: {user['age']}")
        print()
        
        # Обновление пользователя
        print("--- Обновление пользователя ---")
        user_service.update_user(user1_id, name="Иван Иванович", age=31)
        updated_user = user_service.get_user_by_id(user1_id)
        if updated_user:
            print(f"Обновленный пользователь: {updated_user}")
        print()
        
        # Получение пользователей по диапазону возраста
        print("--- Пользователи в возрасте от 25 до 30 ---")
        users = user_service.get_users_by_age_range(25, 30)
        for user in users:
            print(f"  - {user['name']}, возраст: {user['age']}")
        print()
        
        # Подсчет пользователей
        print("--- Статистика ---")
        total_users = user_service.get_users_count()
        print(f"Всего пользователей в базе: {total_users}")
        print()
        
        # Удаление пользователя
        print("--- Удаление пользователя ---")
        user_service.delete_user(user3_id)
        print()
        
        # Финальный список пользователей
        print("--- Финальный список пользователей ---")
        users = user_service.get_all_users()
        for user in users:
            print(f"  - {user['name']} ({user['email']}), возраст: {user['age']}")
        print()
        
        print("=" * 60)
        print("Демонстрация завершена успешно!")
        print("=" * 60)
        
    except psycopg2.OperationalError as e:
        print(f"✗ Ошибка подключения к базе данных: {e}")
        import traceback
        traceback.print_exc()
    except psycopg2.ProgrammingError as e:
        print(f"✗ Ошибка SQL-запроса: {e}")
        import traceback
        traceback.print_exc()
    except psycopg2.DatabaseError as e:
        print(f"✗ Ошибка базы данных: {e}")
        import traceback
        traceback.print_exc()
    except psycopg2.Error as e:
        print(f"✗ Ошибка PostgreSQL: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"✗ Неожиданная ошибка: {e}")
        print(f"Тип ошибки: {type(e).__name__}")
        import traceback
        traceback.print_exc()
    finally:
        # Гарантируем закрытие подключения даже при ошибке
        try:
            if db.is_connected():
                db.disconnect()
                print("\n✓ Подключение закрыто")
        except Exception as e:
            print(f"\n⚠ Ошибка при закрытии подключения: {e}")
            # Пытаемся закрыть принудительно
            try:
                db.disconnect()
            except:
                pass


def fill_users_and_orders():
    """
    Заполняет таблицы users_1 и orders данными.
    Использует параметризованные запросы (%s) и транзакции (with conn:).
    """
    print("=" * 60)
    print("Заполнение таблиц users_1 и orders")
    print("=" * 60)
    print()
    
    # Параметры подключения
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'postgres'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    try:
        # Подключение к базе данных с использованием транзакции
        # with гарантирует закрытие соединения даже при ошибке
        with psycopg2.connect(**db_config) as conn:
            # Автоматический commit при успешном завершении блока with
            # Автоматический rollback при исключении
            
            with conn.cursor() as cursor:
                # Выдача прав на схему public (если их нет)
                print("--- Проверка прав доступа к схеме public ---")
                try:
                    # Получаем текущего пользователя
                    cursor.execute("SELECT current_user")
                    current_user = cursor.fetchone()[0]
                    
                    # Выдаем права на схему public
                    cursor.execute(f"GRANT ALL ON SCHEMA public TO {current_user}")
                    cursor.execute(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {current_user}")
                    cursor.execute(f"GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO {current_user}")
                    cursor.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO {current_user}")
                    cursor.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO {current_user}")
                    print("✓ Права на схему public выданы")
                except psycopg2.Error as e:
                    # Если не удалось выдать права (например, нет прав суперпользователя),
                    # пробуем продолжить - возможно права уже есть
                    print(f"⚠ Не удалось выдать права автоматически: {e}")
                    print("  Продолжаем выполнение...")
                
                # Создание таблицы users_1
                print("\n--- Создание таблицы users_1 ---")
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users_1 (
                        id   SERIAL PRIMARY KEY,
                        name TEXT NOT NULL,
                        age  INT CHECK (age >= 0)
                    )
                """)
                print("✓ Таблица users_1 создана или уже существует")
                
                # Создание таблицы orders
                print("\n--- Создание таблицы orders ---")
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS orders (
                        id         SERIAL PRIMARY KEY,
                        user_id    INT NOT NULL REFERENCES users_1(id) ON DELETE CASCADE,
                        amount     NUMERIC(10,2) NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                print("✓ Таблица orders создана или уже существует")
                
                # Очистка таблиц перед заполнением (опционально)
                print("\n--- Очистка существующих данных ---")
                cursor.execute("DELETE FROM orders")
                cursor.execute("DELETE FROM users_1")
                print("✓ Таблицы очищены")
                
                # Добавление пользователей в users_1 (минимум 3)
                print("\n--- Добавление пользователей в users_1 ---")
                users_data = [
                    ('Александр Смирнов', 28),
                    ('Елена Петрова', 32),
                    ('Дмитрий Козлов', 25),
                    ('Ольга Новикова', 30)  # Добавляем 4-го для разнообразия
                ]
                
                user_ids = []
                for name, age in users_data:
                    # Параметризованный запрос с %s
                    cursor.execute(
                        "INSERT INTO users_1 (name, age) VALUES (%s, %s) RETURNING id",
                        (name, age)
                    )
                    user_id = cursor.fetchone()[0]
                    user_ids.append(user_id)
                    print(f"✓ Пользователь создан: {name}, возраст: {age} (ID: {user_id})")
                
                print(f"\nВсего создано пользователей: {len(user_ids)}")
                
                # Добавление заказов в orders (минимум 2, у разных пользователей)
                print("\n--- Добавление заказов в orders ---")
                orders_data = [
                    (user_ids[0], 75000.00),  # Заказ для первого пользователя
                    (user_ids[1], 65000.00),  # Заказ для второго пользователя
                    (user_ids[2], 15000.00),  # Заказ для третьего пользователя
                    (user_ids[0], 5000.00)    # Еще один заказ для первого
                ]
                
                for user_id, amount in orders_data:
                    # Параметризованный запрос с %s
                    cursor.execute(
                        "INSERT INTO orders (user_id, amount) VALUES (%s, %s) RETURNING id",
                        (user_id, amount)
                    )
                    order_id = cursor.fetchone()[0]
                    print(f"✓ Заказ создан: сумма {amount} руб. для пользователя ID {user_id} (ID заказа: {order_id})")
                
                print(f"\nВсего создано заказов: {len(orders_data)}")
                
                # Вывод информации о созданных данных
                print("\n--- Проверка созданных данных ---")
                
                # Получение всех пользователей
                cursor.execute("SELECT id, name, age FROM users_1 ORDER BY id")
                users = cursor.fetchall()
                print(f"\nПользователи в таблице users_1 ({len(users)}):")
                for user in users:
                    print(f"  ID: {user[0]}, Имя: {user[1]}, Возраст: {user[2]}")
                
                # Получение всех заказов с именами пользователей
                cursor.execute("""
                    SELECT o.id, o.user_id, u.name, o.amount, o.created_at
                    FROM orders o
                    JOIN users_1 u ON o.user_id = u.id
                    ORDER BY o.id
                """)
                orders = cursor.fetchall()
                print(f"\nЗаказы в таблице orders ({len(orders)}):")
                for order in orders:
                    print(f"  ID: {order[0]}, Пользователь: {order[2]} (ID: {order[1]}), "
                          f"Сумма: {order[3]} руб., Дата: {order[4]}")
                
                # Статистика
                cursor.execute("SELECT COUNT(*) FROM users_1")
                users_count = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM orders")
                orders_count = cursor.fetchone()[0]
                cursor.execute("SELECT SUM(amount) FROM orders")
                total_amount = cursor.fetchone()[0] or 0
                
                print(f"\n--- Статистика ---")
                print(f"Всего пользователей: {users_count}")
                print(f"Всего заказов: {orders_count}")
                print(f"Общая сумма заказов: {total_amount:.2f} руб.")
                
        # Транзакция автоматически закоммитится при успешном выходе из with conn:
        print("\n" + "=" * 60)
        print("✓ Данные успешно добавлены в таблицы users_1 и orders")
        print("✓ Транзакция успешно завершена")
        print("=" * 60)
        
    except psycopg2.OperationalError as e:
        # Ошибки подключения (сервер недоступен, неправильные параметры и т.д.)
        print(f"\n✗ Ошибка подключения к базе данных: {e}")
        print("\nПроверьте:")
        print("  1. Запущен ли сервер PostgreSQL")
        print("  2. Правильность параметров подключения в файле .env")
        print("  3. Существует ли указанная база данных")
        print("  4. Правильность логина и пароля")
        import traceback
        traceback.print_exc()
    except psycopg2.ProgrammingError as e:
        # Ошибки SQL (синтаксис, несуществующие таблицы и т.д.)
        print(f"\n✗ Ошибка SQL-запроса: {e}")
        
        # Специальная обработка ошибки доступа к схеме
        if "нет доступа к схеме public" in str(e) or "permission denied for schema public" in str(e).lower():
            print("\n" + "=" * 60)
            print("РЕШЕНИЕ ПРОБЛЕМЫ С ПРАВАМИ ДОСТУПА:")
            print("=" * 60)
            print("\nВыполните одну из следующих команд в psql от имени суперпользователя:")
            print("\n1. Подключитесь как суперпользователь:")
            print("   psql -U postgres -d postgres")
            print("\n2. Выполните команду для выдачи прав:")
            print(f"   GRANT ALL ON SCHEMA public TO {os.getenv('DB_USER', 'postgres')};")
            print(f"   GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {os.getenv('DB_USER', 'postgres')};")
            print(f"   GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO {os.getenv('DB_USER', 'postgres')};")
            print(f"   ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO {os.getenv('DB_USER', 'postgres')};")
            print(f"   ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO {os.getenv('DB_USER', 'postgres')};")
            print("\nИли выполните одну команду:")
            print(f"   GRANT ALL PRIVILEGES ON DATABASE {os.getenv('DB_NAME', 'postgres')} TO {os.getenv('DB_USER', 'postgres')};")
            print("=" * 60)
        
        import traceback
        traceback.print_exc()
    except psycopg2.IntegrityError as e:
        # Ошибки целостности данных (нарушение ограничений, дубликаты и т.д.)
        print(f"\n✗ Ошибка целостности данных: {e}")
        print("Возможные причины:")
        print("  - Нарушение ограничений (CHECK, FOREIGN KEY, UNIQUE и т.д.)")
        print("  - Попытка вставить дублирующиеся данные")
        import traceback
        traceback.print_exc()
    except psycopg2.DatabaseError as e:
        # Общие ошибки базы данных
        print(f"\n✗ Ошибка базы данных: {e}")
        import traceback
        traceback.print_exc()
    except psycopg2.Error as e:
        # Все остальные ошибки psycopg2
        print(f"\n✗ Ошибка PostgreSQL: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        # Все остальные исключения
        print(f"\n✗ Неожиданная ошибка: {e}")
        print(f"Тип ошибки: {type(e).__name__}")
        import traceback
        traceback.print_exc()
    # Соединение автоматически закроется при выходе из with,
    # даже если произошла ошибка (гарантируется контекстным менеджером)


def get_orders_summary_by_user():
    """
    Выполняет агрегирующий запрос: сумма заказов по каждому пользователю.
    Показывает всех пользователей, даже без заказов (LEFT JOIN),
    отсортировано по сумме по убыванию.
    """
    print("=" * 60)
    print("Агрегирующий запрос: Сумма заказов по каждому пользователю")
    print("=" * 60)
    print()
    
    # Параметры подключения
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'postgres'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    try:
        # Подключение к базе данных
        # with гарантирует закрытие соединения даже при ошибке
        with psycopg2.connect(**db_config) as conn:
            with conn.cursor() as cursor:
                # Агрегирующий запрос с LEFT JOIN
                # Показывает всех пользователей, даже без заказов
                # Сортировка по сумме заказов по убыванию
                query = """
                    SELECT 
                        u.id,
                        u.name,
                        u.age,
                        COALESCE(SUM(o.amount), 0) as total_amount,
                        COUNT(o.id) as orders_count
                    FROM users_1 u
                    LEFT JOIN orders o ON u.id = o.user_id
                    GROUP BY u.id, u.name, u.age
                    ORDER BY total_amount DESC
                """
                
                print("--- Выполнение запроса ---")
                print("SQL запрос:")
                print(query)
                print()
                
                cursor.execute(query)
                results = cursor.fetchall()
                
                print("=" * 80)
                print(f"{'ID':<5} {'Имя':<25} {'Возраст':<10} {'Сумма заказов':<20} {'Кол-во заказов':<15}")
                print("=" * 80)
                
                if not results:
                    print("Нет данных")
                else:
                    for row in results:
                        user_id, name, age, total_amount, orders_count = row
                        print(f"{user_id:<5} {name:<25} {age if age else 'N/A':<10} "
                              f"{float(total_amount):>15.2f} руб.  {orders_count:<15}")
                
                print("=" * 80)
                
                # Дополнительная статистика
                cursor.execute("SELECT COUNT(*) FROM users_1")
                total_users = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM orders")
                total_orders = cursor.fetchone()[0]
                
                print(f"\n--- Статистика ---")
                print(f"Всего пользователей: {total_users}")
                print(f"Всего заказов: {total_orders}")
                print(f"Пользователей с заказами: {sum(1 for row in results if row[4] > 0)}")
                print(f"Пользователей без заказов: {sum(1 for row in results if row[4] == 0)}")
                
        print("\n" + "=" * 60)
        print("✓ Запрос выполнен успешно")
        print("=" * 60)
        
    except psycopg2.OperationalError as e:
        # Ошибки подключения
        print(f"\n✗ Ошибка подключения к базе данных: {e}")
        print("\nПроверьте:")
        print("  1. Запущен ли сервер PostgreSQL")
        print("  2. Правильность параметров подключения в файле .env")
        print("  3. Существует ли указанная база данных")
        import traceback
        traceback.print_exc()
    except psycopg2.ProgrammingError as e:
        # Ошибки SQL (таблицы не существуют и т.д.)
        print(f"\n✗ Ошибка SQL-запроса: {e}")
        print("\nВозможные причины:")
        print("  - Таблицы users_1 или orders не существуют")
        print("  - Неправильный синтаксис SQL")
        import traceback
        traceback.print_exc()
    except psycopg2.DatabaseError as e:
        # Общие ошибки базы данных
        print(f"\n✗ Ошибка базы данных: {e}")
        import traceback
        traceback.print_exc()
    except psycopg2.Error as e:
        # Все остальные ошибки psycopg2
        print(f"\n✗ Ошибка PostgreSQL: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        # Все остальные исключения
        print(f"\n✗ Неожиданная ошибка: {e}")
        print(f"Тип ошибки: {type(e).__name__}")
        import traceback
        traceback.print_exc()
    # Соединение автоматически закроется при выходе из with,
    # даже если произошла ошибка (гарантируется контекстным менеджером)


if __name__ == "__main__":
    # Раскомментируйте нужную функцию:
    # main()  # Основной пример с PostgresDriver
    # fill_users_and_orders()  # Заполнение таблиц users_1 и orders с транзакциями
    get_orders_summary_by_user()  # Агрегирующий запрос: сумма заказов по пользователям
