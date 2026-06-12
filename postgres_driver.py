import psycopg2
from psycopg2 import OperationalError, DatabaseError, Error
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any, Tuple
from contextlib import contextmanager

# Загружаем переменные окружения из .env файла
load_dotenv()


class PostgresDriver:
    """
    Драйвер для работы с базой данных PostgreSQL.
    Предоставляет CRUD-методы и управление подключениями.
    """
    
    def __init__(self, host: Optional[str] = None, port: Optional[str] = None,
                 database: Optional[str] = None, user: Optional[str] = None,
                 password: Optional[str] = None):
        """
        Инициализация драйвера.
        
        Args:
            host: Хост базы данных (по умолчанию из DB_HOST или 'localhost')
            port: Порт базы данных (по умолчанию из DB_PORT или '5432')
            database: Имя базы данных (по умолчанию из DB_NAME или 'postgres')
            user: Имя пользователя (по умолчанию из DB_USER или 'postgres')
            password: Пароль (по умолчанию из DB_PASSWORD или '')
        """
        self.host = host or os.getenv('DB_HOST', 'localhost')
        self.port = port or os.getenv('DB_PORT', '5432')
        self.database = database or os.getenv('DB_NAME', 'postgres')
        self.user = user or os.getenv('DB_USER', 'postgres')
        self.password = password or os.getenv('DB_PASSWORD', '')
        self.connection: Optional[psycopg2.extensions.connection] = None
    
    def connect(self) -> bool:
        """
        Устанавливает подключение к базе данных.
        
        Returns:
            True если подключение успешно, False в противном случае
        """
        try:
            self.connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            return True
        except OperationalError as e:
            print(f"Ошибка подключения к базе данных: {e}")
            return False
        except Exception as e:
            print(f"Неожиданная ошибка при подключении: {e}")
            return False
    
    def disconnect(self):
        """Закрывает подключение к базе данных."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def is_connected(self) -> bool:
        """Проверяет, установлено ли подключение."""
        return self.connection is not None and self.connection.closed == 0
    
    def _ensure_connection(self):
        """Проверяет подключение и переподключается при необходимости."""
        if not self.is_connected():
            if not self.connect():
                raise ConnectionError("Не удалось установить подключение к базе данных")
    
    @contextmanager
    def get_cursor(self, dict_cursor: bool = False):
        """
        Контекстный менеджер для работы с курсором.
        Автоматически закрывает курсор и откатывает транзакцию при ошибке.
        
        Args:
            dict_cursor: Если True, возвращает курсор с результатами в виде словарей
        
        Yields:
            Курсор для выполнения запросов
        """
        self._ensure_connection()
        cursor_class = RealDictCursor if dict_cursor else psycopg2.extensions.cursor
        cursor = self.connection.cursor(cursor_factory=cursor_class)
        
        try:
            yield cursor
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            raise e
        finally:
            cursor.close()
    
    # ==================== CREATE методы ====================
    
    def insert(self, table: str, data: Dict[str, Any], returning: Optional[str] = None) -> Optional[Any]:
        """
        Вставляет новую запись в таблицу.
        
        Args:
            table: Имя таблицы
            data: Словарь с данными для вставки (ключи - названия колонок)
            returning: Колонка, значение которой нужно вернуть (например, 'id')
        
        Returns:
            Значение указанной колонки или None
        """
        if not data:
            raise ValueError("Данные для вставки не могут быть пустыми")
        
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        values = list(data.values())
        
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_cursor() as cursor:
            cursor.execute(query, values)
            if returning:
                result = cursor.fetchone()
                return result[0] if result else None
            return None
    
    def insert_many(self, table: str, data_list: List[Dict[str, Any]], 
                   returning: Optional[str] = None) -> List[Any]:
        """
        Вставляет несколько записей в таблицу за один запрос.
        
        Args:
            table: Имя таблицы
            data_list: Список словарей с данными для вставки
            returning: Колонка, значения которой нужно вернуть
        
        Returns:
            Список значений указанной колонки
        """
        if not data_list:
            raise ValueError("Список данных не может быть пустым")
        
        # Проверяем, что все словари имеют одинаковые ключи
        first_keys = set(data_list[0].keys())
        for data in data_list[1:]:
            if set(data.keys()) != first_keys:
                raise ValueError("Все записи должны иметь одинаковые ключи")
        
        columns = ', '.join(data_list[0].keys())
        placeholders = ', '.join(['%s'] * len(data_list[0]))
        values = [tuple(data.values()) for data in data_list]
        
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_cursor() as cursor:
            cursor.executemany(query, values)
            if returning:
                results = cursor.fetchall()
                return [row[0] if isinstance(row, tuple) else row for row in results]
            return []
    
    # ==================== READ методы ====================
    
    def select(self, table: str, columns: Optional[List[str]] = None,
               where: Optional[Dict[str, Any]] = None,
               order_by: Optional[str] = None,
               limit: Optional[int] = None,
               offset: Optional[int] = None,
               as_dict: bool = False) -> List[Any]:
        """
        Выполняет SELECT запрос.
        
        Args:
            table: Имя таблицы
            columns: Список колонок для выборки (по умолчанию все - *)
            where: Словарь условий WHERE (ключ=колонка, значение=значение)
            order_by: Строка для ORDER BY (например, 'id DESC')
            limit: Максимальное количество записей
            offset: Смещение для пагинации
            as_dict: Если True, возвращает результаты в виде словарей
        
        Returns:
            Список записей (кортежи или словари)
        """
        cols = ', '.join(columns) if columns else '*'
        query = f"SELECT {cols} FROM {table}"
        params = []
        
        if where:
            conditions = []
            for key, value in where.items():
                conditions.append(f"{key} = %s")
                params.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT {limit}"
        
        if offset:
            query += f" OFFSET {offset}"
        
        with self.get_cursor(dict_cursor=as_dict) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def select_one(self, table: str, columns: Optional[List[str]] = None,
                   where: Optional[Dict[str, Any]] = None,
                   as_dict: bool = False) -> Optional[Any]:
        """
        Выполняет SELECT запрос и возвращает одну запись.
        
        Args:
            table: Имя таблицы
            columns: Список колонок для выборки
            where: Словарь условий WHERE
            as_dict: Если True, возвращает результат в виде словаря
        
        Returns:
            Одна запись или None
        """
        results = self.select(table, columns, where, limit=1, as_dict=as_dict)
        return results[0] if results else None
    
    def execute_query(self, query: str, params: Optional[Tuple] = None,
                     as_dict: bool = False) -> List[Any]:
        """
        Выполняет произвольный SQL-запрос.
        
        Args:
            query: SQL-запрос
            params: Параметры для запроса (кортеж)
            as_dict: Если True, возвращает результаты в виде словарей
        
        Returns:
            Результаты запроса
        """
        with self.get_cursor(dict_cursor=as_dict) as cursor:
            cursor.execute(query, params or ())
            if cursor.description:
                return cursor.fetchall()
            return []
    
    # ==================== UPDATE методы ====================
    
    def update(self, table: str, data: Dict[str, Any],
              where: Dict[str, Any], returning: Optional[str] = None) -> Optional[Any]:
        """
        Обновляет записи в таблице.
        
        Args:
            table: Имя таблицы
            data: Словарь с данными для обновления
            where: Словарь условий WHERE
            returning: Колонка, значение которой нужно вернуть
        
        Returns:
            Значение указанной колонки или None
        """
        if not data:
            raise ValueError("Данные для обновления не могут быть пустыми")
        if not where:
            raise ValueError("Условие WHERE обязательно для безопасности")
        
        set_clause = ', '.join([f"{key} = %s" for key in data.keys()])
        where_clause = ' AND '.join([f"{key} = %s" for key in where.keys()])
        
        params = list(data.values()) + list(where.values())
        query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
        
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            if returning:
                result = cursor.fetchone()
                return result[0] if result else None
            return None
    
    # ==================== DELETE методы ====================
    
    def delete(self, table: str, where: Dict[str, Any],
              returning: Optional[str] = None) -> Optional[Any]:
        """
        Удаляет записи из таблицы.
        
        Args:
            table: Имя таблицы
            where: Словарь условий WHERE (обязательно для безопасности)
            returning: Колонка, значение которой нужно вернуть
        
        Returns:
            Значение указанной колонки или None
        """
        if not where:
            raise ValueError("Условие WHERE обязательно для безопасности")
        
        where_clause = ' AND '.join([f"{key} = %s" for key in where.keys()])
        params = list(where.values())
        query = f"DELETE FROM {table} WHERE {where_clause}"
        
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            if returning:
                result = cursor.fetchone()
                return result[0] if result else None
            return None
    
    # ==================== Дополнительные методы ====================
    
    def execute_raw(self, query: str, params: Optional[Tuple] = None) -> int:
        """
        Выполняет произвольный SQL-запрос без возврата результатов.
        Полезно для DDL операций (CREATE, DROP, ALTER и т.д.).
        
        Args:
            query: SQL-запрос
            params: Параметры для запроса
        
        Returns:
            Количество затронутых строк
        """
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.rowcount
    
    def begin_transaction(self):
        """Начинает транзакцию."""
        self._ensure_connection()
        self.connection.autocommit = False
    
    def commit(self):
        """Подтверждает транзакцию."""
        if self.connection:
            self.connection.commit()
    
    def rollback(self):
        """Откатывает транзакцию."""
        if self.connection:
            self.connection.rollback()
    
    def __enter__(self):
        """Поддержка контекстного менеджера."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Автоматическое закрытие при выходе из контекста."""
        self.disconnect()
    
    def __del__(self):
        """Автоматическое закрытие при удалении объекта."""
        self.disconnect()
