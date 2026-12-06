
from database import connect_db


def answer_question(question):

    connection = connect_db()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor()
    question = question.lower().strip()

    try:

        # 1. Total income
        if "income" in question:

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE LOWER(transaction_type) = 'income'
            """)

            result = cursor.fetchone()[0]
            return f"Your total income is Rs. {result}"

        # 2. Monthly expenses
        elif "monthly" in question or "month" in question:

            cursor.execute("""
                SELECT
                    TO_CHAR(
                        DATE_TRUNC('month', transaction_date),
                        'Month YYYY'
                    ),
                    SUM(amount)
                FROM transactions
                WHERE LOWER(transaction_type) = 'expense'
                GROUP BY DATE_TRUNC('month', transaction_date)
                ORDER BY DATE_TRUNC('month', transaction_date)
            """)

            results = cursor.fetchall()

            if not results:
                return "No monthly expense records found."

            answer = "Monthly expenses:\n"

            for month, amount in results:
                answer += f"{month.strip()}: Rs. {amount}\n"

            return answer

        # 3. Total expenses
        elif "expense" in question or "spending" in question:

            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE LOWER(transaction_type) = 'expense'
            """)

            result = cursor.fetchone()[0]
            return f"Your total expenses are Rs. {result}"

        # 4. Highest expense category
        elif "highest" in question or "most" in question:

            cursor.execute("""
                SELECT category, SUM(amount) AS total
                FROM transactions
                WHERE LOWER(transaction_type) = 'expense'
                GROUP BY category
                ORDER BY total DESC
                LIMIT 1
            """)

            result = cursor.fetchone()

            if result:
                return (
                    f"Highest expense category: {result[0]}\n"
                    f"Amount spent: Rs. {result[1]}"
                )

            return "No expense records found."

        # 5. Savings / remaining balance
        elif "saving" in question or "balance" in question:

            cursor.execute("""
                SELECT
                    COALESCE(SUM(
                        CASE WHEN LOWER(transaction_type) = 'income'
                        THEN amount ELSE 0 END
                    ), 0)
                    -
                    COALESCE(SUM(
                        CASE WHEN LOWER(transaction_type) = 'expense'
                        THEN amount ELSE 0 END
                    ), 0)
                FROM transactions
            """)

            result = cursor.fetchone()[0]
            return f"Your remaining balance is Rs. {result}"

        else:
            return (
                "I could not understand the question. "
                "Ask about total income, expenses, savings, "
                "highest expense category or monthly spending."
            )

    except Exception as e:
        return f"SQL execution error: {e}"

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    print("FINSIGHT AI - SQL TEST")

    while True:

        question = input("\nAsk your financial question (exit to stop): ")

        if question.lower().strip() == "exit":
            break

        print(answer_question(question))
