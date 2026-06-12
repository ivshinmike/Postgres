"""
Пример использования PostgresDriver для работы с базой данных PostgreSQL.
"""

from postgres_driver import PostgresDriver

# Пример 1: Использование с контекстным менеджером (рекомендуется)
def example_with_context_manager():
    """Пример использования драйвера с контекстным менеджером."""
    print("=== Пример 1: Использование с контекстным менеджером ===\n")
    
    with PostgresDriver() as db:
        # CREATE - Вставка одной записи
        user_id = db.insert(
            table='users',
            data={
                'name': 'Иван Иванов',
                'email': 'ivan@example.com',
                'age': 30
            },
            returning='id'
        )
        print(f"Создан пользователь с ID: {user_id}")
        
        # READ - Чтение всех записей
        users = db.select('users', as_dict=True)
        print(f"\nВсего пользователей: {len(users)}")
        for user in users:
            print(f"  - {user}")
        
        # READ - Чтение с условием
        user = db.select_one(
            table='users',
            where={'email': 'ivan@example.com'},
            as_dict=True
        )
        print(f"\nНайденный пользователь: {user}")
        
        # UPDATE - Обновление записи
        db.update(
            table='users',
            data={'age': 31},
            where={'id': user_id}
        )
        print(f"\nВозраст пользователя обновлен")
        
        # DELETE - Удаление записи
        db.delete(
            table='users',
            where={'id': user_id}
        )
        print(f"Пользователь удален\n")


# Пример 2: Использование без контекстного менеджера
def example_without_context_manager():
    """Пример использования драйвера без контекстного менеджера."""
    print("=== Пример 2: Использование без контекстного менеджера ===\n")
    
    db = PostgresDriver()
    
    try:
        if db.connect():
            # Вставка нескольких записей
            user_ids = db.insert_many(
                table='users',
                data_list=[
                    {'name': 'Петр Петров', 'email': 'petr@example.com', 'age': 25},
                    {'name': 'Мария Сидорова', 'email': 'maria@example.com', 'age': 28},
                    {'name': 'Алексей Смирнов', 'email': 'alex@example.com', 'age': 35}
                ],
                returning='id'
            )
            print(f"Создано пользователей с ID: {user_ids}")
            
            # Чтение с пагинацией
            users_page1 = db.select(
                table='users',
                order_by='id ASC',
                limit=2,
                offset=0,
                as_dict=True
            )
            print(f"\nПервая страница (2 записи):")
            for user in users_page1:
                print(f"  - {user}")
            
            # Выполнение произвольного запроса
            result = db.execute_query(
                "SELECT COUNT(*) as total FROM users",
                as_dict=True
            )
            print(f"\nВсего пользователей в БД: {result[0]['total']}")
            
    finally:
        db.disconnect()


# Пример 3: Работа с транзакциями
def example_transactions():
    """Пример работы с транзакциями."""
    print("\n=== Пример 3: Работа с транзакциями ===\n")
    
    db = PostgresDriver()
    
    try:
        if db.connect():
            db.begin_transaction()
            
            try:
                # Несколько операций в одной транзакции
                user_id = db.insert(
                    table='users',
                    data={'name': 'Тест Транзакции', 'email': 'test@example.com', 'age': 20},
                    returning='id'
                )
                print(f"Создан пользователь: {user_id}")
                
                db.update(
                    table='users',
                    data={'age': 21},
                    where={'id': user_id}
                )
                print("Возраст обновлен")
                
                # Если все успешно - коммитим
                db.commit()
                print("Транзакция успешно завершена")
                
            except Exception as e:
                # При ошибке - откатываем
                db.rollback()
                print(f"Транзакция откачена из-за ошибки: {e}")
                
    finally:
        db.disconnect()


# Пример 4: Использование с кастомными параметрами подключения
def example_custom_connection():
    """Пример с указанием параметров подключения напрямую."""
    print("\n=== Пример 4: Кастомные параметры подключения ===\n")
    
    db = PostgresDriver(
        host='localhost',
        port='5432',
        database='mydb',
        user='myuser',
        password='mypassword'
    )
    
    try:
        if db.connect():
            print("Подключение установлено с кастомными параметрами")
            # ... работа с БД ...
    finally:
        db.disconnect()


if __name__ == "__main__":
    # ВНИМАНИЕ: Перед запуском убедитесь, что:
    # 1. PostgreSQL запущен
    # 2. Создана база данных и таблица users
    # 3. Настроен файл .env или параметры подключения
    
    # Раскомментируйте нужный пример:
    # example_with_context_manager()
    # example_without_context_manager()
    # example_transactions()
    # example_custom_connection()
    
    print("Раскомментируйте нужный пример в коде для запуска")
