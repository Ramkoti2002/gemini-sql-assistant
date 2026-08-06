import os
import re

import sqlparse
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field, ValidationError

from validators import (
    MAX_QUESTION_LENGTH,
    validate_sql_safety,
    validate_user_input,
)

from database_schema import DATABASE_SCHEMA




class SQLResponse(BaseModel):
    sql_query: str = Field(
        description="A complete and executable SQLite SELECT query."
    )
    explanation: str = Field(
        description="A simple explanation of the SQL query."
    )
    tables_used: list[str] = Field(
        description="Names of all tables used in the query."
    )
    assumptions: list[str] = Field(
        description="Assumptions made while generating the query."
    )
    is_safe: bool = Field(
        description="True only if the query is read-only."
    )


FORBIDDEN_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
]


def validate_user_input(user_question: str) -> tuple[bool, str]:
    """Validate the user's question before calling Gemini."""

    if not user_question:
        return False, "Please enter a SQL request."

    if len(user_question) < 3:
        return False, "The request is too short."

    if len(user_question) > MAX_QUESTION_LENGTH:
        return (
            False,
            f"Keep the request under {MAX_QUESTION_LENGTH} characters.",
        )

    return True, "Input is valid."


def validate_sql_safety(sql_query: str) -> tuple[bool, str]:
    """Verify that Gemini generated one read-only SQL query."""

    cleaned_query = sql_query.strip()

    if not cleaned_query:
        return False, "Gemini returned an empty SQL query."

    query_without_final_semicolon = (
        cleaned_query.rstrip().removesuffix(";").strip()
    )

    if ";" in query_without_final_semicolon:
        return False, "Multiple SQL statements are not allowed."

    if (
        "--" in query_without_final_semicolon
        or "/*" in query_without_final_semicolon
        or "*/" in query_without_final_semicolon
    ):
        return False, "SQL comments are not allowed."

    if not re.match(
        r"^(SELECT|WITH)\b",
        query_without_final_semicolon,
        flags=re.IGNORECASE,
    ):
        return False, "The query must start with SELECT or WITH."

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(
            rf"\b{keyword}\b",
            query_without_final_semicolon,
            flags=re.IGNORECASE,
        ):
            return False, f"Forbidden SQL command detected: {keyword}"

    return True, "Passed local Python safety validation."


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY was not found. Check your .env file."
    )


client = genai.Client(api_key=api_key)


SYSTEM_INSTRUCTION = """
You are a SQL assistant for a data engineering project.

Rules:
1. Generate valid SQLite SQL.
2. Use only tables and columns from the provided database schema.
3. Generate only read-only SELECT or WITH queries.
4. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE,
   REPLACE, TRUNCATE, ATTACH, DETACH, PRAGMA or VACUUM.
5. Return one complete and executable SQL query.
6. Include every required SQL clause, such as FROM, JOIN, ON,
   WHERE, GROUP BY, ORDER BY and LIMIT.
7. Do not return incomplete SQL.
8. Do not place Markdown code fences around the SQL.
9. Explain the query in simple language.
10. List all tables used.
11. State any assumptions.
12. Set is_safe to true only for a read-only query.
13. If the user requests a destructive operation, provide a safe
    SELECT query that allows them to inspect the relevant records.
"""


print("\nGemini SQL Assistant")
print("Generates locally validated, read-only SQLite queries.")
print("Type 'exit' to close the application.\n")


while True:
    try:
        user_question = input("SQL request: ").strip()

    except KeyboardInterrupt:
        print("\n\nSQL Assistant closed safely.")
        break

    except EOFError:
        print("\n\nNo input was received. Application closed.")
        break

    if user_question.lower() in {"exit", "quit"}:
        print("SQL Assistant: Goodbye!")
        break

    input_is_valid, input_message = validate_user_input(
        user_question
    )

    if not input_is_valid:
        print(f"{input_message}\n")
        continue

    prompt = f"""
Database schema:

{DATABASE_SCHEMA}

User request:

{user_question}

Generate one complete SQLite query.
"""

    try:
        interaction = client.interactions.create(
            model="gemini-3.6-flash",
            system_instruction=SYSTEM_INSTRUCTION,
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": SQLResponse.model_json_schema(),
            },
        )

        result = SQLResponse.model_validate_json(
            interaction.output_text
        )

        locally_safe, validation_message = validate_sql_safety(
            result.sql_query
        )

        if not result.is_safe or not locally_safe:
            print("\n" + "!" * 60)
            print("QUERY BLOCKED")
            print("!" * 60)
            print(validation_message)
            print("The generated SQL was not displayed.")
            print("!" * 60 + "\n")
            continue

        formatted_sql = sqlparse.format(
            result.sql_query,
            reindent=True,
            keyword_case="upper",
        )

        if not formatted_sql.rstrip().endswith(";"):
            formatted_sql = formatted_sql.rstrip() + ";"

        print("\n" + "=" * 60)
        print("GENERATED SQL")
        print("=" * 60)
        print(formatted_sql)

        print("\nEXPLANATION")
        print("-" * 60)
        print(result.explanation)

        print("\nTABLES USED")
        print("-" * 60)
        print(
            ", ".join(result.tables_used)
            if result.tables_used
            else "None"
        )

        print("\nASSUMPTIONS")
        print("-" * 60)

        if result.assumptions:
            for assumption in result.assumptions:
                print(f"- {assumption}")
        else:
            print("- None")

        print("\nSAFETY")
        print("-" * 60)
        print(f"Gemini safety check: {result.is_safe}")
        print(f"Python safety check: {locally_safe}")
        print(validation_message)
        print("=" * 60 + "\n")

    except ValidationError:
        print(
            "\nGemini returned an unexpected response format. "
            "Please try the request again.\n"
        )

    except Exception as error:
        print("\nThe Gemini API request failed.")
        print("Check your internet connection and API key.")
        print(f"Technical details: {error}\n")