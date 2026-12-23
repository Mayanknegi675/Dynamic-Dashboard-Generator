
import pandas as pd

from agent.query_validator import validate_sql


def execute_query(sql, engine):

    try:
        # Validate SQL before database execution
        validate_sql(sql)

        # Execute query
        result = pd.read_sql_query(sql, engine)

        return {
            "success": True,
            "data": result,
            "error": None
        }

    except Exception as e:

        return {
            "success": False,
            "data": None,
            "error": str(e)
        }
