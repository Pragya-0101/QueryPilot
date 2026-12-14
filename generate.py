
import os
import re

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from prompt import get_schema, build_prompt

# Load environment variables
load_dotenv()

# Initialize Gemini
model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
)

# Build schema once
schema = get_schema()


# 1. Generate SQL for a question

def gen_sql(q, prev_sql=None, err=None):

    prompt = build_prompt(
        q,
        schema,
        prev_sql=prev_sql,
        err=err
    )

    resp = model.invoke(prompt)

    sql = re.sub(r"```sql", "", str(resp.text), flags=re.IGNORECASE)
    sql = sql.replace("```", "").strip()

    if sql.startswith("CANNOT_ANSWER"):
        return "CANNOT_ANSWER"

    return sql


# 2. Test questions
if __name__ == "__main__":

    questions = [
        "Show the top 5 students by CGPA.",
        "Which company has the most job openings?",
        "Find students who applied for jobs with CTC above 15 LPA.",
        "Delete all rejected applications.",
        "Show all shortlisted applications with student names and job roles."
    ]

    for q in questions:
        print("\n" + "=" * 60)
        print("QUESTION:", q)

        try:
            sql = gen_sql(q)
            print("GENERATED SQL:", sql)

        except Exception as e:
            print("ERROR:", e)
