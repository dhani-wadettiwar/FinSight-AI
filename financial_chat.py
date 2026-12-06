
from database import connect_db
from llm import generate_response


def get_financial_data():

    connection = connect_db()

    if connection is None:
        return None

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0
                END), 0),

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0
                END), 0)

            FROM transactions
        """)

        income, expenses = cursor.fetchone()

        cursor.execute("""
            SELECT category, SUM(amount)
            FROM transactions
            WHERE transaction_type = 'Expense'
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)

        categories = cursor.fetchall()

        cursor.close()

        return {
            "income": float(income),
            "expenses": float(expenses),
            "savings": float(income - expenses),
            "categories": [
                {"category": category, "amount": float(amount)}
                for category, amount in categories
            ]
        }

    except Exception as e:

        print("Database error:", e)
        return None

    finally:
        connection.close()


def financial_chat(question):

    data = get_financial_data()

    if data is None:
        print("Unable to retrieve financial data.")
        return

    prompt = f"""
    You are FinSight AI, a financial analysis assistant.

    Analyze the following actual financial data.

    Total Income: Rs. {data['income']}
    Total Expenses: Rs. {data['expenses']}
    Savings: Rs. {data['savings']}

    Expense Categories: {data['categories']}

    User Question: {question}

    Instructions:
    - Answer using the supplied financial data.
    - Do not invent numbers.
    - Explain your answer in simple language.
    - If the supplied data is insufficient, say so.
    - Do not present general assumptions as facts.
    """

    answer = generate_response(prompt)

    print("\n===== FINSIGHT AI ANALYSIS =====")
    print(answer)


if __name__ == "__main__":

    print("\nWelcome to FinSight AI Financial Analyst!")

    while True:

        question = input("\nAsk about your finances (exit to stop): ")

        if question.lower().strip() == "exit":
            break

        financial_chat(question)
