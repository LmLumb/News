import sqlite3
import joblib
from utils import categorize

db_path= "news.db"
model_path="categorizer.joblib"
news_table="news"
output_table = "category"

def main():
    model = joblib.load(model_path)
    conn=sqlite3.connect(db_path)
    c = conn.cursor()

    # ---- Create output table ----
    c.execute(f"""
    CREATE TABLE IF NOT EXISTS {output_table} (
        id TEXT PRIMARY KEY,
        title TEXT,
        summary TEXT,
        category TEXT
    )
    """)

    # ---- Read all articles from news table ----
    c.execute(f"""SELECT n.id,n.title, n.summary 
                FROM {news_table} n
                LEFT JOIN {output_table} c
                    ON n.id = c.id
                WHERE c.id is NULL
    """)
    rows = c.fetchall()

    for news_id, title, summary in rows:
        category=categorize(title,summary,model)

        c.execute(f"""
            INSERT INTO {output_table} (id, title, summary, category)
            VALUES (?,?,?,?)
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                summary = excluded.summary,
                category = excluded.category     
    """, (news_id, title,summary,category))

    print("category done")
    conn.commit()
    conn.close()

if __name__=="__main__":
    main()