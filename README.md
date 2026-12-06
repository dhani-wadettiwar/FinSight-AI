# FinSight AI – Agentic Financial Analyst

FinSight AI is an AI-powered financial analysis application that helps users understand their income, expenses, savings, and spending patterns. It combines structured financial data analysis with Retrieval-Augmented Generation (RAG) to answer financial questions using database records and uploaded financial documents.

## Features

- **AI Financial Assistant:** Ask questions about your financial data in natural language.
- **PostgreSQL Integration:** Store and analyze structured financial transactions.
- **RAG-Based Document Analysis:** Retrieve information from financial PDF documents using ChromaDB.
- **Intelligent Tool Selection:** Hybrid rule-based and LLM-powered routing selects SQL, RAG, or combined analysis.
- **LangGraph Workflow:** Coordinates the financial question-answering process.
- **Financial Dashboard:** View income, expenses, remaining balance, and savings.
- **Spending Analytics:** Visualize category-wise expenses and monthly financial trends.
- **AI Recommendations:** Generate personalized financial insights based on recorded financial data.
- **Transaction Management:** Filter transactions and export data to CSV.

## Technologies Used

- Python
- Streamlit
- PostgreSQL
- ChromaDB
- LangChain
- LangGraph
- Ollama
- Plotly
- Pandas

## System Architecture

1. User enters a financial question through the Streamlit interface.
2. The agent determines which tool is required.
3. PostgreSQL handles structured financial queries.
4. ChromaDB retrieves relevant information from uploaded financial documents.
5. The LangGraph workflow coordinates the analysis.
6. Ollama generates natural-language responses and financial recommendations.
7. Results are displayed through the interactive dashboard.

## Project Structure

```text
FinSight-AI/
│
├── app.py
├── agent.py
├── database.py
├── insights.py
├── rag_chat.py
├── llm.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/FinSight-AI.git
cd FinSight-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database and configure your database connection using your own local environment variables.

### 5. Set up Ollama

Install Ollama and download the required models:

```bash
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

Make sure Ollama is running before launching the application.

### 6. Run the application

```bash
streamlit run app.py
```

## Note

This project is developed for educational and demonstration purposes. Use synthetic or anonymized financial data when testing or sharing the application.

## Future Improvements

- Multi-user authentication and personalized financial profiles.
- Improved conversational memory.
- Advanced financial forecasting.
- More detailed financial reports and visualizations.
- Deployment with secure cloud infrastructure.