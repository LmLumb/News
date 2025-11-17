import feedparser
import sqlite3
import hashlib

conn = sqlite3.connect("news.db")
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS news (
    id TEXT PRIMARY KEY,
    source TEXT DEFAULT '',
    title TEXT,
    link TEXT,
    published TEXT,
    summary TEXT
)
""")

# Google News RSS feed for Reuters
feeds = [
    "https://abcnews.go.com/abcnews/usheadlines",
    "https://www.ft.com/rss/home/",
    "https://www.ft.com/rss/home/uk/",
    "http://rss.cnn.com/rss/cnn_topstories.rss",
    "http://www.cbsnews.com/latest/rss/main",
    "https://feeds.content.dowjones.io/public/rss/RSSWorldNews",
    "https://feeds.nbcnews.com/nbcnews/public/news",
    "https://feeds.nbcnews.com/nbcnews/public/world",
    "https://www.theguardian.com/us-news/rss",
    "https://www.politico.com/rss/politicopicks.xml",
    "https://www.politico.com/rss/Top10Blogs.xml",
    "https://moxie.foxnews.com/google-publisher/politics.xml",
    "https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml",
    "https://time.com/tech/feed/",
    "https://feeds.content.dowjones.io/public/rss/RSSMarketsMain",
    "https://feeds.content.dowjones.io/public/rss/WSJcomUSBusiness",
    "https://feeds.content.dowjones.io/public/rss/socialeconomyfeed",
    "https://www.theguardian.com/world/rss",
    "https://feeds.theguardian.com/theguardian/uk/business/rss",
    "https://blogs.nvidia.com/blog/category/robotics/feed/",
    "https://www.theguardian.com/technology/robots/rss",
    "https://emea.softbankrobotics.com/blog/rss.xml",
    "https://www.prnewswire.com/rss/news-releases-list.rss",
    "https://www.prnewswire.com/rss/business-technology-latest-news/business-technology-latest-news-list.rss",
    "https://www.prnewswire.com/rss/consumer-technology-latest-news/consumer-technology-latest-news-list.rss"
    "https://www.prnewswire.com/rss/energy-latest-news/energy-latest-news-list.rss",
    "https://www.prnewswire.com/rss/entertainment-media-latest-news/entertainment-media-latest-news-list.rss",
    "https://www.prnewswire.com/rss/environment-latest-news/environment-latest-news-list.rss",
    "https://www.prnewswire.com/rss/general-business-latest-news/general-business-latest-news-list.rss",
    "https://www.prnewswire.com/rss/heavy-industry-manufacturing-latest-news/heavy-industry-manufacturing-latest-news-list.rss",
    "https://www.prnewswire.com/rss/health-latest-news/health-latest-news-list.rss",
    "https://www.prnewswire.com/rss/multicultural-latest-news/multicultural-latest-news-list.rss",
    "https://www.prnewswire.com/rss/policy-public-interest-latest-news/policy-public-interest-latest-news-list.rss",
    "https://www.prnewswire.com/rss/telecommunications-latest-news/telecommunications-latest-news-list.rss",
    "https://www.prnewswire.com/rss/travel-latest-news/travel-latest-news-list.rss"
    ]

# Iterate through entries
for url in feeds:
    feed = feedparser.parse(url)
    title=getattr(feed.feed, "title", "Unknown Source")
    source_name = f"{title} ({url})"
    for entry in feed.entries:
        uid = hashlib.sha256(entry.link.encode()).hexdigest()  # unique ID for each article
        summary = getattr(entry, "summary","")
        published = (getattr(entry, "published",None)
                     or entry.get("pubDate")
                     or entry.get("updated")
                     or entry.get ("dc:date")
                     or "")
        c.execute("""
            INSERT OR IGNORE INTO news (id, source, title, link, published, summary)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (uid, source_name, entry.title, entry.link, published, summary))


        print("\nTitle:", entry.title)
        print("\nSource:", source_name)
        print("Link:", entry.link)
        print("Published:", published)
        print("Summary:", summary)


conn.commit()
conn.close()
print("All news saved!")