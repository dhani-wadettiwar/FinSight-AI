

from analysis import (
    calculate_financial_summary,
    analyze_expenses_by_category,
    analyze_monthly_expenses,
    analyze_monthly_comparison
)

from charts import (
    show_expense_pie_chart,
    show_income_expense_chart
)

from insights import generate_financial_insights


def main():
    print("\n================================")
    print("       WELCOME TO FINSIGHT AI")
    print("================================")

    print("\n1. Financial Summary")
    calculate_financial_summary()

    print("\n2. Expense Analysis")
    analyze_expenses_by_category()

    print("\n3. Monthly Expense Analysis")
    analyze_monthly_expenses()

    print("\n4. Monthly Income vs Expense")
    analyze_monthly_comparison()

    print("\n5. Financial Insights")
    generate_financial_insights()

    print("\n6. Financial Charts")
    show_expense_pie_chart()
    show_income_expense_chart()


if __name__ == "__main__":
    main()


