import sqlite3

# Connect to the same database file
conn = sqlite3.connect("news.db")
c = conn.cursor()

# Read all rows (limit for readability)
for row in c.execute("SELECT * FROM category ORDER BY ROWID DESC LIMIT 10000"):
    print(row)

# Number of Rows
c.execute("SELECT COUNT(*) FROM news")
row_count = c.fetchone()[0]
print("Rows:", row_count)

# Wipe table
"""
c.execute("DELETE FROM category")
conn.commit()
"""
conn.close()
