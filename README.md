# QueryPilot

Natural language to SQL assistant with self-correction. Ask a question in plain English, get a validated SQL query that runs on a SQLite database. If the generated SQL fails, the pipeline feeds the error back to the model and retries.

## How it works

```
question -> generate SQL -> validate -> execute -> (on failure) retry with error -> result
```

1. **Schema-aware prompt**: the DB schema is read from SQLite and injected into the prompt, so the model only sees real tables and columns.
2. **Generate**: Gemini turns the question into a SQL query.
3. **Validate** (sqlglot): checks syntax, that tables/columns exist in the schema, and that the query is read-only (no DELETE/UPDATE/DROP etc).
4. **Execute**: runs the validated query on SQLite and returns rows.
5. **Self-correction loop** (LangGraph): if validation or execution fails, the error message goes back to the model for a fixed query. Stops after `max_retries` and fails cleanly instead of looping forever.

## Project structure

```
make_db.py    builds placements.db (sample database)
check.py      quick sanity check on the DB
prompt.py     get_schema + schema-aware prompt
generate.py   SQL generation with Gemini
validate.py   syntax / schema / safety checks (sqlglot)
execute.py    runs the query on SQLite
pipeline.py   generate -> validate -> execute chain
graph.py      LangGraph workflow with retry loop
```

## Stack

Python, LangGraph, SQLite, sqlglot, Gemini API

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```
GEMINI_API_KEY=your_key_here
```

Build the database:

```bash
python make_db.py
python check.py
```

## Run

```bash
python graph.py
```
