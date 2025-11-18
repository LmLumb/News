import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import DBSCAN
from email.utils import parsedate_to_datetime
from datetime import datetime
from datetime import timedelta


db_path="news.db"
news_table="news"
window = timedelta(hours=12)
today = datetime.utcnow().date()
today_str = today.isoformat()

def parse_ts(ts):
    if ts is None:
        return None
    try:
        return datetime.fromisoformat(ts)
    except:
        pass
    try:
        return parsedate_to_datetime(ts)
    except:
        pass


def text(title, summary):
    title = title or ""
    summary = summary or ""
    return (title + " " + summary ).strip()

def fetch_articles(conn):
    cur=conn.cursor()
    cur.execute(f"""
    SELECT id, title, summary, published
    FROM {news_table}
    WHERE (
            (title IS NOT NULL AND title !='')
        OR (summary IS NOT NULL AND summary !='')
        )
        AND date(published)=date(?)
    """, (today_str,))
    rows = cur.fetchall()
    articles=[
        {"id":row[0], "title":row[1], "summary":row[2], "published":parse_ts(row[3])}
        for row in rows
    ]
    return articles

def vectorize_articles(articles):
    texts = [text(a["title"], a["summary"]) for a in articles]
    vectorizer = TfidfVectorizer(
        ngram_range=(1,2),
        stop_words="english",
        min_df=1
    )
    X = vectorizer.fit_transform(texts)
    return X

def cluster_articles(X, articles, eps=0.6, min_samples=2):
    sim_matrix = cosine_similarity(X)
    distance_matrix = 1-sim_matrix
    distance_matrix[distance_matrix<0]=0.0
    print("min dist:", distance_matrix.min(), "max dist:", distance_matrix.max())

    n=len(articles)
    for i in range(n):
        ti=articles[i]["published"]
        if ti is None:
            continue
        for j in range(i+1, n):
            tj = articles[j]["published"]
            if tj is None:
                continue
            if abs(ti-tj) > window:
                distance_matrix[i,j]=1
                distance_matrix[j,i]=1

    db = DBSCAN(
        eps=eps,
        min_samples=min_samples,
        metric='precomputed'
    ).fit(distance_matrix)

    labels = db.labels_
    return labels

def main():
    conn=sqlite3.connect(db_path)
    articles=fetch_articles(conn)

    if not articles:
        return

    X = vectorize_articles(articles)
    labels = cluster_articles(X, articles, eps=0.6, min_samples=2)
    clusters={}
    for article, label in zip(articles, labels):
        clusters.setdefault(label, []).append(article)

    for label, arts in clusters.items():
        if label==-1:
            print("Bruit")
        else:
            print(f"Cluster {label} ({len(arts)} articles)")

        for a in arts:
            print(f"- {a['title']} - {a['published']}")
    conn.close()


if __name__ == "__main__":
    main()
