
# ============================================================
# FINSIGHT AI - AGENTIC FINANCIAL ANALYST
# PostgreSQL + ChromaDB RAG + LangGraph + Ollama
# Hybrid Rule-Based and LLM Tool Selection
# Metric-Aware Financial Comparison
# AI-Powered Financial Advice
# ============================================================

import re

from database import connect_db
from rag_chat import generate_document_answer
from insights import generate_financial_insights
from llm import generate_response, generate_financial_recommendations

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END, MessagesState


# ============================================================
# 1. POSTGRESQL FINANCIAL SQL TOOL
# ============================================================

@tool
def financial_sql_tool(question: str) -> str:
    """
    Analyze financial transactions stored in PostgreSQL.
    Use for income, expenses, savings, balances,
    category spending and monthly financial reports.
    """

    connection = None
    cursor = None

    try:

        connection = connect_db()

        if connection is None:
            return "PostgreSQL database connection failed."

        cursor = connection.cursor()

        q = question.lower().strip()

        # A. Highest expense category

        if (
            "highest" in q
            or "most" in q
            or "biggest" in q
            or "largest" in q
            or "where does most" in q
        ):

            cursor.execute("""
                SELECT category, SUM(amount)
                FROM transactions
                WHERE transaction_type ILIKE 'Expense'
                GROUP BY category
                ORDER BY SUM(amount) DESC
                LIMIT 1
            """)

            result = cursor.fetchone()

            if result:
                return (
                    f"Highest expense category: {result[0]}. "
                    f"Amount: Rs. {result[1]}."
                )

            return "No expense records found."

        # B. Monthly income

        if ("monthly" in q or "month" in q) and (
            "income" in q or "earning" in q
        ):

            cursor.execute("""
                SELECT
                    TO_CHAR(
                        DATE_TRUNC('month', transaction_date),
                        'Month YYYY'
                    ),
                    SUM(amount)
                FROM transactions
                WHERE transaction_type ILIKE 'Income'
                GROUP BY DATE_TRUNC('month', transaction_date)
                ORDER BY DATE_TRUNC('month', transaction_date)
            """)

            results = cursor.fetchall()

            if not results:
                return "No monthly income records found."

            answer = "MONTHLY INCOME REPORT:\n"

            for month, amount in results:
                answer += f"{month.strip()}: Rs. {amount}\n"

            return answer

        # C. Monthly expenses

        if ("monthly" in q or "month" in q) and (
            "expense" in q or "spending" in q or "spent" in q
        ):

            cursor.execute("""
                SELECT
                    TO_CHAR(
                        DATE_TRUNC('month', transaction_date),
                        'Month YYYY'
                    ),
                    SUM(amount)
                FROM transactions
                WHERE transaction_type ILIKE 'Expense'
                GROUP BY DATE_TRUNC('month', transaction_date)
                ORDER BY DATE_TRUNC('month', transaction_date)
            """)

            results = cursor.fetchall()

            if not results:
                return "No monthly expense records found."

            answer = "MONTHLY EXPENSE REPORT:\n"

            for month, amount in results:
                answer += f"{month.strip()}: Rs. {amount}\n"

            return answer

        # D. Total income

        if (
            "income" in q
            or "earning" in q
            or "salary" in q
            or "paycheck" in q
        ):

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE transaction_type ILIKE 'Income'
            """)

            result = cursor.fetchone()[0]

            return (
                f"Your total recorded income is Rs. {result}."
            )

        # E. Savings and remaining balance

        if "saving" in q or "balance" in q or "remaining" in q:

            cursor.execute("""
                SELECT
                    COALESCE(
                        SUM(
                            CASE
                                WHEN transaction_type ILIKE 'Income'
                                THEN amount
                                ELSE 0
                            END
                        ), 0
                    )
                    -
                    COALESCE(
                        SUM(
                            CASE
                                WHEN transaction_type ILIKE 'Expense'
                                THEN amount
                                ELSE 0
                            END
                        ), 0
                    )
                FROM transactions
            """)

            result = cursor.fetchone()[0]

            return (
                f"Your remaining balance is Rs. {result}."
            )

        # F. Category-wise expenses

        cursor.execute("""
            SELECT DISTINCT category
            FROM transactions
            WHERE transaction_type ILIKE 'Expense'
              AND category IS NOT NULL
        """)

        categories = [
            row[0] for row in cursor.fetchall()
        ]

        matched_category = next(
            (
                category
                for category in categories
                if category.lower() in q
            ),
            None
        )

        if matched_category:

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE transaction_type ILIKE 'Expense'
                  AND category ILIKE %s
            """, (matched_category,))

            result = cursor.fetchone()[0]

            return (
                f"Your total spending on {matched_category} "
                f"is Rs. {result}."
            )

        # G. Total expenses

        if (
            "expense" in q
            or "spending" in q
            or "spent" in q
            or "expenditure" in q
        ):

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE transaction_type ILIKE 'Expense'
            """)

            result = cursor.fetchone()[0]

            return f"Your total expenses are Rs. {result}."

        return (
            "I could not identify the requested SQL analysis. "
            "Try asking about income, expenses, savings, "
            "category spending or monthly expenses."
        )

    except Exception as e:

        return f"PostgreSQL error: {str(e)}"

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# 2. CHROMADB RAG TOOL
# ============================================================

@tool
def financial_rag_tool(question: str) -> str:
    """
    Search uploaded financial PDF documents using ChromaDB.
    """

    try:

        answer = generate_document_answer(question)

        return str(answer)

    except Exception as e:

        return f"ChromaDB RAG error: {str(e)}"


# ============================================================
# 3. FINANCIAL INSIGHTS TOOL
# ============================================================

@tool
def financial_insights_tool(question: str) -> str:
    """
    Generate a complete financial report using PostgreSQL.
    """

    try:

        result = generate_financial_insights()

        if result is not None and str(result).strip():

            return str(result)

        return "No financial insights could be generated."

    except Exception as e:

        return f"Financial insights error: {str(e)}"


# ============================================================
# 4. AI FINANCIAL ADVICE TOOL
# ============================================================

@tool
def financial_advice_tool(question: str) -> str:
    """
    Generate personalized financial recommendations
    using actual PostgreSQL transaction data.
    Use for saving money, reducing expenses,
    improving savings and budgeting advice.
    """

    connection = None
    cursor = None

    try:

        connection = connect_db()

        if connection is None:
            return "PostgreSQL database connection failed."

        cursor = connection.cursor()

        # A. Overall financial summary

        cursor.execute("""
            SELECT
                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type ILIKE 'Income'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS total_income,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type ILIKE 'Expense'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS total_expenses

            FROM transactions
        """)

        summary = cursor.fetchone()

        total_income = float(summary[0])
        total_expenses = float(summary[1])

        remaining_balance = total_income - total_expenses

        expense_percentage = (
            total_expenses / total_income * 100
            if total_income > 0 else 0
        )

        savings_percentage = (
            remaining_balance / total_income * 100
            if total_income > 0 else 0
        )

        # B. Category-wise expense summary

        cursor.execute("""
            SELECT
                category,
                SUM(amount) AS total_amount

            FROM transactions

            WHERE transaction_type ILIKE 'Expense'

            GROUP BY category

            ORDER BY total_amount DESC
        """)

        category_results = cursor.fetchall()

        category_lines = []

        for category, amount in category_results:

            amount = float(amount)

            percentage = (
                amount / total_expenses * 100
                if total_expenses > 0 else 0
            )

            category_lines.append(
                f"{category}: Rs. {amount:,.2f} "
                f"({percentage:.2f}% of total expenses)"
            )

        category_text = (
            "\n".join(category_lines)
            if category_lines
            else "No expense records available."
        )

        # C. Monthly financial summary

        cursor.execute("""
            SELECT
                TO_CHAR(
                    DATE_TRUNC('month', transaction_date),
                    'Mon YYYY'
                ) AS month,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type ILIKE 'Income'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS monthly_income,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type ILIKE 'Expense'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS monthly_expenses

            FROM transactions

            GROUP BY DATE_TRUNC('month', transaction_date)

            ORDER BY DATE_TRUNC('month', transaction_date) DESC

            LIMIT 6
        """)

        monthly_results = cursor.fetchall()

        monthly_lines = []

        for month, monthly_income, monthly_expenses in monthly_results:

            monthly_income = float(monthly_income)
            monthly_expenses = float(monthly_expenses)

            monthly_balance = monthly_income - monthly_expenses

            monthly_lines.append(
                f"{month}: "
                f"Income Rs. {monthly_income:,.2f}, "
                f"Expenses Rs. {monthly_expenses:,.2f}, "
                f"Balance Rs. {monthly_balance:,.2f}"
            )

        monthly_text = (
            "\n".join(monthly_lines)
            if monthly_lines
            else "No monthly records available."
        )

        # D. Prepare actual financial context

        financial_data = f"""
