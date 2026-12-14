import sqlite3

NOTES = {
    "students": ["a placed student has at least one application with status 'selected'"],
    "jobs": ["ctc_lpa is yearly salary in lakhs",
             "min_cgpa is the minimum CGPA required to apply"],
    "applications": ["status 'selected' means the student got the job (placed)",
                     "applied_on is text in YYYY-MM-DD format"],
    "interviews": ["passed is 1 for pass and 0 for fail",
                   "round is the interview round number"],
}


def get_schema(db="placements.db", n=2):
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
    """)
    tables = cursor.fetchall()

    schema_parts = []
    for (table_name,) in tables:
        table_info = []

        # columns and types
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        column_details = []
        value_lines = []
        for column in columns:
            name = column[1]
            data_type = column[2]
            column_details.append(f"{name} {data_type}")

            # distinct values for low-variety text columns
            if data_type == "TEXT":
                cursor.execute(f"SELECT COUNT(DISTINCT {name}) FROM {table_name}")
                if cursor.fetchone()[0] <= 10:
                    cursor.execute(f"SELECT DISTINCT {name} FROM {table_name}")
                    vals = [r[0] for r in cursor.fetchall()]
                    value_lines.append(f"{name} values: {vals}")

        table_info.append(f"TABLE {table_name}({', '.join(column_details)})")
        table_info.extend(value_lines)

        # foreign keys
        cursor.execute(f"PRAGMA foreign_key_list({table_name})")
        for fk in cursor.fetchall():
            table_info.append(f"FOREIGN KEY: {fk[3]} -> {fk[2]}.{fk[4]}")

        # sample rows
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {n}")
        table_info.append(f"SAMPLE ROWS: {cursor.fetchall()}")

        # hand-written notes
        if table_name in NOTES:
            table_info.append("NOTES: " + " | ".join(NOTES[table_name]))

        schema_parts.append("\n".join(table_info))

    conn.close()
    return "\n\n".join(schema_parts)


def build_prompt(question, schema, prev_sql=None, err=None):

    prompt = f"""
You are an expert SQLite SQL query generator.

DATABASE SCHEMA:
{schema}

RULES:
1. If the question asks to modify data (INSERT, UPDATE, DELETE, DROP, etc.) or cannot be answered using the provided schema, output exactly the single word CANNOT_ANSWER and nothing else.
2. Generate only SELECT queries. Never generate INSERT, UPDATE, DELETE, DROP, or other modification queries.
3. Use only the tables and columns listed in the provided schema.
4. Use foreign keys to identify correct JOIN conditions.
5. When joining tables, use short table aliases and qualify every column (for example, s.name).
6. For text columns that have a 'values' list, use only those exact values. Follow the NOTES.
7. Return only the columns the question asks for.
8. Return only valid SQLite SQL. Do not include markdown, code fences, or explanations.
9. When the user asks for the top N records, use LIMIT N.
10. Do not invent table names, column names, or values.

USER QUESTION:
{question}
"""

    if prev_sql is not None and err is not None:
        prompt += f"""
PREVIOUS ATTEMPT FAILED:

Previous SQL:
{prev_sql}

Error:
{err}

CORRECTION INSTRUCTIONS:
- Identify and fix the cause of the error.
- Generate a corrected query that answers the ORIGINAL USER QUESTION above.
- Do not repeat the same mistake.
- Recheck the schema, foreign keys, value lists, and NOTES.
- Continue following all 10 rules above.
- If the question cannot be answered, return exactly CANNOT_ANSWER.
- Return only SQL or CANNOT_ANSWER, without markdown or explanations.
"""

    prompt += """
SQL QUERY:
"""

    return prompt


if __name__ == "__main__":
    print(build_prompt("Which company selected the most students?", get_schema()))
