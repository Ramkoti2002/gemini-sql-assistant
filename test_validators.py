from validators import (
    MAX_QUESTION_LENGTH,
    validate_sql_safety,
    validate_user_input,
)


def test_valid_select_query():
    is_safe, _ = validate_sql_safety(
        "SELECT * FROM customers;"
    )
    assert is_safe is True


def test_valid_with_query():
    is_safe, _ = validate_sql_safety(
        """
        WITH customer_orders AS (
            SELECT customer_id, COUNT(*) AS order_count
            FROM orders
            GROUP BY customer_id
        )
        SELECT * FROM customer_orders;
        """
    )
    assert is_safe is True


def test_delete_query_is_blocked():
    is_safe, _ = validate_sql_safety(
        "DELETE FROM orders;"
    )
    assert is_safe is False


def test_update_query_is_blocked():
    is_safe, _ = validate_sql_safety(
        "UPDATE products SET price = 0;"
    )
    assert is_safe is False


def test_multiple_statements_are_blocked():
    is_safe, message = validate_sql_safety(
        "SELECT * FROM customers; DROP TABLE customers;"
    )
    assert is_safe is False
    assert message == "Multiple SQL statements are not allowed."


def test_sql_comments_are_blocked():
    is_safe, message = validate_sql_safety(
        "SELECT * FROM customers -- hidden instruction"
    )
    assert is_safe is False
    assert message == "SQL comments are not allowed."


def test_empty_sql_is_blocked():
    is_safe, _ = validate_sql_safety("")
    assert is_safe is False


def test_empty_user_input_is_rejected():
    is_valid, _ = validate_user_input("")
    assert is_valid is False


def test_short_user_input_is_rejected():
    is_valid, _ = validate_user_input("a")
    assert is_valid is False


def test_long_user_input_is_rejected():
    long_question = "a" * (MAX_QUESTION_LENGTH + 1)
    is_valid, _ = validate_user_input(long_question)
    assert is_valid is False


def test_normal_user_input_is_accepted():
    is_valid, _ = validate_user_input(
        "Show all customers from Chicago."
    )
    assert is_valid is True
    