FINSIGHT AI - PERSONAL FINANCIAL ANALYSIS

OVERALL FINANCIAL SUMMARY

Total Recorded Income: Rs. {total_income:,.2f}

Total Recorded Expenses: Rs. {total_expenses:,.2f}

Remaining Balance: Rs. {remaining_balance:,.2f}

Expense Percentage of Income: {expense_percentage:.2f}%

Savings Percentage of Income: {savings_percentage:.2f}%


CATEGORY-WISE EXPENSES

{category_text}


MONTHLY FINANCIAL HISTORY
(Latest six available months)

{monthly_text}


USER'S QUESTION

{question}
"""

        # E. Generate AI recommendations

        recommendations = generate_financial_recommendations(
            financial_data
        )

        return str(recommendations)

    except Exception as e:

        return f"Financial advice error: {str(e)}"

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ============================================================
# 5. REGISTER TOOLS
# ============================================================

tools = [
    financial_sql_tool,
    financial_rag_tool,
    financial_insights_tool,
    financial_advice_tool
]


# ============================================================
# 6. SAVINGS AND FINANCIAL ADVICE QUESTION DETECTION
# ============================================================

def is_advice_question(question):

    q = question.lower().strip()

    advice_phrases = [

        "how can i save",
        "how do i save",
        "how to save",
        "save more money",
        "saving money",
        "saving tips",
        "money saving tips",
        "reduce my expenses",
        "reduce expenses",
        "cut my expenses",
        "cut down expenses",
        "reduce my spending",
        "spend less",
        "spending less",
        "improve my savings",
        "increase my savings",
        "improve savings",
        "save money every month",
        "save more every month",
        "monthly saving plan",
        "monthly savings plan",
        "budget advice",
        "budgeting advice",
        "manage my budget",
        "manage my expenses",
        "financial advice",
        "money management tips",
        "how can i manage my money",
        "how should i manage my money",
        "how can i improve my financial",
        "how can i spend wisely",
        "how to control expenses"
    ]

    return any(
        phrase in q
        for phrase in advice_phrases
    )


# ============================================================
# 7. FALLBACK KEYWORD-BASED ROUTING
# ============================================================

def fallback_select_tool(question):

    q = question.lower()

    # A. Savings and financial advice

    if is_advice_question(q):
        return "advice"

    # B. Comparison requests

    combined_words = [
        "compare",
        "comparison",
        "difference between",
        "cross-check",
        "cross check",
        "verify against",
        "match with"
    ]

    document_words = [
        "pdf",
        "document",
        "statement",
        "uploaded file",
        "uploaded document"
    ]

    database_words = [
        "database",
        "postgresql",
        "transactions",
        "transaction records"
    ]

    needs_combined = (
        any(word in q for word in combined_words)
        and (
            any(word in q for word in document_words)
            or any(word in q for word in database_words)
        )
    )

    if needs_combined:
        return "both"

    # C. Document questions

    if any(word in q for word in document_words):
        return "rag"

    if "salary" in q or "paycheck" in q:
        return "rag"

    # D. Financial reports

    insights_words = [
        "financial insights",
        "financial insight",
        "financial report",
        "complete report",
        "generate report",
        "overall financial",
        "financial overview",
        "analyze my spending",
        "analyse my spending",
        "spending analysis",
        "savings percentage",
        "expense percentage",
        "category breakdown",
        "category-wise breakdown",
        "monthly financial summary"
    ]

    if any(word in q for word in insights_words):
        return "insights"

    return "sql"


# ============================================================
# 8. HYBRID INTELLIGENT TOOL SELECTION
# ============================================================

def select_tool(question):

    q = question.lower().strip()

    # A. Financial advice questions

    if is_advice_question(q):

        print("[Tool selection method: Rule-based]")

        return "advice"

    # B. Explicit comparison requests

    comparison_words = [
        "compare",
        "comparison",
        "difference between",
        "cross-check",
        "cross check",
        "verify against",
        "match with",
        "check whether",
        "check if"
    ]

    document_words = [
        "pdf",
        "document",
        "statement",
        "uploaded file",
        "uploaded document"
    ]

    database_words = [
        "database",
        "postgresql",
        "transactions",
        "transaction records"
    ]

    has_comparison = any(
        word in q for word in comparison_words
    )

    has_document = any(
        word in q for word in document_words
    )

    has_database = any(
        word in q for word in database_words
    )

    if has_comparison and (has_document or has_database):

        print("[Tool selection method: Rule-based]")

        return "both"

    # C. Direct document questions

    if has_document:

        print("[Tool selection method: Rule-based]")

        return "rag"

    if "salary" in q or "paycheck" in q:

        print("[Tool selection method: Rule-based]")

        return "rag"

    # D. Overall financial analysis

    insights_words = [
        "financial insights",
        "financial insight",
        "financial report",
        "complete report",
        "generate report",
        "overall financial",
        "financial overview",
        "overall analysis",
        "manage my finances",
        "managing my finances",
        "managing my money",
        "financial health",
        "analyze my spending",
        "analyse my spending",
        "spending analysis",
        "savings percentage",
        "expense percentage",
        "category breakdown",
        "category-wise breakdown",
        "monthly financial summary",
        "financial summary",
        "how am i doing financially",
        "am i saving enough"
    ]

    if any(word in q for word in insights_words):

        print("[Tool selection method: Rule-based]")

        return "insights"

    # E. Direct expense-category questions

    expense_phrases = [
        "where does most of my money go",
        "where is most of my money going",
        "where does my money go",
        "where am i spending most",
        "what do i spend most on",
        "what am i spending most on",
        "biggest expense",
        "largest expense",
        "highest expense",
        "most expensive category",
        "expense category",
        "spending category",
        "food expenses",
        "entertainment expenses"
    ]

    if any(phrase in q for phrase in expense_phrases):

        print("[Tool selection method: Rule-based]")

        return "sql"

    # F. Ollama LLM routing for remaining questions

    routing_prompt = f"""
