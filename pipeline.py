from generate import gen_sql
from validate import check_sql
from execute import run_sql


def process_question(question):

    print("\n" + "=" * 60)
    print("QUESTION:", question)

    # Step 1: Generate SQL
    try:
        sql = gen_sql(question)
    except Exception as e:
        print("GENERATION FAILED:", str(e))
        return

    print("GENERATED SQL:", sql)

    # Step 2: Handle unanswerable questions
    if sql == "CANNOT_ANSWER":
        print("RESULT: Sorry, I cannot answer this question.")
        return

    # Step 3: Validate SQL
    ok, error = check_sql(sql)

    if not ok:
        print("VALIDATION FAILED:", error)
        return

    print("VALIDATION: Passed")

    # Step 4: Execute SQL
    ok, columns, rows, truncated, error = run_sql(sql)

    if not ok:
        print("EXECUTION FAILED:", error)
        return

    # Step 5: Display results
    print("COLUMNS:", columns)
    print("ROWS:", rows[:5])
    print("ROW COUNT:", len(rows))

    if truncated:
        print("NOTE: Results exceeded the 200-row limit.")

    if not rows:
        print("RESULT: No matching records found.")

    print("EXECUTION: Successful")


if __name__ == "__main__":

    questions = [
        "Show the top 5 students by CGPA.",

        "Which company has the most job openings?",

        "Find students who applied for jobs with CTC above 15 LPA.",

        "Delete all rejected applications.",

        "Show all shortlisted applications with student names and job roles.",

        "What is the average CTC offered to AI&ML students who got selected?",

        "Show students' favourite colour."
    ]

    for question in questions:
        process_question(question)
