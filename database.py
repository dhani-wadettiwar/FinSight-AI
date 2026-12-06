
import psycopg
import os
from dotenv import load_dotenv

# Load database credentials
load_dotenv()


# Function to connect to PostgreSQL
def connect_db():
    try:
        connection = psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )

        print("Successfully connected to FinSight AI database!")
        return connection

    except Exception as error:
        print("Database connection failed:", error)
        return None


# Function to retrieve transactions
def get_transactions():

    connection = connect_db()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM transactions")

        records = cursor.fetchall()

        print("\nFINANCIAL TRANSACTIONS")
        print("----------------------")

        for record in records:
            print(record)

        cursor.close()

    except Exception as error:
        print("Error retrieving transactions:", error)

    finally:
        connection.close()
        print("\nDatabase connection closed.")


# Main program
if __name__ == "__main__":
    get_transactions()
