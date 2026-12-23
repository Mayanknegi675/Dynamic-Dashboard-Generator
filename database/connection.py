
import streamlit as st
from sqlalchemy import create_engine
from urllib.parse import quote_plus


@st.cache_resource
def get_engine():

    username = "postgres"
    password = st.secrets["DB_PASSWORD"]

    host = "localhost"
    port = "5432"
    database = "dynamic_dashboard_db"

    connection_string = (
        f"postgresql+psycopg2://{username}:"
        f"{quote_plus(password)}@{host}:{port}/{database}"
    )

    return create_engine(connection_string)
