import sqlite3
import pandas as pd
from dash import Dash, dcc, html, dash_table, Input, Output

db_path = "news.db"
news_table = "news"
category_table = "category"

def load_data():
    conn = sqlite3.connect(db_path)
    query=f"""
        SELECT
        n.id,n.title,n.summary,n.source,n.published, c.category
        FROM {news_table} n
        LEFT JOIN {category_table} c
            ON n.id = c.id
        ORDER BY n.rowid DESC
    """
    df=pd.read_sql_query(query,conn)
    conn.close()
    return df

df = load_data()
app = Dash(__name__)
app.title = "News Recap"

app.layout = html.Div(
    style={"padding":"20px"},
    children=[
        html.H1("News Recap"),

        dash_table.DataTable(
            id="news-table",
            columns=[{'name':col,"id":col} for col in df.columns],
            data=df.to_dict("records"),
            page_size=20,
            sort_action="native",
            style_table={"overflowX":"auto"},
            style_cell={
                "textAlign":"left",
                "whiteSpace":"normal",
                "height":"auto",
            },
            editable=False,
        ),
    ]
)

if __name__ == "__main__":
    app.run_server(debug=True) 