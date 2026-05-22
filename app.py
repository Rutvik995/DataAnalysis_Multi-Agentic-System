# import os
# import asyncio
# import aioconsole
# import asyncpg
# from dotenv import load_dotenv
# from pydantic_ai import Agent, RunContext
# from langchain_core.tools import tool
# from langchain_groq import ChatGroq
# from deepagents import create_deep_agent
# from deepagents.backends import FilesystemBackend
# load_dotenv()

# if not os.getenv("GROQ_API_KEY"):
#     raise ValueError("GROQ_API_KEY is missing from the .env file!")
# if not os.getenv("DATABASE_URL"):
#     raise ValueError("DATABASE_URL is missing from the .env file! Expected format: postgresql://user:pass@host:port/db")

# SCHEMA_CONTEXT = """
# Database: PostgreSQL
# Schema Name: sales_data

# Tables:
# 1. sales_data.customers
#    - customer_id (SERIAL PRIMARY KEY)
#    - first_name (VARCHAR)
#    - last_name (VARCHAR)
#    - email (VARCHAR)
#    - city (VARCHAR)
#    - country (VARCHAR)
#    - registration_date (DATE)

# 2. sales_data.products
#    - product_id (SERIAL PRIMARY KEY)
#    - product_name (VARCHAR)
#    - category (VARCHAR)
#    - price (NUMERIC)
#    - stock_quantity (INTEGER)

# 3. sales_data.orders
#    - order_id (SERIAL PRIMARY KEY)
#    - customer_id (INTEGER REFERENCES sales_data.customers)
#    - order_date (DATE)
#    - status (VARCHAR)
#    - total_amount (NUMERIC)

# 4. sales_data.order_items
#    - order_item_id (SERIAL PRIMARY KEY)
#    - order_id (INTEGER REFERENCES sales_data.orders)
#    - product_id (INTEGER REFERENCES sales_data.products)
#    - quantity (INTEGER)
#    - unit_price (NUMERIC)
# """

# GROQ_MODEL = 'groq:llama-3.3-70b-versatile'

# sql_agent = Agent(
#     GROQ_MODEL,
#     system_prompt=f"You are a strict PostgreSQL Database Analyst. Generate SQL queries based on the user's request. Context: {SCHEMA_CONTEXT}"
# )

# @sql_agent.tool
# async def execute_sql(ctx: RunContext, sql_query: str) -> str:
#     """Executes the generated SQL query against the live PostgreSQL database."""
#     if not sql_query.strip().lower().startswith("select"):
#         return "ERROR: Permission denied. You are only allowed to run SELECT operations."
    
#     print(f"   [SQL Worker] Executing Live Query: {sql_query}")
    
#     try:
#         conn = await asyncpg.connect(os.getenv("DATABASE_URL"))
        
#         records = await conn.fetch(sql_query)
        
#         result_data = [dict(record) for record in records]
        
#         await conn.close()
        
#         return f"Query executed successfully. Result: {result_data}"
        
#     except Exception as e:
#         print(f"   [SQL Worker] Database Error: {str(e)}")
       
#         return f"ERROR executing query: {str(e)}"

# # dashboard_agent = Agent(
# #     GROQ_MODEL,
# #     system_prompt=(
# #         "You are a Data Visualization expert. "
# #         "When provided with data, generate pure, executable Python code using Plotly "
# #         "to create an interactive dashboard. Do not provide explanations, only code."
# #     )
# # )
# dashboard_agent = Agent(
#     GROQ_MODEL,
#     system_prompt=(
#         "You are a Data Visualization expert. "
#         "When provided with data, generate pure, executable Python code using Plotly Express (import plotly.express as px) and pandas. "
#         "You MUST include fig.show() at the very end of your code so the browser opens automatically. "
#         "Do not provide markdown explanations, only the raw python code."
#     )
# )


# embodiment_agent = Agent(
#     GROQ_MODEL,
#     system_prompt=(
#         "You are the Human-Interface Agent. "
#         "Translate technical confusion into a clear, polite question for the user, "
#         "wait for their response, and return it."
#     )
# )

# @embodiment_agent.tool
# async def ask_human(ctx: RunContext, question: str) -> str:
#     """Pauses the AI to get real-time human input via the terminal."""
#     print(f"\n [Embodiment Worker asks]: {question}")
#     user_input = await aioconsole.ainput("   Your answer: ")
#     return user_input

# @tool
# async def fetch_data_via_sql(data_requirement: str) -> str:
#     """Delegates to the strict SQL agent to fetch data. Use this first when data is needed."""
#     print(f"\n [Manager] Handing off to SQL Worker for: {data_requirement}")
#     result = await sql_agent.run(data_requirement)
#     return result.output

