
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from generate import gen_sql
from validate import check_sql
from execute import run_sql


# 1. Define state

class QPState(TypedDict):
    question: str
    sql: str
    error: str | None
    cols: list
    rows: list
    truncated: bool
    tries: int
    max_retries: int
    refused: bool


# 2. Create graph

graph = StateGraph(QPState)


# 3. Generate node

def generate(state: QPState):

    tries = state["tries"] + 1

    # First attempt: no previous SQL or error
    if state["tries"] == 0:
        prev_sql = None
        err = None

    # Retry: pass previous SQL and error
    else:
        prev_sql = state["sql"]
        err = state["error"]

    try:
        sql = gen_sql(
            state["question"],
            prev_sql,
            err
        )

        if sql == "CANNOT_ANSWER":
            return {
                "sql": sql,
                "tries": tries,
                "error": None,
                "refused": True
            }

        return {
            "sql": sql,
            "tries": tries,
            "error": None,
            "refused": False
        }

    except Exception as e:

        return {
            "tries": tries,
            "error": f"SQL generation failed: {str(e)}",
            "refused": False
        }


# 4. Validate node

def validate(state: QPState):

    ok, err = check_sql(state["sql"])

    return {
        "error": err
    }


# 5. Execute node

def execute(state: QPState):

    ok, cols, rows, truncated, err = run_sql(state["sql"])

    return {
        "cols": cols,
        "rows": rows,
        "truncated": truncated,
        "error": err
    }


# 6. Shared retry helper

def retry_or_give_up(state: QPState):

    if state["tries"] <= state["max_retries"]:
        return "generate"

    return "end"


# 7. Routing functions

def route_after_generate(state: QPState):

    if state["refused"] or state["error"] is not None:
        return "end"

    return "validate"


def route_after_validate(state: QPState):

    if state["error"] is None:
        return "execute"

    return retry_or_give_up(state)


def route_after_execute(state: QPState):

    if state["error"] is None:
        return "end"

    return retry_or_give_up(state)


# 8. Add nodes

graph.add_node("generate", generate)
graph.add_node("validate", validate)
graph.add_node("execute", execute)


# 9. Add edges and conditional routing

graph.add_edge(START, "generate")

graph.add_conditional_edges(
    "generate",
    route_after_generate,
    {
        "validate": "validate",
        "end": END
    }
)

graph.add_conditional_edges(
    "validate",
    route_after_validate,
    {
        "execute": "execute",
        "generate": "generate",
        "end": END
    }
)

graph.add_conditional_edges(
    "execute",
    route_after_execute,
    {
        "generate": "generate",
        "end": END
    }
)


# 10. Compile

workflow = graph.compile()


# 11. Start helper

def run(question, max_retries=3):

    initial_state = {
        "question": question,
        "sql": "",
        "error": None,
        "cols": [],
        "rows": [],
        "truncated": False,
        "tries": 0,
        "max_retries": max_retries,
        "refused": False
    }

    return workflow.invoke(initial_state)


# 12. Test

if __name__ == "__main__":

    result = run(
        "Show the top 5 students by CGPA.",
        max_retries=3
    )

    print("\nFINAL RESULT:")
    print(result)

    print("\nWORKFLOW DIAGRAM:")
    print(workflow.get_graph().draw_mermaid())





















