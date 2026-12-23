
import re


# 1. APPROVED DATABASE VIEWS
ALLOWED_SOURCES = {
    "vw_order_overview",
    "vw_monthly_sales",
    "vw_category_performance",
    "vw_category_yearly_performance",
    "vw_payment_performance",
    "vw_customer_performance",
    "vw_delivery_performance"
}


# 2. BLOCKED SQL KEYWORDS
BLOCKED_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "GRANT",
    "REVOKE",
    "EXECUTE",
    "CALL"
}


# 3. VALIDATE GENERATED SQL
def validate_sql(sql):

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL query is empty or invalid.")

    query = sql.strip()

    # Remove one optional trailing semicolon
    if query.endswith(";"):
        query = query[:-1].strip()

    # Reject multiple statements
    if ";" in query:
        raise ValueError("Multiple SQL statements are not allowed.")

    # Only SELECT statements are allowed
    if not re.match(r"^SELECT\b", query, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject SQL comments
    if "--" in query or "/*" in query or "*/" in query:
        raise ValueError("SQL comments are not allowed.")

    # Check blocked SQL keywords
    words = set(
        re.findall(r"\b[A-Za-z_]+\b", query.upper())
    )

    blocked = words.intersection(BLOCKED_KEYWORDS)

    if blocked:
        raise ValueError(
            f"Blocked SQL keyword detected: {', '.join(sorted(blocked))}"
        )

    # Extract database views from FROM and JOIN clauses
    sources = re.findall(
        r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*)",
        query,
        re.IGNORECASE
    )

    if not sources:
        raise ValueError("No database source found in SQL.")

    # Check every source
    for source in sources:

        if source.lower() not in ALLOWED_SOURCES:
            raise ValueError(
                f"Unauthorized database source: {source}"
            )

    return True
