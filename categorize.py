import sqlite3
import joblib

db_path= "news.db"
model_path="categorizer.joblib"
news_table="news"
output_table = "category"

model = joblib.load(model_path)

def text(title,summary):
    return ((title or "")+" "+(summary or "")).strip()

def categorize(title,summary):
    input = text(title,summary)
    if not input:
        return  "OTHER"
    return model.predict([input])[0]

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
    category=categorize(title,summary)

    c.execute(f"""
        INSERT INTO {output_table} (id, title, summary, category)
        VALUES (?,?,?,?)
        ON CONFLICT(id) DO UPDATE SET
            title = excluded.title,
            summary = excluded.summary,
            category = excluded.category     
""", (news_id, title,summary,category))

conn.commit()
conn.close()