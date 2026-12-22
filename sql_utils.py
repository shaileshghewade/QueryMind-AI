import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

import sqlite3
import pandas as pd

from pathlib import Path
from database import DB_NAME

import time


def validate_sql(query):
    try:
        statements = sqlglot.parse(query, read="sqlite")

        if len(statements) != 1:
            return False

        if not isinstance(statements[0], exp.Select):
            return False

        return True

    except SqlglotError:
        return False

def authorize_query(action, arg1, arg2, db_name, source):
    allowed_tables = {
        "departments",
        "employees",
        "projects"
    }

    allowed_functions = {
        "count", "sum", "avg", "min", "max",
        "round", "lower", "upper", "length",
        "coalesce", "ifnull", "abs",
        "date", "strftime", "like"
    }

    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ:
        if arg1 in allowed_tables:
            if db_name == "main" or (db_name is None and arg2 == ""):
                return sqlite3.SQLITE_OK


    if action == sqlite3.SQLITE_FUNCTION:
        if arg2 and arg2.lower() in allowed_functions:
            return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY

def get_readonly_connection():
    db_path = Path(DB_NAME).resolve().as_uri()

    connection = sqlite3.connect(
        f"{db_path}?mode=ro",
        uri=True
    )

    connection.set_authorizer(authorize_query)

    connection.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 10000)
    connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1000000)

    return connection

def execute_query(query):
    if not isinstance(query, str) or len(query) > 10000:
        raise ValueError("Invalid query length.")

    if not validate_sql(query):
        raise ValueError("Invalid SQL query.")

    connection = get_readonly_connection()

    try:
        deadline = time.monotonic() + 2

        def check_timeout():
            return int(time.monotonic() >= deadline)

        connection.set_progress_handler(check_timeout, 1000)

        cursor = connection.cursor()
        cursor.execute(query)

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchmany(100)

        return pd.DataFrame(rows, columns=columns)

    finally:
        connection.close()


if __name__ == "__main__":
    test_queries = [
        ("SELECT * FROM departments", True),
        ("SELECT COUNT(*) FROM employees", True),
        ("SELECT AVG(salary) FROM employees", True),
        ("SELECT SUM(budget) FROM projects", True),
        ("DELETE FROM employees", False),
        ("DROP TABLE employees", False),
        ("UPDATE employees SET salary = 0", False),
        ("SELECT * FROM sqlite_master", False),
        ("SELECT * FROM employees; DROP TABLE employees;", False),
        ("SELECT randomblob(1000000)", False)
    ]

    for query, expected in test_queries:
        try:
            execute_query(query)
            actual = True

        except (ValueError, sqlite3.DatabaseError):
            actual = False

        if actual == expected:
            print(f"PASS: {query}")
        else:
            print(f"FAIL: {query}")
        try:
            execute_query("""
                SELECT COUNT(*)
                FROM employees a, employees b, employees c,
                     employees d, employees e, employees f,
                     employees g
            """)
        except sqlite3.DatabaseError as error:
            print("Timeout test:", error)
        