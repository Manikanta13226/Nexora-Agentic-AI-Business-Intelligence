
import pyodbc

CONNECTION_STRING = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=GlobalElectronicsDB;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

def get_connection():
    return pyodbc.connect(
        CONNECTION_STRING,
        timeout=60
    )


def execute_query(query, params=()):

    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute(query, params)

        columns = [
            column[0]
            for column in cursor.description
        ]

        results = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        return results

    finally:
        connection.close()