Classify the financial question into exactly one tool.

SQL:
Individual transaction, income, expense,
balance, savings or category questions.

RAG:
Questions about uploaded PDFs or documents.

BOTH:
Explicit comparison between PostgreSQL
and uploaded documents.

INSIGHTS:
Overall financial reports and
financial health analysis.

ADVICE:
Questions asking how to save money,
reduce spending, improve savings,
control expenses or manage a budget.

Return exactly one label:
SQL
RAG
BOTH
INSIGHTS
ADVICE

Do not answer the question.

Question: {question}
"""

    try:

        llm_result = generate_response(routing_prompt)

        if not isinstance(llm_result, str):
            raise ValueError("Invalid LLM response")

        for line in llm_result.splitlines():

            cleaned = line.strip().upper()
            cleaned = cleaned.strip("`*.: -")

            if cleaned in [
                "SQL",
                "RAG",
                "BOTH",
                "INSIGHTS",
                "ADVICE"
            ]:

                print("[Tool selection method: Ollama LLM]")

                return cleaned.lower()

        raise ValueError(
            "Unexpected classification: " + llm_result
        )

    except Exception as e:

        print(f"[LLM routing error: {e}]")

        print("[Tool selection method: Keyword fallback]")

        return fallback_select_tool(question)


# ============================================================
# 9. IDENTIFY THE METRIC TO BE COMPARED
# ============================================================

def identify_comparison_metric(question):

    q = question.lower()

    # Income compared with salary

    if (
        "income" in q
        and ("salary" in q or "paycheck" in q)
    ):

        return {
            "name": "PostgreSQL Income vs PDF Salary",
            "sql_labels": ["income"],
            "rag_labels": ["salary", "paycheck"]
        }

    # Salary comparison

    if "salary" in q or "paycheck" in q:

        return {
            "name": "Salary / Income",
            "sql_labels": ["income"],
            "rag_labels": ["salary", "paycheck", "income"]
        }

    # Food comparison

    if re.search(r"\bfood\b", q):

        return {
            "name": "Food Expenses",
            "sql_labels": ["food"],
            "rag_labels": ["food"]
        }

    # Entertainment comparison

    if re.search(r"\bentertainment\b", q):

        return {
            "name": "Entertainment Expenses",
            "sql_labels": ["entertainment"],
            "rag_labels": ["entertainment"]
        }

    # Total expenses

    if re.search(
        r"\b(total expenses?|overall expenses?|expenditure)\b",
        q
    ):

        return {
            "name": "Total Expenses",
            "sql_labels": ["total expenses", "expenses"],
            "rag_labels": ["total expenses"]
        }

    # Remaining balance

    if "balance" in q or "remaining" in q:

        return {
            "name": "Remaining Balance",
            "sql_labels": ["balance", "remaining balance"],
            "rag_labels": ["remaining balance", "balance"]
        }

    # Total income

    if "income" in q or "earning" in q:

        return {
            "name": "Total Income",
            "sql_labels": ["income"],
            "rag_labels": ["income", "salary"]
        }

    return None


# ============================================================
# 10. EXTRACT AMOUNT FOR THE EXPECTED METRIC
# ============================================================

def extract_labeled_amount(text, labels):

    if not text:
        return None

    lines = str(text).splitlines()

    for line in lines:

        for label in sorted(labels, key=len, reverse=True):

            label_pattern = (
                r"\b"
                + re.escape(label)
                + r"\b"
            )

            label_match = re.search(
                label_pattern,
                line,
                flags=re.IGNORECASE
            )

            if not label_match:
                continue

            remaining_text = line[label_match.end():]

            amount_match = re.search(
                r"(?:Rs\.?|₹)\s*([\d,]+(?:\.\d+)?)",
                remaining_text,
                flags=re.IGNORECASE
            )

            if amount_match:

                try:

                    return float(
                        amount_match.group(1).replace(",", "")
                    )

                except ValueError:

                    return None

    return None


# ============================================================
# 11. METRIC-AWARE COMPARISON ENGINE
# ============================================================

def compare_results(question, sql_result, rag_result):

    metric = identify_comparison_metric(question)

    analysis = (
        "\n===== COMBINED FINANCIAL ANALYSIS =====\n"
    )

    if metric is None:

        analysis += (
            "Comparison could not be completed.\n"
            "The question does not clearly identify "
            "a common financial metric to compare.\n"
            "Please specify whether you want to compare "
            "income, salary, total expenses, balance "
            "or a particular expense category."
        )

        return analysis

    sql_amount = extract_labeled_amount(
        sql_result,
        metric["sql_labels"]
    )

    rag_amount = extract_labeled_amount(
        rag_result,
        metric["rag_labels"]
    )

    analysis += (
        f"Comparison metric: {metric['name']}\n\n"
    )

    if sql_amount is None:

        analysis += (
            "PostgreSQL: Could not extract the expected "
            "financial amount from the SQL result.\n"
        )

    else:

        analysis += (
            f"PostgreSQL amount: Rs. {sql_amount:,.2f}\n"
        )

    if rag_amount is None:

        analysis += (
            "PDF: Could not extract the expected "
            "financial amount from the document result.\n"
        )

    else:

        analysis += (
            f"PDF amount: Rs. {rag_amount:,.2f}\n"
        )

    if sql_amount is None or rag_amount is None:

        analysis += (
            "\nResult: Comparison could not be completed "
            "reliably. Check the source results above."
        )

        return analysis

    difference = abs(sql_amount - rag_amount)

    analysis += (
        f"Numerical difference: Rs. {difference:,.2f}\n"
    )

    if difference < 0.005:

        analysis += (
            "Result: Both amounts match numerically."
        )

    else:

        analysis += (
            "Result: The amounts do not match.\n"
            "Please verify the database records "
            "and PDF information."
        )

    analysis += (
        "\n\nNote: This comparison checks the extracted "
        "amounts. Confirm that the reporting periods "
        "and financial definitions also match."
    )

    return analysis


# ============================================================
# 12. LANGGRAPH ASSISTANT NODE
# ============================================================

def assistant(state: MessagesState):

    messages = state["messages"]

    question = None

    for message in reversed(messages):

        if isinstance(message, HumanMessage):

            question = message.content

            break

    if question is None:

        return {
            "messages": [
                AIMessage(
                    content="Please enter a financial question."
                )
            ]
        }

    if not isinstance(question, str):

        question = str(question)

    # Select the appropriate tool

    selected_tool = select_tool(question)

    print(
        f"\n[FinSight AI selected: {selected_tool.upper()}]"
    )

    # A. SQL ONLY

    if selected_tool == "sql":

        result = financial_sql_tool.invoke({
            "question": question
        })

        response = str(result)

    # B. RAG ONLY

    elif selected_tool == "rag":

        result = financial_rag_tool.invoke({
            "question": question
        })

        response = str(result)

    # C. FINANCIAL INSIGHTS

    elif selected_tool == "insights":

        result = financial_insights_tool.invoke({
            "question": question
        })

        response = str(result)

    # D. PERSONALIZED FINANCIAL ADVICE

    elif selected_tool == "advice":

        print(
            "[Executing PostgreSQL Financial Advice Tool...]"
        )

        result = financial_advice_tool.invoke({
            "question": question
        })

        response = str(result)

    # E. BOTH SQL AND RAG

    else:

        print(
            "[Executing PostgreSQL and ChromaDB tools...]"
        )

        sql_result = financial_sql_tool.invoke({
            "question": question
        })

        rag_result = financial_rag_tool.invoke({
            "question": question
        })

        combined_analysis = compare_results(
            question,
            sql_result,
            rag_result
        )

        response = f"""
