
from database import connect_db


def format_currency(amount):
    return f"Rs. {float(amount):,.2f}"


def generate_financial_insights():

    connection = connect_db()

    if connection is None:
        return "Database connection failed. Please check PostgreSQL."

    cursor = None

    try:
        cursor = connection.cursor()

        # 1. TOTAL INCOME AND EXPENSES

        cursor.execute("""
            SELECT
                COALESCE(SUM(
                    CASE
                        WHEN transaction_type ILIKE 'Income'
                        THEN amount ELSE 0
                    END
                ), 0),

                COALESCE(SUM(
                    CASE
                        WHEN transaction_type ILIKE 'Expense'
                        THEN amount ELSE 0
                    END
                ), 0)

            FROM transactions
        """)

        income, expenses = cursor.fetchone()

        income = float(income)
        expenses = float(expenses)

        balance = income - expenses

        # 2. EXPENSE AND SAVINGS PERCENTAGES

        if income > 0:
            expense_percentage = (expenses / income) * 100
            savings_percentage = (balance / income) * 100
        else:
            expense_percentage = 0
            savings_percentage = 0

        # 3. HIGHEST EXPENSE CATEGORY

        cursor.execute("""
            SELECT
                COALESCE(category, 'Uncategorized'),
                SUM(amount)
            FROM transactions
            WHERE transaction_type ILIKE 'Expense'
            GROUP BY category
            ORDER BY SUM(amount) DESC
            LIMIT 1
        """)

        highest_category = cursor.fetchone()

        # 4. CATEGORY-WISE EXPENSE BREAKDOWN

        cursor.execute("""
            SELECT
                COALESCE(category, 'Uncategorized'),
                SUM(amount)
            FROM transactions
            WHERE transaction_type ILIKE 'Expense'
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)

        category_results = cursor.fetchall()

        # 5. MONTHLY FINANCIAL SUMMARY

        cursor.execute("""
            SELECT
                TO_CHAR(
                    DATE_TRUNC('month', transaction_date),
                    'Mon YYYY'
                ),

                COALESCE(SUM(
                    CASE
                        WHEN transaction_type ILIKE 'Income'
                        THEN amount ELSE 0
                    END
                ), 0),

                COALESCE(SUM(
                    CASE
                        WHEN transaction_type ILIKE 'Expense'
                        THEN amount ELSE 0
                    END
                ), 0)

            FROM transactions

            GROUP BY DATE_TRUNC('month', transaction_date)

            ORDER BY DATE_TRUNC('month', transaction_date) DESC

            LIMIT 6
        """)

        monthly_results = cursor.fetchall()

        # 6. GENERATE FINANCIAL REPORT

        report = []

        report.append("=" * 55)
        report.append("          FINSIGHT AI FINANCIAL REPORT")
        report.append("=" * 55)

        # OVERALL SUMMARY

        report.append("\n1. OVERALL FINANCIAL SUMMARY")

        report.append(f"\nTotal Income       : {format_currency(income)}")
        report.append(f"Total Expenses     : {format_currency(expenses)}")
        report.append(f"Remaining Balance  : {format_currency(balance)}")

        report.append(
            f"\nExpense Percentage : {expense_percentage:.2f}%"
        )

        report.append(
            f"Savings Percentage : {savings_percentage:.2f}%"
        )

        # HIGHEST CATEGORY

        report.append("\n\n2. HIGHEST EXPENSE CATEGORY")

        if highest_category:
            category, amount = highest_category

            report.append(f"\nCategory : {category}")
            report.append(f"Amount   : {format_currency(amount)}")
        else:
            report.append("\nNo expense records found.")

        # CATEGORY BREAKDOWN

        report.append("\n\n3. CATEGORY-WISE EXPENSE BREAKDOWN")

        if category_results:

            for category, amount in category_results:

                amount = float(amount)

                if expenses > 0:
                    percentage = (amount / expenses) * 100
                else:
                    percentage = 0

                report.append(
                    f"\n{category}: {format_currency(amount)} "
                    f"({percentage:.2f}%)"
                )

        else:
            report.append("\nNo expense records found.")

        # MONTHLY SUMMARY

        report.append("\n\n4. MONTHLY FINANCIAL SUMMARY")

        if monthly_results:

            for month, monthly_income, monthly_expenses in monthly_results:

                monthly_income = float(monthly_income)
                monthly_expenses = float(monthly_expenses)

                monthly_balance = monthly_income - monthly_expenses

                report.append(f"\n{month}")
                report.append(
                    f"  Income   : {format_currency(monthly_income)}"
                )
                report.append(
                    f"  Expenses : {format_currency(monthly_expenses)}"
                )
                report.append(
                    f"  Balance  : {format_currency(monthly_balance)}"
                )

        else:
            report.append("\nNo monthly records found.")

        # AUTOMATED FINANCIAL OBSERVATIONS

        report.append("\n\n5. AUTOMATED FINANCIAL OBSERVATIONS")

        if income == 0 and expenses == 0:

            report.append("\nNo financial transactions available.")

        else:

            if balance > 0:
                report.append(
                    "\nYour recorded income is higher than your expenses."
                )

            elif balance < 0:
                report.append(
                    "\nYour recorded expenses are higher than your income."
                )

            else:
                report.append(
                    "\nYour recorded income and expenses are equal."
                )

            if income > 0:

                if savings_percentage >= 30:
                    report.append(
                        "\nYour recorded savings are at least 30% of income."
                    )

                elif savings_percentage > 0:
                    report.append(
                        "\nYour savings are positive but below 30% of income."
                    )

                else:
                    report.append(
                        "\nYou have no positive savings recorded."
                    )

            if highest_category:

                report.append(
                    f"\nYour largest expense category is "
                    f"{highest_category[0]}."
                )

            if expense_percentage > 80:
                report.append(
                    "\nYour recorded expenses exceed 80% of your income."
                )

            if balance < 0:
                report.append(
                    "\nReview your expenses because they exceed your income."
                )

        # END REPORT

        report.append("\n\n" + "=" * 55)
        report.append("             END OF FINANCIAL REPORT")
        report.append("=" * 55)

        # IMPORTANT: RETURN REPORT FOR OTHER MODULES

        return "\n".join(report)

    except Exception as error:

        return f"Financial Insights Error: {error}"

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":

    print("\nGenerating your financial insights...")

    result = generate_financial_insights()

    print(result)
