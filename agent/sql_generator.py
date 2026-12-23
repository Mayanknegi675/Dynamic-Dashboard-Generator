
import json
from pathlib import Path


# 1. LOAD SEMANTIC LAYER
BASE_DIR = Path(__file__).resolve().parent.parent
SEMANTIC_FILE = BASE_DIR / "semantic_layer" / "semantic_layer.json"

with open(SEMANTIC_FILE, "r", encoding="utf-8") as file:
    semantic_layer = json.load(file)


# 2. APPROVED DATABASE VIEWS AND THEIR COLUMNS
SOURCE_COLUMNS = {
    "vw_order_overview": {
        "order_id", "customer_id", "customer_city", "customer_state",
        "order_status", "order_purchase_timestamp", "total_item_lines",
        "product_revenue", "freight_revenue", "payment_count",
        "total_payment"
    },

    "vw_monthly_sales": {
        "sales_month", "total_orders", "product_revenue",
        "freight_revenue", "total_revenue", "average_order_value"
    },

    "vw_category_performance": {
        "product_category", "total_items", "total_orders",
        "product_revenue", "freight_revenue", "average_item_price"
    },

    "vw_category_yearly_performance": {
        "sales_year", "product_category", "total_items",
        "total_orders", "product_revenue", "freight_revenue",
        "average_item_price"
    },

    "vw_payment_performance": {
        "payment_type", "total_payment_records", "total_orders",
        "total_payment_value", "average_payment_per_record",
        "average_installments"
    },

    "vw_customer_performance": {
        "customer_unique_id", "total_orders",
        "lifetime_payment_value", "average_payment_per_order",
        "first_order_date", "latest_order_date"
    },

    "vw_delivery_performance": {
        "order_id", "customer_id", "customer_city", "customer_state",
        "actual_delivery_days", "expected_delivery_days",
        "delivery_delay_days", "delivery_status"
    }
}

ALLOWED_SOURCES = set(SOURCE_COLUMNS.keys())


# 3. MAP DIMENSIONS TO DATABASE COLUMNS
DIMENSION_COLUMNS = {
    "location": {
        "source": "vw_order_overview",
        "columns": ["customer_city", "customer_state"]
    },
    "product_category": {
        "source": "vw_category_performance",
        "columns": ["product_category"]
    },
    "order_status": {
        "source": "vw_order_overview",
        "columns": ["order_status"]
    },
    "payment_method": {
        "source": "vw_payment_performance",
        "columns": ["payment_type"]
    },
    "time": {
        "source": "vw_order_overview",
        "columns": ["order_purchase_timestamp"]
    },
    "customer": {
        "source": "vw_customer_performance",
        "columns": ["customer_unique_id"]
    },
    "delivery": {
        "source": "vw_delivery_performance",
        "columns": [
            "delivery_status",
            "delivery_delay_days",
            "actual_delivery_days"
        ]
    }
}


# 4. VALIDATE SOURCE AND COLUMN
def validate_column(source, column):

    if source not in ALLOWED_SOURCES:
        raise ValueError(f"Unsupported database view: {source}")

    if column not in SOURCE_COLUMNS[source]:
        raise ValueError(
            f"Column '{column}' does not exist in '{source}'."
        )


# 5. SELECT CORRECT SOURCE
def select_source(metric, dimension=None, filters=None):

    if metric not in semantic_layer["metrics"]:
        raise ValueError(f"Unsupported metric: {metric}")

    metric_info = semantic_layer["metrics"][metric]
    metric_source = metric_info["source"]

    if metric_source not in ALLOWED_SOURCES:
        raise ValueError(f"Unsupported source: {metric_source}")

    if dimension is None:
        return metric_source

    dimension_info = DIMENSION_COLUMNS.get(dimension)

    if dimension_info is None:
        raise ValueError(f"Unsupported dimension: {dimension}")

    dimension_source = dimension_info["source"]
    filters = filters or []

    has_year_filter = any(
        item["dimension"] == "time"
        for item in filters
    )

    # Monthly revenue trends
    if metric == "total_payment_value" and dimension == "time":
        selected_source = "vw_monthly_sales"

    # Yearly category performance
    elif (
        metric == "product_revenue"
        and dimension == "product_category"
        and has_year_filter
    ):
        selected_source = "vw_category_yearly_performance"

    # General category performance
    else:
        source_overrides = {
            ("product_revenue", "product_category"):
                "vw_category_performance"
        }

        selected_source = source_overrides.get(
            (metric, dimension),
            metric_source
        )

    if selected_source not in ALLOWED_SOURCES:
        raise ValueError(
            f"Unsupported source: {selected_source}"
        )

    if selected_source not in (
        dimension_source,
        "vw_category_yearly_performance",
        "vw_monthly_sales"
    ):
        raise ValueError(
            f"Metric '{metric}' and dimension '{dimension}' "
            "cannot be combined using the available views."
        )

    return selected_source


# 6. GENERATE SQL

