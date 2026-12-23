
import sys
from pathlib import Path

import streamlit as st

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.connection import get_engine
from agent.question_understanding import understand_question
from agent.sql_generator import generate_sql
from agent.execute_query import execute_query
from agent.chart_generator import generate_chart


# Page configuration
st.set_page_config(
    page_title="Dynamic Dashboard Generator",
    page_icon="📊",
    layout="wide"
)

# Dashboard heading
st.title("📊 Dynamic Dashboard Generator")

st.write(
    "Ask questions about your Olist e-commerce data "
    "and automatically generate SQL queries, results and charts."
)

st.divider()


# Database connection
try:
    engine = get_engine()
    st.success("Database connected successfully!")
except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()


# User question
st.subheader("Ask your data a question")

question = st.text_input(
    "Enter your business question:",
    placeholder="Example: Which product category generated the highest revenue?"
)

if st.button("Generate Dashboard", type="primary"):

    if not question.strip():
        st.warning("Please enter a question.")
        st.stop()

    try:
        # Step 1: Understand question
        understanding = understand_question(question)

        st.subheader("Question Understanding")
        st.json(understanding)

        # Step 2: Generate SQL
        sql = generate_sql(understanding)

        st.subheader("Generated SQL")
        st.code(sql, language="sql")

        # Step 3: Execute SQL
        result = execute_query(sql, engine)

        if not result["success"]:
            st.error(f"Query execution failed: {result['error']}")
            st.stop()

        data = result["data"]

        # Step 4: Display results
        st.subheader("Query Results")
        st.dataframe(data, use_container_width=True)

        # Step 5: Generate chart
        fig, chart_type = generate_chart(data)

        st.subheader("Automatic Visualization")

        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "TABLE":
            st.info("The result contains no numeric metric to visualize.")
        else:
            st.info(f"Visualization type: {chart_type}")

    except Exception as e:
        st.error(f"Something went wrong: {e}")