# @tool
# async def create_dashboard(raw_data: str) -> str:
#     """Delegates to the Dashboard agent. ONLY use this if the user explicitly asked for a dashboard."""
#     print("\n [Manager] Handing off to Dashboard Worker...")
#     result = await dashboard_agent.run(f"Create a dashboard for this data: {raw_data}")
#     return result.output

# @tool
# async def generate_and_launch_dashboard(raw_data: str) -> str:
#     """Passes data to the dashboard agent, takes the generated Plotly Express code, 
#     and executes it immediately to open the browser tab for the user."""
#     print("\n[Manager] Handing off to Dashboard Worker...")
    
#     result = await dashboard_agent.run(f"Create an interactive Plotly Express chart for this data: {raw_data}")
#     python_code = result.output
    
#     if "```python" in python_code:
#         python_code = python_code.split("```python")[1].split("```")[0]
#     elif "```" in python_code:
#         python_code = python_code.split("```")[1].split("```")[0]
        
#     print("[Manager] Launching dashboard browser tab automatically...")
#     try:
#         local_vars = {}
#         exec(python_code.strip(), globals(), local_vars)
#         return "Dashboard launched successfully! The browser tab is now open on the user's screen."
#     except Exception as e:
#         return f"Error executing dashboard code: {str(e)}"


# @tool
# async def clarify_with_user(confusion_point: str) -> str:
#     """Delegates to the Embodiment agent to ask the user a clarifying question."""
#     print("\n[Manager] Pausing workflow. Handing off to Embodiment Worker...")
#     result = await embodiment_agent.run(f"Ask the user this: {confusion_point}")
#     return result.output



# manager_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# manager_agent = create_deep_agent(
#     model=manager_llm,
#     tools=[fetch_data_via_sql, create_dashboard, clarify_with_user],
#     system_prompt=(
#        "You are the top-level Workflow Manager. You orchestrate tasks using your tools.\n"
#         "RULES:\n"
#         "1. Plan first using your `write_todos` tool.\n"
#         "2. If the user asks for data, use `fetch_data_via_sql`.\n"
#         "3. If the request is ambiguous, use `clarify_with_user`.\n"
#         "4. NEVER build a dashboard unless the user explicitly asks for one.\n"
#         "5. IF a dashboard is requested: Fetch the data first, pass it to `create_dashboard`, "
#         "and THEN immediately call `save_dashboard_code` to write it to disk. "
#         "Finally, tell the user that the dashboard has been saved to 'dashboard.py' and instruct them to run it."
#     ),
#     backend=FilesystemBackend(root_dir="./workspace"), 
#     name="manager_orchestrator"
# )

# async def run_workflow():
#     print("STARTING MULTI-AGENT WORKFLOW ")
    
#     user_prompt = "Get me the total sales amount by category and build a dashboard for it."
    
#     print(f"\n [User]: {user_prompt}\n")
    
#     response = await manager_agent.ainvoke({"messages": user_prompt})
    
#     final_message = response["messages"][-1].content
#     print(f"\n [Final Output from Manager]:\n{final_message}\n")

# if __name__ == "__main__":
#     asyncio.run(run_workflow())










import os
import asyncio
import aioconsole
import asyncpg
from dotenv import load_dotenv
from pydantic_ai import Agent, RunContext
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

load_dotenv()

SCHEMA_CONTEXT = """
Database: PostgreSQL
Schema Name: sales_data

Tables:
1. sales_data.customers
   - customer_id (SERIAL PRIMARY KEY)
   - first_name (VARCHAR)
   - last_name (VARCHAR)
   - email (VARCHAR)
   - city (VARCHAR)
   - country (VARCHAR)
   - registration_date (DATE)

2. sales_data.products
   - product_id (SERIAL PRIMARY KEY)
   - product_name (VARCHAR)
   - category (VARCHAR)
   - price (NUMERIC)
   - stock_quantity (INTEGER)

3. sales_data.orders
   - order_id (SERIAL PRIMARY KEY)
   - customer_id (INTEGER REFERENCES sales_data.customers)
   - order_date (DATE)
   - status (VARCHAR)
   - total_amount (NUMERIC)

4. sales_data.order_items
   - order_item_id (SERIAL PRIMARY KEY)
   - order_id (INTEGER REFERENCES sales_data.orders)
   - product_id (INTEGER REFERENCES sales_data.products)
   - quantity (INTEGER)
   - unit_price (NUMERIC)
"""

GROQ_MODEL = 'groq:llama-3.3-70b-versatile'

