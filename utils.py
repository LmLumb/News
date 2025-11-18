import sqlite3
from bs4 import BeautifulSoup

def text(title,summary):
    return ((title or "")+" "+(summary or "")).strip()

def categorize(title,summary,model):
    doc = text(title,summary)
    if not doc:
        return  "OTHER"
    return model.predict([doc])[0]

def clean_summary(summary:str)->str:
    if not summary:
        return ""
    soup = BeautifulSoup(summary, features="lxml")
    for tag in soup(["script", "style","noscript"]):
        tag.decompose()
    text=soup.get_text(separator=" ", strip=True)
    text=" ".join(text.split())
    return text

def wipe(db: str, table: str):
    allowed_tables = {"news", "category"}
    if table not in allowed_tables:
        raise ValueError(f"Invalid table name: {table}")

    conn = sqlite3.connect(db)
    c = conn.cursor()
    c.execute(f"DELETE FROM {table}")
    conn.commit()
    conn.close()