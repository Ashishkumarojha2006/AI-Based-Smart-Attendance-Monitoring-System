import sqlite3

conn = sqlite3.connect("database.db")   
cursor = conn.cursor()

cursor.execute("SELECT category, COUNT(*) FROM predictions GROUP BY category")
print(cursor.fetchall())

conn.close()