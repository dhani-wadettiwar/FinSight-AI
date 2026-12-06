
import matplotlib.pyplot as plt
from database import connect_db


# Feature 5: Expense Pie Chart
def show_expense_pie_chart():

    connection = connect_db()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT category, SUM(amount)
            FROM transactions
            WHERE transaction_type = 'Expense'
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)

        results = cursor.fetchall()

        if not results:
            print("No expense data available.")
            return

        categories = [row[0] for row in results]
        amounts = [float(row[1]) for row in results]

        plt.figure(figsize=(8, 6))

        plt.pie(
            amounts,
            labels=categories,
            autopct='%1.1f%%',
            startangle=90
        )

        plt.title("FinSight AI - Expense Distribution")

        plt.axis('equal')

        plt.show()

    except Exception as error:
        print("Chart Error:", error)

    finally:
        connection.close()

# Feature 6: Income vs Expenses Bar Chart

def show_income_expense_chart():

    connection = connect_db()

    if connection is None:
        return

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

        result = cursor.fetchone()

        total_income = float(result[0])
        total_expenses = float(result[1])

        categories = ['Income', 'Expenses']
        amounts = [total_income, total_expenses]

        plt.figure(figsize=(8, 6))

        plt.bar(categories, amounts)

        plt.title("FinSight AI - Income vs Expenses")
        plt.xlabel("Financial Category")
        plt.ylabel("Amount (Rs.)")

        plt.show()

        cursor.close()

    except Exception as error:
        print("Chart Error:", error)

    finally:
        connection.close()


# Main Program
if __name__ == "__main__":

    show_expense_pie_chart()

    show_income_expense_chart()

