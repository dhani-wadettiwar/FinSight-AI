
import ollama


def generate_response(question):

    try:
        response = ollama.chat(
            model="llama3.2:1b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are FinSight AI, a helpful financial "
                        "analysis assistant. Explain financial "
                        "concepts in simple language. "
                        "Never invent financial data."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        return response["message"]["content"]

    except Exception as e:
        return f"Error connecting to Ollama: {e}"


def generate_financial_recommendations(financial_data):

    prompt = f"""
You are FinSight AI, a careful personal financial analyst.

Analyze ONLY the following verified financial information:

{financial_data}

IMPORTANT FINANCIAL ACCURACY RULES:

1. Treat all supplied financial amounts and percentages as correct.
2. Do not recalculate or change the supplied percentages.
3. Never confuse expense percentage with savings percentage.
4. If income is greater than expenses, say so.
5. If expenses are greater than income, say so.
6. A high positive savings percentage is a positive observation,
   not a low savings percentage.
7. Category spending percentages refer to TOTAL EXPENSES,
   not remaining balance or income, unless explicitly stated.
8. Never describe expenses as higher than income when the
   supplied data shows the opposite.
9. Do not invent financial transactions or personal details.
10. If information is insufficient, clearly mention it.

Generate these five sections:

1. Financial Overview
Summarize income, expenses, balance and savings percentage.

2. Spending Analysis
Identify the highest expense category and its supplied
percentage of total expenses.

3. Positive Observations
Mention genuinely positive financial indicators.

4. Areas to Improve
Give realistic suggestions without making unsupported claims.

5. Smart Recommendations
Provide exactly three practical recommendations.

Use simple English and concise bullet points.

Before responding, check that every statement agrees
with the supplied financial figures.
"""

    try:
        response = ollama.chat(
            model="llama3.2:1b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are FinSight AI. Financial accuracy "
                        "is more important than generating a long "
                        "answer. Never contradict supplied data."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.1
            }
        )

        return response["message"]["content"]

    except Exception as e:
        return f"AI recommendations unavailable: {e}"


if __name__ == "__main__":

    print("\n==============================")
    print("       FINSIGHT AI - LLM")
    print("==============================")

    question = input("\nAsk your question: ")

    print("\nFinSight AI Response:")
    print(generate_response(question))
