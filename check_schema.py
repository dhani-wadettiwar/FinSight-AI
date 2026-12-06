
from database import connect_db

def check_schema():
    connection = connect_db()

    if connection is None:
        print("Database connection failed.")
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position;
        """)

        results = cursor.fetchall()

        print("\n===== FINSIGHT AI DATABASE STRUCTURE =====")

        for table, column, data_type in results:
            print(f"Table: {table} | Column: {column} | Type: {data_type}")

        cursor.close()

    except Exception as e:
        print("Error:", e)

    finally:
        connection.close()


if __name__ == "__main__":
    check_schema()
