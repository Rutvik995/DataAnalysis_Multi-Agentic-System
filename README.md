# Data Analysis Multi-Agentic System

An interactive multi-agent AI system that takes natural language queries from users, fetches relevant data from a database, and automatically generates data visualizations. When user requirements are ambiguous or incomplete, the agent pauses execution to ask clarifying questions before proceeding.

## Features

* **Natural Language to Database Querying:** Translates user prompts into structured database queries to retrieve target datasets.
* **Automated Data Visualization:** Converts fetched data directly into visual charts and insights.
* **Human-in-the-Loop Clarification:** Detects ambiguous or underspecified user requests, pauses execution, and asks targeted follow-up questions before running the final analysis.
* **Multi-Agent Architecture:** Separates query understanding, database retrieval, clarification handling, and visualization generation across specialized agent steps.

## Project Structure

```text
DataAnalysis_Multi-Agentic-System/
├── app.py               # Main application entry point and multi-agent workflow
├── pyproject.toml       # Project metadata and build configuration
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
