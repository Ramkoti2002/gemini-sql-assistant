import re


MAX_QUESTION_LENGTH = 500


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