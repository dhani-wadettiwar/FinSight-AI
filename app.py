
import streamlit as st
import pandas as pd
import plotly.express as px

from database import connect_db
from agent import app as agent_app
from langchain_core.messages import HumanMessage
from llm import generate_financial_recommendations


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="FinSight AI | Financial Dashboard",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM CSS
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* GENERAL PAGE */

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0b1020;
    color: #F8FAFC;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #11182b;
    border-right: 1px solid #26324a;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

/* HEADINGS AND TEXT */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5 {
    color: #F8FAFC !important;
}

.stApp p,
.stApp li,
.stApp label,
.stApp .stMarkdown {
    color: #E2E8F0;
}

.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #FFFFFF;
}

.subtitle {
    color: #CBD5E1;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-title {
    font-size: 20px;
    font-weight: 700;
    color: #F8FAFC;
    margin-top: 15px;
    margin-bottom: 15px;
}

/* FINANCIAL CARDS */

.metric-card {
    padding: 22px;
    border-radius: 18px;
    min-height: 145px;
    border: 1px solid rgba(255,255,255,0.15);
    box-shadow: 0 8px 25px rgba(0,0,0,0.18);
}

.income-card {
    background: linear-gradient(135deg, #123B39, #087F70);
}

.expense-card {
    background: linear-gradient(135deg, #48233D, #A83267);
}

.balance-card {
    background: linear-gradient(135deg, #29245A, #6545B5);
}

.metric-label {
    font-size: 13px;
    color: #F1F5F9;
    font-weight: 600;
}

.metric-value {
    font-size: 27px;
    font-weight: 800;
    color: #FFFFFF;
    margin-top: 12px;
}

.metric-icon {
    font-size: 23px;
}

.metric-caption {
    font-size: 12px;
    color: #E2E8F0;
    margin-top: 5px;
}

/* CONTENT PANELS */

.panel {
    background: #141E33;
    border: 1px solid #334155;
    border-radius: 17px;
    padding: 20px;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #6545B5, #8B5CF6);
    color: #FFFFFF !important;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    min-height: 40px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #7C5CE0;
    color: #FFFFFF !important;
    border: 1px solid #A78BFA;
}

/* INPUT FIELDS */

.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stDateInput input,
.stTextArea textarea {
    background-color: #172033 !important;
    color: #FFFFFF !important;
    border-color: #475569 !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #CBD5E1 !important;
}

/* AI ASSISTANT CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background-color: #172033 !important;
    border: 1px solid #475569 !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span {
    color: #F8FAFC !important;
}

[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3,
[data-testid="stChatMessage"] strong {
    color: #FFFFFF !important;
}

/* DATA TABLES */

[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 10px;
}

/* DIVIDERS */

hr {
    border-color: #334155;
}

/* PROGRESS BAR */

.stProgress > div > div > div {
    background-color: #8B5CF6;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. DATABASE CONNECTION
# ============================================================

@st.cache_data(ttl=30)
def get_transactions():

    conn = connect_db()

    if conn is None:
        return pd.DataFrame()

    try:

        query = """
            SELECT
                transaction_id,
                transaction_date,
                description,
                amount,
                category,
                transaction_type
            FROM transactions
            ORDER BY transaction_date DESC;
        """

        df = pd.read_sql_query(query, conn)

        if df.empty:
            return df

        df["transaction_date"] = pd.to_datetime(
            df["transaction_date"],
            errors="coerce"
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        ).fillna(0)

        df["transaction_type"] = (
            df["transaction_type"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        df["category"] = (
            df["category"]
            .fillna("Uncategorized")
            .astype(str)
        )

        df["description"] = df["description"].fillna("")

        df = df.dropna(subset=["transaction_date"])

        return df

    except Exception as e:

        st.error(f"Database error: {e}")
        return pd.DataFrame()

    finally:
        conn.close()


# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def format_currency(amount):
    return f"₹{float(amount):,.2f}"


def create_metric_card(icon, label, value, caption, card_class):

    st.markdown(f"""
    <div class="metric-card {card_class}">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-caption">{caption}</div>
    </div>
    """, unsafe_allow_html=True)


def get_monthly_data(data):

    if data.empty:
        return pd.DataFrame()

    monthly = data.copy()

    monthly["Month"] = (
        monthly["transaction_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    result = (
        monthly.groupby(
            ["Month", "transaction_type"]
        )["amount"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )

    if "income" not in result.columns:
        result["income"] = 0.0

    if "expense" not in result.columns:
        result["expense"] = 0.0

    result["balance"] = (
        result["income"] - result["expense"]
    )

    result["savings_percentage"] = result.apply(
        lambda row: (
            row["balance"] / row["income"] * 100
            if row["income"] > 0 else 0
        ),
        axis=1
    )

    return result.sort_values("Month")


def get_recommendations(income, expenses, balance, expense_df):

    recommendations = []

    if income <= 0 and expenses <= 0:

        recommendations.append(
            "Add income and expense transactions to receive "
            "personalized financial observations."
        )

        return recommendations

    if income <= 0:

        recommendations.append(
            "No income is recorded for this selected period. "
            "Review your income entries before evaluating savings."
        )

        return recommendations

    expense_ratio = (expenses / income) * 100
    savings_ratio = (balance / income) * 100

    if balance < 0:

        recommendations.append(
            "Your expenses exceed your recorded income. "
            "Review your spending and prioritize essential expenses."
        )

    elif expense_ratio > 80:

        recommendations.append(
            "More than 80% of your recorded income is being spent. "
            "Review non-essential expenses."
        )

    elif savings_ratio >= 30:

        recommendations.append(
            "Your recorded savings are at least 30% of income. "
            "Continue monitoring your spending and savings."
        )

    else:

        recommendations.append(
            "Your savings are positive but below 30% of income. "
            "Consider reviewing discretionary spending."
        )

    if not expense_df.empty and expenses > 0:

        category_data = (
            expense_df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        top_category = category_data.index[0]
        top_amount = float(category_data.iloc[0])

        top_percentage = (top_amount / expenses) * 100

        recommendations.append(
            f"{top_category} is your highest spending category, "
            f"accounting for {top_percentage:.2f}% of expenses."
        )

        if top_percentage >= 70:

            recommendations.append(
                f"A large share of your spending goes to "
                f"{top_category}. Review those transactions "
                f"to identify possible savings."
            )

    if expenses == 0 and income > 0:

        recommendations.append(
            "No expenses are recorded for this period. "
            "Make sure all transactions have been entered."
        )

    return recommendations


def style_monthly_line_chart(monthly_plot, chart_title):

    fig = px.line(
        monthly_plot,
        x="Month",
        y="Amount",
        color="Transaction Type",
        markers=True,
        color_discrete_map={
            "Income": "#22D3EE",
            "Expenses": "#F59E0B"
        },
        hover_data={
            "Amount": ":,.2f",
            "Month": "|%B %Y"
        }
    )

    fig.update_traces(
        line=dict(width=4),
        marker=dict(
            size=11,
            line=dict(width=2, color="#FFFFFF")
        ),
        mode="lines+markers"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1020",
        plot_bgcolor="#111827",
        font=dict(
            family="Inter",
            color="#F8FAFC",
            size=13
        ),
        title=dict(
            text=chart_title,
            font=dict(size=18, color="#FFFFFF")
        ),
        xaxis=dict(
            title="Month",
            showgrid=False,
            tickfont=dict(color="#E2E8F0")
        ),
        yaxis=dict(
            title="Amount (₹)",
            tickprefix="₹",
            tickformat=",.0f",
            gridcolor="#334155",
            zerolinecolor="#64748B"
        ),
        legend=dict(
            title="Transaction Type",
            orientation="h",
            y=1.12,
            x=0
        ),
        hovermode="x unified",
        margin=dict(t=80, b=40, l=30, r=30),
        height=420
    )

    return fig


# ============================================================
# 5. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("# 💎 FinSight AI")
    st.caption("SMART FINANCIAL MANAGEMENT")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Overview",
            "📊 Analytics",
            "💳 Transactions",
            "🤖 AI Assistant"
        ]
    )

    st.divider()

    st.markdown("### ⚙️ Dashboard")

    if st.button(
        "🔄 Refresh Data",
        width="stretch"
    ):

        get_transactions.clear()
        st.rerun()

    st.caption("PostgreSQL Database")
    st.success("Database connected")

    st.divider()

    st.caption("FinSight AI v2.0")
    st.caption("Python • PostgreSQL • ChromaDB")
    st.caption("Ollama • LangGraph • Streamlit")


# ============================================================
# 6. LOAD FINANCIAL DATA
# ============================================================

df = get_transactions()

if df.empty:

    st.warning(
        "No financial transactions found. "
        "Please check your PostgreSQL database."
    )

    st.stop()


# ============================================================
# 7. FINANCIAL FILTERS
# ============================================================

with st.sidebar:

    st.markdown("### 🔍 Filters")

    min_date = df["transaction_date"].min().date()
    max_date = df["transaction_date"].max().date()

    date_range = st.date_input(
        "Transaction period",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    categories = sorted(
        df["category"].dropna().unique().tolist()
    )

    selected_categories = st.multiselect(
        "Categories",
        categories,
        default=categories
    )


filtered_df = df.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["transaction_date"].dt.date >= start_date) &
        (filtered_df["transaction_date"].dt.date <= end_date)
    ]

if selected_categories:

    filtered_df = filtered_df[
        filtered_df["category"].isin(selected_categories)
    ]

else:

    filtered_df = filtered_df.iloc[0:0]


# ============================================================
# 8. FINANCIAL CALCULATIONS
# ============================================================

income = filtered_df.loc[
    filtered_df["transaction_type"] == "income",
    "amount"
].sum()

expenses = filtered_df.loc[
    filtered_df["transaction_type"] == "expense",
    "amount"
].sum()

balance = income - expenses

expense_df = filtered_df[
    filtered_df["transaction_type"] == "expense"
]

income_df = filtered_df[
    filtered_df["transaction_type"] == "income"
]

expense_percentage = (
    expenses / income * 100 if income > 0 else 0
)

savings_percentage = (
    balance / income * 100 if income > 0 else 0
)

monthly_data = get_monthly_data(filtered_df)

recommendations = get_recommendations(
    income,
    expenses,
    balance,
    expense_df
)


# ============================================================
# 9. COMMON HEADER AND FINANCIAL CARDS
# ============================================================

st.markdown(
    '<div class="main-title">Financial Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Monitor your money. Understand your spending. '
    'Make smarter decisions.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-title">📌 Financial Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:

    create_metric_card(
        "💰",
        "TOTAL INCOME",
        format_currency(income),
        "Money received",
        "income-card"
    )

with c2:

    create_metric_card(
        "💸",
        "TOTAL EXPENSES",
        format_currency(expenses),
        "Money spent",
        "expense-card"
    )

with c3:

    create_metric_card(
        "🏦",
        "REMAINING BALANCE",
        format_currency(balance),
        "Income minus expenses",
        "balance-card"
    )

st.divider()


# ============================================================
# 10. OVERVIEW PAGE
# ============================================================

if page == "🏠 Overview":

    st.markdown("## 🏠 Financial Overview")

    # FINANCIAL HEALTH SUMMARY

    st.markdown("### ❤️ Financial Health Summary")

    health_col1, health_col2 = st.columns([1, 1])

    with health_col1:

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown("#### Savings Progress")

        st.metric(
            "Savings Percentage",
            f"{savings_percentage:.2f}%"
        )

        progress = min(
            max(savings_percentage / 100, 0),
            1
        )

        st.progress(progress)

        if income > 0:

            st.caption(
                f"You have retained {format_currency(balance)} "
                f"from {format_currency(income)} in recorded income."
            )

        else:

            st.caption(
                "Add income transactions to calculate savings."
            )

        st.markdown("#### Expense Ratio")

        st.metric(
            "Percentage of Income Spent",
            f"{expense_percentage:.2f}%"
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    with health_col2:

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown("#### Financial Status")

        if income <= 0 and expenses <= 0:

            st.info("Insufficient transaction data.")

        elif balance < 0:

            st.error("Expenses exceed recorded income.")

        elif savings_percentage >= 30:

            st.success("Positive savings position.")

        elif balance > 0:

            st.info(
                "Positive balance. Savings can be improved."
            )

        else:

            st.warning("Income and expenses are equal.")

        st.markdown("#### Smart Financial Observations")

        for recommendation in recommendations:
            st.markdown(f"• {recommendation}")

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    # AI-POWERED FINANCIAL RECOMMENDATIONS

    st.divider()

    st.markdown(
        "### 🤖 AI-Powered Financial Recommendations"
    )

    st.caption(
        "Ollama analyzes your selected financial transactions "
        "to generate personalized observations and suggestions."
    )

    if not expense_df.empty and expenses > 0:

        category_summary = (
            expense_df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        category_text = "\n".join(
            [
                f"{category}: ₹{amount:,.2f} "
                f"({amount / expenses * 100:.2f}% of total expenses)"
                for category, amount in category_summary.items()
            ]
        )

    else:

        category_text = "No expense records available."

    financial_context = f"""
FINSIGHT AI FINANCIAL SUMMARY

Selected Period:
{filtered_df["transaction_date"].min().strftime("%d %b %Y") if not filtered_df.empty else "N/A"}
to
{filtered_df["transaction_date"].max().strftime("%d %b %Y") if not filtered_df.empty else "N/A"}

Total Income: ₹{income:,.2f}
Total Expenses: ₹{expenses:,.2f}
Remaining Balance: ₹{balance:,.2f}

Expense Percentage: {expense_percentage:.2f}%
Savings Percentage: {savings_percentage:.2f}%

Category-wise Expenses:
{category_text}

Total Transactions: {len(filtered_df)}
Income Transactions: {len(income_df)}
Expense Transactions: {len(expense_df)}
"""

    recommendation_signature = (
        float(income),
        float(expenses),
        float(balance),
        category_text,
        len(filtered_df)
    )

    if "ai_recommendation_signature" not in st.session_state:
        st.session_state.ai_recommendation_signature = None

    if "ai_recommendation_result" not in st.session_state:
        st.session_state.ai_recommendation_result = ""

    if st.button(
        "✨ Generate AI Financial Recommendations",
        key="generate_ai_recommendations",
        width="stretch"
    ):

        with st.spinner(
            "FinSight AI is analyzing your financial data..."
        ):

            try:

                ai_result = generate_financial_recommendations(
                    financial_context
                )

                st.session_state.ai_recommendation_result = ai_result

                st.session_state.ai_recommendation_signature = (
                    recommendation_signature
                )

            except Exception as e:

                st.error(
                    f"Unable to generate recommendations: {e}"
                )

    if (
        st.session_state.ai_recommendation_result
        and st.session_state.ai_recommendation_signature
        == recommendation_signature
    ):

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown(
            st.session_state.ai_recommendation_result
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    elif st.session_state.ai_recommendation_result:

        st.info(
            "Your financial filters have changed. "
            "Generate fresh AI recommendations for the updated data."
        )

    else:

        st.info(
            "Click the button above to receive AI-powered "
            "financial insights based on your actual transactions."
        )

    # SPENDING OVERVIEW

    st.divider()

    st.markdown("### 📈 Spending Overview")

    col1, col2 = st.columns([1.2, 1])

    with col1:

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown("#### Expense Distribution")

        if not expense_df.empty:

            category_data = (
                expense_df.groupby("category")["amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                hole=0.65,
                color_discrete_sequence=(
                    px.colors.qualitative.Bold
                )
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F8FAFC"),
                margin=dict(
                    t=15,
                    b=15,
                    l=10,
                    r=10
                ),
                legend=dict(
                    orientation="h",
                    y=-0.15
                )
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        else:

            st.info("No expense records available.")

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown("#### Income vs Expenses")

        comparison = pd.DataFrame({
            "Type": ["Income", "Expenses"],
            "Amount": [income, expenses]
        })

        fig = px.bar(
            comparison,
            x="Type",
            y="Amount",
            color="Type",
            text_auto=".2s",
            color_discrete_map={
                "Income": "#22D3EE",
                "Expenses": "#F59E0B"
            }
        )

        fig.update_traces(
            textfont=dict(
                color="#FFFFFF",
                size=13
            )
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            font=dict(color="#F8FAFC"),
            margin=dict(t=20, b=20),
            yaxis_title="Amount (₹)",
            xaxis_title="",
            yaxis=dict(
                tickprefix="₹",
                tickformat=",.0f",
                gridcolor="#334155"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    # MONTHLY FINANCIAL TREND

    st.markdown("### 📅 Monthly Financial Trend")

    if not monthly_data.empty:

        monthly_plot = monthly_data.melt(
            id_vars=["Month"],
            value_vars=["income", "expense"],
            var_name="Transaction Type",
            value_name="Amount"
        )

        monthly_plot["Transaction Type"] = (
            monthly_plot["Transaction Type"]
            .map({
                "income": "Income",
                "expense": "Expenses"
            })
        )

        fig = style_monthly_line_chart(
            monthly_plot,
            "Monthly Income vs Expenses"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:

        st.info("Monthly data is not available.")

    # RECENT TRANSACTIONS

    st.markdown("### 🧾 Recent Transactions")

    recent = filtered_df.head(5).copy()

    if not recent.empty:

        recent["transaction_date"] = (
            recent["transaction_date"]
            .dt.strftime("%d %b %Y")
        )

        st.dataframe(
            recent,
            width="stretch",
            hide_index=True
        )

    else:

        st.info(
            "No transactions available for these filters."
        )


# ============================================================
# 11. ANALYTICS PAGE
# ============================================================

elif page == "📊 Analytics":

    st.markdown("## 📊 Financial Analytics")

    st.markdown("### 🗂️ Category-wise Spending")

    if not expense_df.empty:

        category_data = (
            expense_df.groupby("category")["amount"]
            .sum()
            .reset_index()
            .sort_values("amount", ascending=False)
        )

        col1, col2 = st.columns([1.2, 1])

        with col1:

            fig = px.bar(
                category_data,
                x="category",
                y="amount",
                color="category",
                text_auto=".2s",
                color_discrete_sequence=(
                    px.colors.qualitative.Bold
                )
            )

            fig.update_traces(
                textfont=dict(color="#FFFFFF")
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0b1020",
                plot_bgcolor="#111827",
                font=dict(color="#F8FAFC"),
                showlegend=False,
                xaxis_title="Expense Category",
                yaxis_title="Amount (₹)",
                yaxis=dict(
                    tickprefix="₹",
                    tickformat=",.0f",
                    gridcolor="#334155"
                )
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        with col2:

            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                hole=0.55,
                color_discrete_sequence=(
                    px.colors.qualitative.Bold
                )
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0b1020",
                plot_bgcolor="#111827",
                font=dict(color="#F8FAFC")
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        st.dataframe(
            category_data,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No expense data available.")

    st.divider()

    # MONTHLY ANALYSIS

    st.markdown("### 📅 Monthly Income and Expenses")

    if not monthly_data.empty:

        monthly_plot = monthly_data.melt(
            id_vars=["Month"],
            value_vars=["income", "expense"],
            var_name="Transaction Type",
            value_name="Amount"
        )

        monthly_plot["Transaction Type"] = (
            monthly_plot["Transaction Type"]
            .map({
                "income": "Income",
                "expense": "Expenses"
            })
        )

        fig = style_monthly_line_chart(
            monthly_plot,
            "Monthly Income vs Expenses"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        # MONTHLY SAVINGS TREND

        st.markdown("### 💹 Monthly Savings Trend")

        savings_fig = px.bar(
            monthly_data,
            x="Month",
            y="balance",
            text="balance"
        )

        savings_fig.update_traces(
            marker_color="#A78BFA",
            marker_line_color="#C4B5FD",
            marker_line_width=1,
            texttemplate="₹%{y:,.0f}",
            textposition="outside",
            textfont=dict(
                color="#FFFFFF",
                size=12
            )
        )

        savings_fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1020",
            plot_bgcolor="#111827",
            font=dict(color="#F8FAFC"),
            xaxis=dict(
                title="Month",
                showgrid=False
            ),
            yaxis=dict(
                title="Savings / Balance (₹)",
                tickprefix="₹",
                tickformat=",.0f",
                gridcolor="#334155",
                zerolinecolor="#64748B"
            ),
            margin=dict(
                t=35,
                b=40,
                l=30,
                r=30
            ),
            height=380
        )

        st.plotly_chart(
            savings_fig,
            width="stretch"
        )

        # MONTHLY FINANCIAL TABLE

        st.markdown("### 📋 Monthly Financial Table")

        display_monthly = monthly_data.copy()

        display_monthly["Month"] = (
            display_monthly["Month"]
            .dt.strftime("%b %Y")
        )

        display_monthly = display_monthly.rename(
            columns={
                "income": "Income",
                "expense": "Expenses",
                "balance": "Balance",
                "savings_percentage": "Savings Percentage"
            }
        )

        st.dataframe(
            display_monthly[
                [
                    "Month",
                    "Income",
                    "Expenses",
                    "Balance",
                    "Savings Percentage"
                ]
            ],
            width="stretch",
            hide_index=True
        )

    else:

        st.info(
            "Monthly financial data is not available."
        )


# ============================================================
# 12. TRANSACTIONS PAGE
# ============================================================

elif page == "💳 Transactions":

    st.markdown("## 💳 Transaction History")

    search = st.text_input(
        "🔍 Search transactions",
        placeholder="Search by description or category..."
    )

    transaction_type = st.selectbox(
        "Transaction Type",
        ["All", "Income", "Expense"]
    )

    display_df = filtered_df.copy()

    if search:

        display_df = display_df[
            display_df["description"].astype(str).str.contains(
                search,
                case=False,
                na=False
            ) |
            display_df["category"].astype(str).str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if transaction_type != "All":

        display_df = display_df[
            display_df["transaction_type"]
            == transaction_type.lower()
        ]

    st.metric(
        "Transactions Found",
        len(display_df)
    )

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True
    )

    csv = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Transactions as CSV",
        data=csv,
        file_name="finsight_transactions.csv",
        mime="text/csv"
    )


# ============================================================
# 13. AI FINANCIAL ASSISTANT
# ============================================================

elif page == "🤖 AI Assistant":

    st.markdown("## 🤖 FinSight AI Assistant")

    st.markdown(
        "Ask questions about your finances, transactions "
        "and uploaded financial documents."
    )

    st.info(
        "Your questions are processed using your existing "
        "LangGraph agent, PostgreSQL, ChromaDB and Ollama."
    )

    # INITIALIZE CHAT HISTORY

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    # CLEAR CHAT BUTTON

    col1, col2 = st.columns([4, 1])

    with col2:

        if st.button(
            "🗑️ Clear Chat",
            width="stretch"
        ):

            st.session_state.chat_history = []
            st.session_state.pending_question = None
            st.rerun()

    st.divider()

    # SUGGESTED QUESTIONS

    st.markdown("### 💡 Suggested Questions")

    st.caption(
        "You can select a suggested question or type "
        "your own question below."
    )

    suggestions = [
        "Where does most of my money go?",
        "What is my total income?",
        "What are my total expenses?",
        "How much money is remaining?",
        "Generate my financial report.",
        "Compare my total expenses in PostgreSQL with my PDF."
    ]

    suggestion_cols = st.columns(2)

    for index, question in enumerate(suggestions):

        with suggestion_cols[index % 2]:

            if st.button(
                question,
                key=f"suggestion_{index}",
                width="stretch"
            ):

                st.session_state.pending_question = question
                st.rerun()

    st.divider()

    # DISPLAY CHAT HISTORY

    st.markdown("### 💬 Conversation")

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # MANUAL QUESTION INPUT

    st.markdown("### ✍️ Ask Your Own Question")

    with st.form(
        key="manual_question_form",
        clear_on_submit=True
    ):

        manual_question = st.text_input(
            "Type your financial question",
            placeholder=(
                "Example: How can I reduce my monthly expenses?"
            )
        )

        ask_button = st.form_submit_button(
            "🚀 Ask FinSight AI",
            width="stretch"
        )

    # PROCESS MANUAL OR SUGGESTED QUESTION

    user_question = None

    if st.session_state.pending_question:

        user_question = st.session_state.pending_question
        st.session_state.pending_question = None

    elif ask_button and manual_question.strip():

        user_question = manual_question.strip()

    elif ask_button:

        st.warning("Please enter a question before submitting.")

    # SEND QUESTION TO LANGGRAPH

    if user_question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.spinner(
            "FinSight AI is analyzing your question..."
        ):

            try:

                result = agent_app.invoke({
                    "messages": [
                        HumanMessage(content=user_question)
                    ]
                })

                answer = result["messages"][-1].content

                if not isinstance(answer, str):
                    answer = str(answer)

            except Exception as e:

                answer = (
                    "Unable to process your question.\n\n"
                    f"Error details: {str(e)}"
                )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

        st.rerun()


# ============================================================
# 14. FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <center style="
        color:#94A3B8;
        font-size:12px;
        padding:10px;
    ">
        💎 FinSight AI | Agentic Financial Analyst |
        PostgreSQL + ChromaDB + Ollama + LangGraph
    </center>
    """,
    unsafe_allow_html=True
)
