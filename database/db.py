import sqlite3


DATABASE_NAME = "attendance.db"


def create_connection():
    connection = sqlite3.connect(DATABASE_NAME)

    return connection


def create_tables():
    connection = create_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teachers(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            school TEXT,
            enrolled INTEGER,
            released INTEGER,
            year INTEGER,
            month INTEGER,
            day INTEGER,
            category TEXT,
            confidence REAL
        )
    """)

    connection.commit()
    connection.close()

def save_prediction(school, enrolled, released, year, month, day, category, confidence):

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO predictions
    (school, enrolled, released, year, month, day, category, confidence)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        school,
        enrolled,
        released,
        year,
        month,
        day,
        category,
        confidence
    ))

    connection.commit()
    connection.close()

def get_all_predictions():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT school, enrolled, released, year, month, day,
               category, confidence
        FROM predictions
        ORDER BY id DESC
""")

    records = cursor.fetchall()

    connection.close()

    return records

def get_dashboard_stats():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cursor.fetchone()[0]

    connection.close()

    return {
        "predictions": total_predictions
    }

def get_prediction_distribution():
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT category, COUNT(*)
        FROM predictions
        GROUP BY category
    """)

    result = cursor.fetchall()

    connection.close()

    distribution = {
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for category, count in result:
        if category in distribution:
            distribution[category] = count

    return distribution

if __name__ == "__main__":
    create_tables()

    print("Database created successfully.")

def get_all_predictions():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    SELECT school,
           enrolled,
           released,
           category,
           confidence,
           year,
           month,
           day
    FROM predictions
    """)

    rows = cursor.fetchall()

    connection.close()

    return rows

