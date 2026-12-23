
import plotly.express as px
import plotly.graph_objects as go


def generate_chart(data):

    if data is None or data.empty:
        return None, "No data available to visualize."

    columns = data.columns.tolist()

    numeric_columns = data.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = data.select_dtypes(
        exclude="number"
    ).columns.tolist()

    # One-row result with a metric: KPI
    if len(data) == 1 and numeric_columns:

        metric = numeric_columns[0]
        value = data[metric].iloc[0]

        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=float(value),
                title={"text": metric.replace("_", " ").title()},
                number={"valueformat": ",.0f"}
            )
        )

        fig.update_layout(
            height=300,
            margin=dict(l=30, r=30, t=70, b=30)
        )

        return fig, "KPI"

    # No numeric column: table
    if not numeric_columns:
        return None, "TABLE"

    # Only numeric data
    if not categorical_columns:

        if len(data) == 1:
            return None, "KPI"

        fig = px.histogram(
            data,
            x=numeric_columns[0],
            title=f"Distribution of {numeric_columns[0]}"
        )

        return fig, "HISTOGRAM"

    category = categorical_columns[0]
    metric = numeric_columns[0]

    # Time-based data: line chart
    if any(
        word in category.lower()
        for word in ["month", "date", "year"]
    ):

        fig = px.line(
            data,
            x=category,
            y=metric,
            markers=True,
            title=f"{metric} Trend"
        )

        return fig, "LINE"

    # Payment or status breakdown: pie chart
    if (
        len(data) <= 6
        and any(
            word in category.lower()
            for word in ["payment", "status"]
        )
    ):

        fig = px.pie(
            data,
            names=category,
            values=metric,
            title=f"{metric} by {category}"
        )

        return fig, "PIE"

    # General categorical data: bar chart
    fig = px.bar(
        data,
        x=category,
        y=metric,
        title=f"{metric} by {category}"
    )

    fig.update_layout(
        xaxis_title=category,
        yaxis_title=metric,
        xaxis_tickangle=-45
    )

    return fig, "BAR"
