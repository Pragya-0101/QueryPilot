
import sqlite3
import sqlglot
from sqlglot import exp


def check_sql(sql, db="placements.db"):

    # 1. Clean the query
    sql = sql.strip()

    if not sql:
        return False, "Empty SQL query"

    # 2. Parse SQL using SQLite dialect
    try:
        statements = sqlglot.parse(sql, read="sqlite")

    except sqlglot.errors.SqlglotError as e:
        return False, f"SQL syntax error: {e}"

    # 3. Reject multiple statements
    if len(statements) != 1 or statements[0] is None:
        return False, "Only one SQL statement is allowed"

    statement = statements[0]
    
    # 4. Allow only query statements
    if not isinstance(statement, exp.Query):
        return False, "Only read-only queries are allowed"
    
    # 5. Dry run using SQLite EXPLAIN
    try:
        conn = sqlite3.connect(
            f"file:{db}?mode=ro",
            uri=True
        )
    
        try:
            conn.execute("EXPLAIN " + sql)
    
        finally:
            conn.close()
    
    except sqlite3.Error as e:
        return False, str(e)

    return True, None


if __name__ == "__main__":

    test_queries = [
        (
            "Valid SELECT",
            "SELECT * FROM students"
        ),
        (
            "Valid UNION query",
            "SELECT name FROM students "
            "UNION "
            "SELECT name FROM companies"
        ),
        (
            "Valid JOIN",
            "SELECT s.name, j.role FROM students s "
            "JOIN applications a ON s.id = a.student_id "
            "JOIN jobs j ON a.job_id = j.id"
        ),
        (
            "Valid WITH query",
            "WITH top_students AS "
            "(SELECT name, cgpa FROM students) "
            "SELECT * FROM top_students"
        ),
        (
            "Valid REPLACE function",
            "SELECT REPLACE(name, 'a', 'b') FROM students"
        ),
        (
            "Keyword inside string",
            "SELECT * FROM jobs WHERE role = 'create'"
        ),
        (
            "Semicolon inside string",
            "SELECT name FROM students WHERE name = 'a;b'"
        ),
        (
            "DELETE query",
            "DELETE FROM students"
        ),
        (
            "DROP TABLE",
            "DROP TABLE students"
        ),
        (
            "Multiple statements",
            "SELECT 1; DROP TABLE students"
        ),
        (
            "WITH DELETE query",
            "WITH x AS (SELECT * FROM students) "
            "DELETE FROM students"
        ),
        (
            "Misspelled column",
            "SELECT cgpp FROM students"
        ),
        (
            "Missing table",
            "SELECT * FROM employees"
        ),
        (
            "Unterminated string",
            "SELECT '; DELETE FROM students"
        ),
        (
            "Empty query",
            "   "
        )
    ]

    for name, query in test_queries:
        result = check_sql(query)

        print(f"\nTest: {name}")
        print("SQL:", query)
        print("Result:", result)