# 6. GENERATE SQL
def generate_sql(understood_question):

    metric = understood_question.get("identified_metric")

    if not metric:
        raise ValueError("Could not identify a metric.")

    if metric not in semantic_layer["metrics"]:
        raise ValueError(f"Unsupported metric: {metric}")

    metric_info = semantic_layer["metrics"][metric]

    dimension = understood_question.get("identified_dimension")
    filters = understood_question.get("filters", [])

    source = select_source(metric, dimension, filters)

    column = metric_info["column"]
    aggregation = metric_info["aggregation"]

    # 6.1 HANDLE OVERALL AVERAGE ORDER VALUE
    # Calculate one overall KPI instead of returning monthly rows.
    
    # 6.1 HANDLE OVERALL AVERAGE ORDER VALUE
    # Calculate one overall KPI instead of returning monthly rows.
    if metric == "average_order_value" and dimension is None:

        sql = """
        SELECT
            SUM(total_revenue)
            / NULLIF(SUM(total_orders), 0)
            AS average_order_value
        FROM vw_monthly_sales
        """

        where_parts = []

        for filter_item in filters:
            if filter_item["dimension"] == "time":
                year = int(filter_item["value"])
                where_parts.append(
                    f"EXTRACT(YEAR FROM sales_month) = {year}"
                )
            else:
                raise ValueError(
                    "Unsupported filter for overall average order value."
                )

        if where_parts:
            sql += "\nWHERE " + " AND ".join(where_parts)

        return sql.strip() + ";"

    # 6.2 HANDLE MONTHLY PAYMENT VALUE
    if (
        source == "vw_monthly_sales"
        and metric == "total_payment_value"
    ):
        column = "total_revenue"
        aggregation = "NOT_REQUIRED"

    validate_column(source, column)

    # 7. HANDLE AGGREGATION
    if aggregation == "SUM":
        metric_expression = f"SUM({column})"

    elif aggregation == "COUNT":
        metric_expression = f"COUNT({column})"

    elif aggregation == "COUNT_DISTINCT":
        metric_expression = f"COUNT(DISTINCT {column})"

    elif aggregation == "NOT_REQUIRED":
        metric_expression = column

    else:
        raise ValueError(
            f"Unsupported aggregation: {aggregation}"
        )

    select_parts = [
        f"{metric_expression} AS {metric}"
    ]

    group_by_parts = []
    where_parts = []

    # 8. HANDLE DIMENSION
    # Unique customer count should be a single KPI.
    # Do not group it by individual customer IDs.
    skip_customer_dimension = (
        metric == "unique_customers"
        and dimension == "customer"
    )

    if dimension and not skip_customer_dimension:

        if (
            source == "vw_monthly_sales"
            and dimension == "time"
        ):
            dimension_column = "sales_month"

        else:
            dimension_info = DIMENSION_COLUMNS[dimension]
            dimension_column = dimension_info["columns"][0]

        validate_column(source, dimension_column)

        select_parts.insert(0, dimension_column)
        group_by_parts.append(dimension_column)

    # 9. HANDLE FILTERS
    for filter_item in filters:

        filter_dimension = filter_item["dimension"]
        filter_value = filter_item["value"]

        if filter_dimension == "order_status":
            filter_column = "order_status"

        elif filter_dimension == "location":
            filter_column = "customer_city"

        elif filter_dimension == "payment_method":
            filter_column = "payment_type"

        elif filter_dimension == "delivery":
            filter_column = "delivery_status"

        elif filter_dimension == "time":

            year = int(filter_value)

            if source == "vw_category_yearly_performance":
                where_parts.append(
                    f"sales_year = {year}"
                )

            elif source == "vw_monthly_sales":
                where_parts.append(
                    f"EXTRACT(YEAR FROM sales_month) = {year}"
                )

            else:
                validate_column(
                    source,
                    "order_purchase_timestamp"
                )

                where_parts.append(
                    "EXTRACT(YEAR FROM order_purchase_timestamp) "
                    f"= {year}"
                )

            continue

        else:
            raise ValueError(
                f"Unsupported filter dimension: {filter_dimension}"
            )

        validate_column(source, filter_column)

        safe_value = str(filter_value).replace("'", "''")

        where_parts.append(
            f"{filter_column} = '{safe_value}'"
        )

    # 10. BUILD QUERY
    sql = "SELECT " + ", ".join(select_parts)

    sql += f"\nFROM {source}"

    if where_parts:
        sql += "\nWHERE " + " AND ".join(where_parts)

    # Pre-aggregated monthly view does not need GROUP BY
    if (
        group_by_parts
        and source != "vw_monthly_sales"
    ):
        sql += "\nGROUP BY " + ", ".join(group_by_parts)

    # 11. HANDLE SORTING
    sorting = understood_question.get("sort_order")
    limit = understood_question.get("limit")

    # Monthly trends should be displayed chronologically
    if (
        source == "vw_monthly_sales"
        and dimension == "time"
        and sorting is None
    ):
        sql += "\nORDER BY sales_month ASC"

    elif sorting is not None:

        if sorting not in ("ASC", "DESC"):
            raise ValueError("Invalid sorting direction.")

        if group_by_parts:
            sql += f"\nORDER BY {metric} {sorting}"

    # 12. HANDLE LIMIT
    if limit is not None:
        sql += f"\nLIMIT {int(limit)}"

    return sql + ";"


   