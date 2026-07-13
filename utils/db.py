import mysql.connector
from mysql.connector import pooling
from flask import current_app
import os
from dotenv import load_dotenv

load_dotenv()

# Connection pool instance
_connection_pool = None


def get_pool():
    """Get or create the MySQL connection pool."""
    global _connection_pool

    if _connection_pool is None:
        try:
            pool_config = {
                'pool_name': 'expense_tracker_pool',
                'pool_size': 5,
                'pool_reset_session': True,
                'host': os.environ.get('MYSQL_HOST', 'localhost'),
                'port': int(os.environ.get('MYSQL_PORT', 3306)),
                'user': os.environ.get('MYSQL_USER', 'root'),
                'password': os.environ.get('MYSQL_PASSWORD', ''),
                'database': os.environ.get('MYSQL_DATABASE', 'expense_tracker'),
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'autocommit': False,
                'time_zone': '+00:00',
                'connection_timeout': 30,
            }
            _connection_pool = mysql.connector.pooling.MySQLConnectionPool(**pool_config)
        except mysql.connector.Error as err:
            raise RuntimeError(f'Failed to create database connection pool: {err}')

    return _connection_pool


def get_db_connection():
    """
    Get a database connection from the pool.

    Returns:
        mysql.connector.connection.MySQLConnection: A database connection object.

    Raises:
        RuntimeError: If the connection cannot be established.
    """
    try:
        pool = get_pool()
        conn = pool.get_connection()
        return conn
    except mysql.connector.Error as err:
        raise RuntimeError(f'Database connection failed: {err}')


def close_connection(conn):
    """
    Return a connection back to the pool.

    Args:
        conn: The MySQL connection to close/return to pool.
    """
    if conn is not None:
        try:
            conn.close()
        except mysql.connector.Error:
            pass


def execute_query(query, params=None, fetchone=False, fetchall=False, commit=False):
    """
    Execute a SQL query with error handling.

    Args:
        query (str): The SQL query to execute.
        params (tuple|dict|None): Query parameters for parameterized queries.
        fetchone (bool): If True, fetch a single row.
        fetchall (bool): If True, fetch all rows.
        commit (bool): If True, commit the transaction after execution.

    Returns:
        dict|list|int|None:
            - If fetchone=True: returns a single row as dict or None.
            - If fetchall=True: returns a list of dicts.
            - If commit=True: returns the last inserted row ID (int) or rows affected (int).
            - Otherwise: returns None.

    Raises:
        RuntimeError: If the query execution fails.
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(query, params or ())

        if fetchone:
            result = cursor.fetchone()
            return result

        if fetchall:
            result = cursor.fetchall()
            return result

        if commit:
            conn.commit()
            return cursor.lastrowid if cursor.lastrowid else cursor.rowcount

        return None

    except mysql.connector.Error as err:
        if conn and commit:
            try:
                conn.rollback()
            except mysql.connector.Error:
                pass
        raise RuntimeError(f'Query execution error: {err} | Query: {query}')

    finally:
        if cursor:
            try:
                cursor.close()
            except mysql.connector.Error:
                pass
        close_connection(conn)


def execute_many(query, params_list):
    """
    Execute a SQL query with multiple parameter sets (bulk insert/update).

    Args:
        query (str): The SQL query to execute.
        params_list (list): A list of parameter tuples.

    Returns:
        int: Number of rows affected.

    Raises:
        RuntimeError: If the query execution fails.
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.executemany(query, params_list)
        conn.commit()
        return cursor.rowcount
    except mysql.connector.Error as err:
        if conn:
            try:
                conn.rollback()
            except mysql.connector.Error:
                pass
        raise RuntimeError(f'Bulk query execution error: {err}')
    finally:
        if cursor:
            try:
                cursor.close()
            except mysql.connector.Error:
                pass
        close_connection(conn)


def test_connection():
    """
    Test the database connection.

    Returns:
        bool: True if connection is successful, False otherwise.
    """
    try:
        result = execute_query('SELECT 1 AS test', fetchone=True)
        return result is not None and result.get('test') == 1
    except RuntimeError:
        return False