===== POSTGRESQL DATABASE RESULT =====

{sql_result}


===== CHROMADB DOCUMENT RESULT =====

{rag_result}


{combined_analysis}
"""

    return {
        "messages": [
            AIMessage(content=response)
        ]
    }


# ============================================================
# 13. BUILD LANGGRAPH WORKFLOW
# ============================================================

workflow = StateGraph(MessagesState)

workflow.add_node(
    "assistant",
    assistant
)

workflow.add_edge(
    START,
    "assistant"
)

workflow.add_edge(
    "assistant",
    END
)

app = workflow.compile()


# ============================================================
# 14. MAIN APPLICATION
# ============================================================

def main():

    print("\n============================================")
    print("       WELCOME TO FINSIGHT AI")
    print("       AGENTIC FINANCIAL ANALYST")
    print("============================================")

    print("\nConnected components:")
    print("1. PostgreSQL Financial Database")
    print("2. ChromaDB Financial Document Retrieval")
    print("3. Ollama Local Language Model")
    print("4. LangGraph Workflow")
    print("5. Financial Insights Engine")
    print("6. Hybrid Intelligent Tool Selection")
    print("7. Metric-Aware Comparison Engine")
    print("8. AI Financial Advice Engine")

    print("\nType 'exit' to stop the application.")

    while True:

        question = input(
            "\nAsk your financial question: "
        ).strip()

        if question.lower() == "exit":

            print("\nThank you for using FinSight AI!")

            break

        if not question:

            print("Please enter a question.")

            continue

        try:

            result = app.invoke({
                "messages": [
                    HumanMessage(content=question)
                ]
            })

            final_message = result["messages"][-1]

            print(
                "\n========== FINSIGHT AI RESPONSE =========="
            )

            print(final_message.content)

            print("\n==========================================")

        except Exception as e:

            print("\nAgent execution error:")

            print(str(e))


# ============================================================
# 15. EXECUTION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()
