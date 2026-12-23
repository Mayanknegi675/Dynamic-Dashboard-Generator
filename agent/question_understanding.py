
import json
import re
from pathlib import Path


# =====================================================
# 1. LOAD SEMANTIC LAYER
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
SEMANTIC_FILE = BASE_DIR / "semantic_layer" / "semantic_layer.json"

if not SEMANTIC_FILE.exists():
    raise FileNotFoundError(
        f"Semantic layer file not found: {SEMANTIC_FILE}"
    )

with open(SEMANTIC_FILE, "r", encoding="utf-8") as file:
    semantic_layer = json.load(file)


# =====================================================
# 2. NORMALIZE QUESTION
# =====================================================

def normalize_question(question):

    question = question.lower().strip()
    question = re.sub(r"[^\w\s]", " ", question)
    question = re.sub(r"\s+", " ", question)

    return question


# =====================================================
# 3. IDENTIFY METRIC
# =====================================================

def identify_metric(question):

    question = normalize_question(question)

    product_keywords = [
        "product category",
        "product categories",
        "category",
        "categories"
    ]

    sales_keywords = [
        "sales",
        "revenue",
        "product revenue"
    ]

    # Product category sales/revenue
    if (
        any(keyword in question for keyword in product_keywords)
        and any(keyword in question for keyword in sales_keywords)
    ):
        return "product_revenue"

    # Default metric for product category questions
    if any(keyword in question for keyword in product_keywords):

        if not any(
            word in question
            for word in [
                "order",
                "payment",
                "customer",
                "delivery"
            ]
        ):
            return "product_revenue"

    # Match exact metric names
    for metric in semantic_layer["metrics"]:

        metric_name = metric.replace("_", " ")

        if re.search(
            r"\b" + re.escape(metric_name) + r"\b",
            question
        ):
            return metric

    # Match semantic synonyms
    for metric, synonyms in semantic_layer["synonyms"].items():

        for synonym in synonyms:

            synonym = normalize_question(synonym)

            if re.search(
                r"\b" + re.escape(synonym) + r"\b",
                question
            ):
                return metric

    return None


# =====================================================
# 4. IDENTIFY DIMENSION
# =====================================================

def identify_dimension(question):

    question = normalize_question(question)

    dimension_keywords = {

        "location": [
            "city",
            "cities",
            "state",
            "states",
            "location",
            "region"
        ],

        "product_category": [
            "category",
            "categories",
            "product category",
            "product categories"
        ],

        "order_status": [
            "status",
            "order status"
        ],

        "payment_method": [
            "payment method",
            "payment type"
        ],

        "time": [
            "month",
            "monthly",
            "year",
            "yearly",
            "date",
            "daily",
            "weekly",
            "trend",
            "over time"
        ],

        "customer": [
            "customer",
            "customers"
        ],

        "delivery": [
            "delivery",
            "deliveries",
            "late delivery",
            "delayed delivery"
        ]
    }

    for dimension, keywords in dimension_keywords.items():

        for keyword in keywords:

            if re.search(
                r"\b" + re.escape(keyword) + r"\b",
                question
            ):
                return dimension

    return None


# =====================================================
# 5. IDENTIFY SORTING AND LIMIT
# =====================================================

