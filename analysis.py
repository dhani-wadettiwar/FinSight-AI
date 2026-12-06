
from database import connect_db


# Feature 1: Financial Summary
def calculate_financial_summary():

    connection = connect_db()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM transactions
            WHERE transaction_type = 'Income'
        """)

        total_income = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM transactions
            WHERE transaction_type = 'Expense'
        """)

        total_expenses = cursor.fetchone()[0]

        balance = total_income - total_expenses

        print("\n===== FINANCIAL SUMMARY =====")
        print(f"Total Income: Rs. {total_income}")
        print(f"Total Expenses: Rs. {total_expenses}")
        print(f"Remaining Balance: Rs. {balance}")

        cursor.close()

    except Exception as error:
        print("Analysis Error:", error)

    finally:
        connection.close()


# Feature 2: Expense Analysis by Category
def analyze_expenses_by_category():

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

        print("\n===== EXPENSE ANALYSIS BY CATEGORY =====")

        for category, amount in results:
            print(f"{category}: Rs. {amount}")

        cursor.close()

    except Exception as error:
        print("Analysis Error:", error)

    finally:
        connection.close()
    

# Feature 3: Monthly Expense Analysis
def analyze_monthly_expenses():

    connection = connect_db()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
             SELECT
        TO_CHAR(DATE_TRUNC('month', transaction_date), 'Month YYYY'),
        SUM(amount)
    FROM transactions
    WHERE transaction_type = 'Expense'
    GROUP BY DATE_TRUNC('month', transaction_date)
    ORDER BY DATE_TRUNC('month', transaction_date)
        """)

        results = cursor.fetchall()

        print("\n===== MONTHLY EXPENSE ANALYSIS =====")

        for month, amount in results:
            print(f"{month.strip()}: Rs. {amount}")

        cursor.close()

    except Exception as error:
        print("Monthly Analysis Error:", error)

    finally:
        connection.close()

# Feature 4: Monthly Income vs Expenses
def analyze_monthly_comparison():

    connection = connect_db()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                DATE_TRUNC('month', transaction_date),
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0
                END), 0),
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0
                END), 0)
            FROM transactions
            GROUP BY DATE_TRUNC('month', transaction_date)
            ORDER BY DATE_TRUNC('month', transaction_date)
        """)

        results = cursor.fetchall()

        print("\n===== MONTHLY INCOME VS EXPENSES =====")

        for month, income, expenses in results:
            print(f"\nMonth: {month.strftime('%B %Y')}")
            print(f"Income: Rs. {income}")
            print(f"Expenses: Rs. {expenses}")
            print(f"Savings: Rs. {income - expenses}")

        cursor.close()

    except Exception as error:
        print("Comparison Error:", error)

    finally:
        connection.close()


# Main Program


if __name__ == "__main__":

    calculate_financial_summary()

    analyze_expenses_by_category()

    analyze_monthly_expenses()

    analyze_monthly_comparison()


