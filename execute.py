
import sqlite3
import time


def run_sql(sql, db="placements.db", limit=200):

    conn = None

    try:
        # 1. Open read-only connection
        conn = sqlite3.connect(
            f"file:{db}?mode=ro",
            uri=True
        )

        # 2. Set a 5-second query timeout
        deadline = time.monotonic() + 5

        def timeout():
            return 1 if time.monotonic() > deadline else 0

        conn.set_progress_handler(timeout, 100000)

        # 3. Execute SQL
        cursor = conn.execute(sql)

        # 4. Get column names safely
        columns = (
            [d[0] for d in cursor.description]
            if cursor.description else []
        )

        # 5. Fetch one extra row to detect truncation
        rows = cursor.fetchmany(limit + 1)

        truncated = len(rows) > limit

        rows = rows[:limit]

        return True, columns, rows, truncated, None

    except sqlite3.Error as e:
        return False, [], [], False, str(e)

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":

    test_queries = [
        (
            "Normal query",
            "SELECT name, cgpa FROM students ORDER BY cgpa DESC"
        ),
        (
            "No matching rows",
            "SELECT * FROM students WHERE cgpa > 100"
        ),
        (
            "Limit test",
            "SELECT * FROM students"
        )
    ]

    # Run normal tests
    for name, sql in test_queries:

        print(f"\nTest: {name}")

        ok, columns, rows, truncated, error = run_sql(
            sql, limit=10
        )

        print("OK:", ok)
        print("COLUMNS:", columns)
        print("ROWS:", rows)
        print("TRUNCATED:", truncated)
        print("ERROR:", error)
        print("ROWS FETCHED:", len(rows))

    # Timeout test
    print("\n" + "=" * 60)
    print("TEST: Query timeout")

    test_sql = """
        SELECT COUNT(*)
        FROM applications a,
             applications b,
             applications c
    """

    start = time.monotonic()

    ok, columns, rows, truncated, error = run_sql(test_sql)

    elapsed = time.monotonic() - start

    print("OK:", ok)
    print("ELAPSED:", round(elapsed, 2), "seconds")
    print("ERROR:", error)

    assert not ok, "Expected query to timeout!"

    print("TIMEOUT TEST: Passed")