def identify_sorting(question):

    question = normalize_question(question)

    sorting_info = {
        "sort_order": None,
        "limit": None
    }

    # DESCENDING patterns
    top_patterns = [
        r"\btop\s+(\d+)\b",
        r"\bhighest\s+(\d+)\b",
        r"\blargest\s+(\d+)\b",
        r"\bmaximum\s+(\d+)\b",
        r"\bmost\s+(\d+)\b",
        r"\bbest\s+(\d+)\b"
    ]

    # ASCENDING patterns
    bottom_patterns = [
        r"\bbottom\s+(\d+)\b",
        r"\blowest\s+(\d+)\b",
        r"\bsmallest\s+(\d+)\b",
        r"\bminimum\s+(\d+)\b",
        r"\bleast\s+(\d+)\b",
        r"\bworst\s+(\d+)\b"
    ]

    # Check descending patterns
    for pattern in top_patterns:

        match = re.search(pattern, question)

        if match:
            sorting_info["sort_order"] = "DESC"
            sorting_info["limit"] = int(match.group(1))

            return sorting_info

    # Check ascending patterns
    for pattern in bottom_patterns:

        match = re.search(pattern, question)

        if match:
            sorting_info["sort_order"] = "ASC"
            sorting_info["limit"] = int(match.group(1))

            return sorting_info

    # Sorting without an explicit number
    if any(word in question.split() for word in [
        "highest",
        "maximum",
        "most",
        "largest",
        "best",
        "top"
    ]):

        sorting_info["sort_order"] = "DESC"

    elif any(word in question.split() for word in [
        "lowest",
        "minimum",
        "least",
        "smallest",
        "worst",
        "bottom"
    ]):

        sorting_info["sort_order"] = "ASC"

    elif "descending order" in question:

        sorting_info["sort_order"] = "DESC"

    elif "ascending order" in question:

        sorting_info["sort_order"] = "ASC"

    # Singular "which" questions should return one result
    singular_patterns = [
        r"\bwhich\s+product\s+category\b",
        r"\bwhich\s+category\b",
        r"\bwhich\s+payment\s+method\b",
        r"\bwhich\s+city\b",
        r"\bwhich\s+state\b",
        r"\bwhich\s+customer\b",
        r"\bwhich\s+order\s+status\b"
    ]

    if (
        sorting_info["sort_order"] is not None
        and any(
            re.search(pattern, question)
            for pattern in singular_patterns
        )
    ):

        sorting_info["limit"] = 1

    return sorting_info


# =====================================================
# 6. IDENTIFY FILTERS
# =====================================================

def identify_filters(question):

    question = normalize_question(question)

    filters = []

    # -------------------------------------------------
    # 6.1 ORDER STATUS
    # -------------------------------------------------

    statuses = [
        "delivered",
        "shipped",
        "canceled",
        "unavailable",
        "invoiced",
        "processing",
        "created",
        "approved"
    ]

    for status in statuses:

        if re.search(
            r"\b" + re.escape(status) + r"\b",
            question
        ):

            filters.append({
                "dimension": "order_status",
                "value": status
            })

    # -------------------------------------------------
    # 6.2 DELIVERY STATUS
    # -------------------------------------------------

    if re.search(r"\blate deliveries?\b", question):

        filters.append({
            "dimension": "delivery",
            "value": "Late"
        })

    # -------------------------------------------------
    # 6.3 CITY FILTER
    # -------------------------------------------------

    cities = {
        "sao paulo": "sao paulo",
        "rio de janeiro": "rio de janeiro",
        "belo horizonte": "belo horizonte",
        "brasilia": "brasilia",
        "curitiba": "curitiba",
        "porto alegre": "porto alegre",
        "salvador": "salvador",
        "fortaleza": "fortaleza",
        "recife": "recife"
    }

    for city, value in cities.items():

        if re.search(
            r"\b" + re.escape(city) + r"\b",
            question
        ):

            filters.append({
                "dimension": "location",
                "value": value
            })

            break

    # -------------------------------------------------
    # 6.4 PAYMENT METHOD FILTER
    # -------------------------------------------------

    payment_methods = {
        "credit card": "credit_card",
        "credit_card": "credit_card",
        "boleto": "boleto",
        "voucher": "voucher",
        "debit card": "debit_card",
        "debit_card": "debit_card"
    }

    for method, value in payment_methods.items():

        if re.search(
            r"\b" + re.escape(method) + r"\b",
            question
        ):

            filters.append({
                "dimension": "payment_method",
                "value": value
            })

            break

    # -------------------------------------------------
    # 6.5 YEAR FILTER
    # -------------------------------------------------

    year_match = re.search(
        r"\b(20\d{2})\b",
        question
    )

    if year_match:

        filters.append({
            "dimension": "time",
            "value": int(year_match.group(1))
        })

    return filters


# =====================================================
# 7. UNDERSTAND COMPLETE QUESTION
# =====================================================

def understand_question(question):

    metric = identify_metric(question)

    dimension = identify_dimension(question)

    sorting = identify_sorting(question)

    filters = identify_filters(question)

    return {

        "original_question": question,

        "normalized_question": normalize_question(question),

        "identified_metric": metric,

        "identified_dimension": dimension,

        "sort_order": sorting["sort_order"],

        "limit": sorting["limit"],

        "filters": filters

    }
