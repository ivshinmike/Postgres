"""
Скрипт для выполнения SQL-скрипта create_tables.sql
"""

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


def execute_sql_script(script_path: str):
    """
    Выполняет SQL-скрипт из файла.
    
    Args:
        script_path: Путь к SQL-скрипту
    """
    # Параметры подключения
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'postgres'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    try:
        # Читаем SQL-скрипт
        with open(script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        print("=" * 60)
        print(f"Выполнение SQL-скрипта: {script_path}")
        print("=" * 60)
        print()
        
        # Подключение к базе данных с использованием транзакции
        with psycopg2.connect(**db_config) as conn:
            with conn.cursor() as cursor:
                # Выдача прав на схему public (если их нет)
                print("--- Проверка прав доступа к схеме public ---")
                try:
                    cursor.execute("SELECT current_user")
                    current_user = cursor.fetchone()[0]
                    cursor.execute(f"GRANT ALL ON SCHEMA public TO {current_user}")
                    cursor.execute(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {current_user}")
                    cursor.execute(f"GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO {current_user}")
                    cursor.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO {current_user}")
                    cursor.execute(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO {current_user}")
                    print("✓ Права на схему public выданы")
                except psycopg2.Error as e:
                    print(f"⚠ Не удалось выдать права автоматически: {e}")
                    print("  Продолжаем выполнение...")
                
                # Выполняем SQL-скрипт
                print("\n--- Выполнение SQL-скрипта ---")
                cursor.execute(sql_script)
                print("✓ SQL-скрипт успешно выполнен")
                print("✓ Таблицы users_1 и orders созданы")
        
        print("\n" + "=" * 60)
        print("✓ Транзакция успешно завершена")
        print("=" * 60)
        
    except FileNotFoundError:
        print(f"✗ Файл {script_path} не найден")
        print(f"Убедитесь, что файл существует в текущей директории")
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
        # Ошибки SQL
        print(f"\n✗ Ошибка SQL-запроса: {e}")
        print("\nВозможные причины:")
        print("  - Неправильный синтаксис SQL в скрипте")
        print("  - Недостаточно прав для выполнения операций")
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
    execute_sql_script("create_tables.sql")
