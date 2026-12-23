# Dynamic-Dashboard-Generator
# Dynamic Dashboard Generator

### Natural Language to SQL | Python | PostgreSQL | Streamlit | Plotly

An interactive analytics application that allows users to ask business questions in natural language and automatically generates SQL queries, executes them against PostgreSQL, and produces suitable data visualizations.

## Project Overview

Traditional dashboards generally rely on predefined charts, KPIs, and filters. This project takes a different approach by allowing users to directly ask business questions instead of manually writing SQL queries.

For example:

- What is the average order value?
- Which product category generated the highest revenue in 2018?
- How many orders were delivered late?
- Which payment method is most popular?
- Show monthly revenue trends.
- How many unique customers have placed orders?

The application interprets the question, identifies the relevant business metric and dimensions, selects an approved analytical data source, generates SQL, validates and executes the query, and automatically selects an appropriate visualization.

## Key Features

- **Natural Language Question Understanding:** Identifies business metrics, dimensions, filters, sorting conditions, and result limits.
- **Semantic Layer:** Maps business terminology and synonyms to predefined metrics and approved database sources.
- **Dynamic SQL Generation:** Automatically constructs PostgreSQL queries based on the user's question.
- **SQL Validation:** Restricts query execution to approved analytical views and read-only SELECT queries.
- **Automated Query Execution:** Retrieves analytical results from PostgreSQL.
- **Automatic Visualization:** Selects appropriate visualizations based on the returned dataset.
- **Interactive Dashboard:** Provides a Streamlit interface for asking questions and exploring results.

## Project Architecture

```text
             User Business Question
                       |
                       v
              Question Understanding
                       |
                       v
                  Semantic Layer
                       |
                       v
                Source Selection
                       |
                       v
                SQL Generation
                       |
                       v
                 SQL Validator
                       |
                       v
                Query Execution
                       |
                       v
              PostgreSQL Database
                       |
                       v
              Automatic Chart Generator
                       |
                       v
                Streamlit Dashboard
```

## Dataset

This project uses the Brazilian E-Commerce Public Dataset by Olist.

Five source tables are used:

| Table | Description |
|---|---|
| customers | Customer information and location |
| orders | Order details and timestamps |
| products | Product and category information |
| order_items | Items, prices, and freight values |
| payments | Payment types, values, and installments |

### Dataset Scale

- 99,441 orders
- 99,441 customer records
- 32,951 product records
- 112,650 order-item records
- 103,886 payment records
- 96,096 distinct customer identities

## Analytical Capabilities and Results

The application supports business analysis across several areas:

| Analysis | Result or capability |
|---|---|
| Customer Analytics | Identified 96,096 unique customers |
| Delivery Analytics | Identified 6,534 late deliveries |
| Product Analytics | Identified Beleza Saude as the highest-revenue category in 2018 |
| Payment Analytics | Identified credit cards as the leading payment method by payment-record count |
| Revenue Analytics | Generated monthly revenue trends |
| KPI Analysis | Calculated overall average order value |

The highest-revenue product category in 2018 generated approximately 772K in product revenue.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development and data processing |
| PostgreSQL | Relational database and analytical queries |
| SQL | Data aggregation and business analysis |
| Pandas | Data manipulation |
| SQLAlchemy | Database connectivity |
| Streamlit | Interactive web application |
| Plotly | Dynamic data visualization |

## Project Structure

```text
Dynamic_dashboard_generator/
│
├── agent/
│   ├── question_understanding.py
│   ├── sql_generator.py
│   ├── execute_query.py
│   ├── query_validator.py
│   └── chart_generator.py
│
├── database/
│   └── connection.py
│
├── semantic_layer/
│   └── semantic_layer.json
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── raw/
│
├── outputs/
│
├── .streamlit/
│   └── secrets.toml
│
├── 01_dataset_exploration.ipynb
├── .gitignore
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Dynamic-Dashboard-Generator.git
cd Dynamic-Dashboard-Generator
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up PostgreSQL

- Install PostgreSQL.
- Create a database named `dynamic_dashboard_db`.
- Obtain the Olist dataset and place the five required CSV files in the appropriate data directory.
- Run the dataset exploration and database setup notebook to load the tables and create the analytical views.

### 5. Configure database credentials

Create `.streamlit/secrets.toml`:

```toml
DB_PASSWORD = "YOUR_POSTGRESQL_PASSWORD"
```

Replace the placeholder with your local PostgreSQL password.

Never commit this file to GitHub.

### 6. Run the application

```bash
streamlit run dashboard/app.py
```

Open the local application at:

```text
http://localhost:8501
```

## Example Business Questions

Try asking the application:

```text
Show monthly revenue trends

Which product category generated
the highest revenue in 2018?

Which payment method is most popular?

How many orders were delivered late?

How many unique customers have placed orders?

What is the average order value?
```

## Learning Outcomes

Through this project, I gained practical experience in:

- Translating business requirements into SQL queries.
- Building a semantic layer for consistent business metric definitions.
- Designing PostgreSQL analytical views.
- Developing modular Python applications.
- Implementing SQL validation and controlled query execution.
- Automating data visualization.
- Building interactive analytical applications using Streamlit.

## Current Limitations and Future Enhancements

The current application uses predefined business metrics, synonyms, and rule-based question understanding. It does not yet support unrestricted natural-language interpretation.

Planned enhancements:

- Conversational follow-up questions.
- More flexible natural-language understanding.
- Year-over-year and category-level comparisons.
- Automated business insights and explanations.
- CSV and Excel export functionality.
- Expanded question-understanding test coverage.

## Author

**Mayank Negi**

MSc Data Science | Aspiring Data Analyst

GitHub: https://github.com/Mayanknegi675

---

*This project was developed as a practical portfolio project to explore how natural-language interfaces, SQL automation, and data visualization can work together to simplify business analytics.*
