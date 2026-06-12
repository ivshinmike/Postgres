import psycopg2
from psycopg2 import OperationalError
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

def test_connection():
    """
    Тестирует подключение к базе данных PostgreSQL
    """
    # Параметры подключения (можно использовать переменные окружения)
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'postgres'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    print("Попытка подключения к PostgreSQL...")
    print(f"Хост: {db_config['host']}")
    print(f"Порт: {db_config['port']}")
    print(f"База данных: {db_config['database']}")
    print(f"Пользователь: {db_config['user']}")
    print("-" * 50)
    
    try:
        # Подключение к базе данных
        connection = psycopg2.connect(**db_config)
        
        # Создание курсора для выполнения SQL-запросов
        cursor = connection.cursor()
        
        # Выполнение тестового запроса
        cursor.execute("SELECT version();")
        db_version = cursor.fetchone()
        
        print("✓ Подключение успешно установлено!")
        print(f"Версия PostgreSQL: {db_version[0]}")
        print("-" * 50)
        
        # Получение информации о текущей базе данных
        cursor.execute("SELECT current_database(), current_user, version();")
        db_info = cursor.fetchone()
        
        print("Информация о подключении:")
        print(f"  Текущая БД: {db_info[0]}")
        print(f"  Текущий пользователь: {db_info[1]}")
        print("-" * 50)
        
        # Тест простого запроса
        cursor.execute("SELECT 1 + 1 as result;")
        result = cursor.fetchone()
        print(f"Тестовый запрос (1 + 1): {result[0]}")
        
        # Закрытие курсора и соединения
        cursor.close()
        connection.close()
        
        print("-" * 50)
        print("✓ Тест подключения завершен успешно!")
        return True
        
    except OperationalError as e:
        print(f"✗ Ошибка подключения к базе данных:")
        print(f"  {e}")
        print("\nПроверьте:")
        print("  1. Запущен ли сервер PostgreSQL")
        print("  2. Правильность параметров подключения")
        print("  3. Существует ли указанная база данных")
        print("  4. Правильность логина и пароля")
        return False
        
    except Exception as e:
        print(f"✗ Произошла ошибка: {e}")
        return False

if __name__ == "__main__":
    test_connection()