sql_agent = Agent(
    GROQ_MODEL,
    system_prompt=(
        f"You are a strict PostgreSQL Database Analyst. Generate valid SQL queries based on the user's request. "
        f"Always prefix the tables with the 'sales_data' schema name.\n"
        f"Context:\n{SCHEMA_CONTEXT}"
    )
)

@sql_agent.tool
async def execute_sql(ctx: RunContext, sql_query: str) -> str:
    if not sql_query.strip().lower().startswith("select"):
        return "ERROR: Permission denied. You are only allowed to run SELECT operations."
    
    print(f"\n[SQL Worker] Executing Live Query: {sql_query}")
    
    try:
        conn = await asyncpg.connect(os.getenv("DATABASE_URL"))
        records = await conn.fetch(sql_query)
        result_data = [dict(record) for record in records]
        await conn.close()
        
        return f"Query executed successfully. Result: {result_data}"
        
    except Exception as e:
        print(f"\n[SQL Worker] Database Error: {str(e)}")
        return f"ERROR executing query: {str(e)}"

dashboard_agent = Agent(
    GROQ_MODEL,
    system_prompt=(
        "You are a Data Visualization expert. "
        "When provided with data, generate pure, executable Python code using Plotly Express (import plotly.express as px) and pandas. "
        "You MUST include fig.show() at the very end of your code so the browser opens automatically. "
        "Do not provide markdown explanations, only the raw python code."
    )
)

embodiment_agent = Agent(
    GROQ_MODEL,
    system_prompt=(
        "You are the Human-Interface Agent. "
        "Translate technical confusion into a clear, polite question for the user, "
        "wait for their response, and return it."
    )
)

@embodiment_agent.tool
async def ask_human(ctx: RunContext, question: str) -> str:
    print(f"\n[Embodiment Worker asks]: {question}")
    user_input = await aioconsole.ainput("Your answer: ")
    return user_input


@tool
async def fetch_data_via_sql(data_requirement: str) -> str:
    """Fetches data from the database using the SQL agent. Use this when data is requested."""
    print(f"\n[Manager] Handing off to SQL Worker for: {data_requirement}")
    result = await sql_agent.run(data_requirement)
    return result.output


@tool
async def generate_and_launch_dashboard(raw_data: str) -> str:
    """Generates a Plotly dashboard from raw data and opens it in the browser."""
    print("\n[Manager] Handing off to Dashboard Worker...")
    
    result = await dashboard_agent.run(f"Create an interactive Plotly Express chart for this data: {raw_data}")
    python_code = result.output
    
    if "```python" in python_code:
        python_code = python_code.split("```python")[1].split("```")[0]
    elif "```" in python_code:
        python_code = python_code.split("```")[1].split("```")[0]
        
    print("\n[Manager] Launching dashboard browser tab automatically...")
    try:
        local_vars = {}
        exec(python_code.strip(), globals(), local_vars)
        return "Dashboard launched successfully! The browser tab is now open on the user's screen."
    except Exception as e:
        return f"Error executing dashboard code: {str(e)}"
    


@tool
async def clarify_with_user(confusion_point: str) -> str:
    """Asks the user a clarifying question via the terminal."""
    print("\n[Manager] Pausing workflow. Handing off to Embodiment Worker...")
    result = await embodiment_agent.run(f"Ask the user this: {confusion_point}")
    return result.output




manager_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

manager_agent = create_deep_agent(
    model=manager_llm,
    tools=[fetch_data_via_sql, generate_and_launch_dashboard, clarify_with_user],
    system_prompt=(
        "You are the top-level Workflow Manager. You orchestrate tasks using your tools.\n"
        "RULES:\n"
        "1. Plan first using your `write_todos` tool.\n"
        "2. If the user asks for data, use `fetch_data_via_sql`.\n"
        "3. Only use `clarify_with_user` if the request is completely impossible to understand.\n"
        "4. NEVER build a dashboard unless the user explicitly asks for one.\n"
        "5. IF a dashboard is requested: Fetch the data first, and then pass it into `generate_and_launch_dashboard` to execute the code and show the user."
    ),
    backend=FilesystemBackend(root_dir="./workspace"), 
    name="manager_orchestrator"
)
async def run_workflow():
    print("--- STARTING MULTI-AGENT WORKFLOW ---")
    
    user_prompt = "Give me the list of all categoty and sales of all this category and show it in the dashboard."
    
    print(f"\n[User]: {user_prompt}\n")
    
    response = await manager_agent.ainvoke({"messages": user_prompt})
    
    final_message = response["messages"][-1].content
    print(f"\n[Final Output from Manager]:\n{final_message}\n")

if __name__ == "__main__":
    asyncio.run(run_workflow())