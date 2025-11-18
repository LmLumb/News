import sqlite3
import pandas as pd
from datetime import datetime
from dash import Dash, dcc, html, dash_table, Input, Output

# --- CONFIG ---
DB_PATH = "news.db"  # adjust if needed


def load_data():
    """
    Load and join news + category.
    If you don't have a category table yet, simplify this to just SELECT * FROM news.
    """
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT 
            n.id,
            n.title,
            n.summary,
            n.published,
            n.source,
            n.link,
            c.category
        FROM news n
        LEFT JOIN category c ON n.id = c.id
        ORDER BY n.published DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    # Try to parse published as datetime for nicer filtering/sorting
    if "published" in df.columns:
        try:
            df["published"] = pd.to_datetime(df["published"], errors="coerce")
        except Exception:
            pass

    return df


# Initial data load
df = load_data()

# --- DASH APP ---
app = Dash(__name__)
app.title = "News Dashboard"

app.layout = html.Div(
    style={"fontFamily": "Arial, sans-serif", "margin": "20px"},
    children=[
        html.H1("News Dashboard", style={"marginBottom": "10px"}),

        html.Div(
            [
                html.Div(
                    [
                        html.Label("Category"),
                        dcc.Dropdown(
                            id="category-filter",
                            options=(
                                [{"label": "All", "value": "ALL"}]
                                + [
                                    {"label": cat, "value": cat}
                                    for cat in sorted(
                                        df["category"].dropna().unique().tolist()
                                    )
                                ]
                                if "category" in df.columns
                                else [{"label": "All", "value": "ALL"}]
                            ),
                            value="ALL",
                            clearable=False,
                        ),
                    ],
                    style={"width": "25%", "display": "inline-block", "marginRight": "20px"},
                ),
                html.Div(
                    [
                        html.Label("Search (title / summary)"),
                        dcc.Input(
                            id="search-text",
                            type="text",
                            placeholder="Type to search...",
                            style={"width": "100%"},
                        ),
                    ],
                    style={"width": "45%", "display": "inline-block", "marginRight": "20px"},
                ),
                html.Div(
                    [
                        html.Label("Last refresh"),
                        html.Div(id="last-refresh-label", style={"marginTop": "5px"}),
                    ],
                    style={"width": "20%", "display": "inline-block"},
                ),
            ],
            style={"marginBottom": "20px"},
        ),

        dash_table.DataTable(
            id="news-table",
            columns=[
                {"name": "Published", "id": "published"},
                {"name": "Source", "id": "source"},
                {"name": "Category", "id": "category"},
                {"name": "Title", "id": "title"},
                {"name": "Summary", "id": "summary"},
                {"name": "URL", "id": "url"},
            ],
            data=df.to_dict("records"),
            page_size=20,
            sort_action="native",
            filter_action="none",
            style_table={"overflowX": "auto"},
            style_cell={
                "textAlign": "left",
                "fontSize": 12,
                "padding": "5px",
                "maxWidth": 400,
                "whiteSpace": "normal",
            },
            style_header={
                "fontWeight": "bold",
                "backgroundColor": "#f2f2f2",
            },
        ),

        # Auto refresh every 60 seconds (optional)
        dcc.Interval(
            id="interval-refresh",
            interval=60 * 1000,  # 60 seconds
            n_intervals=0
        ),
    ],
)


@app.callback(
    Output("news-table", "data"),
    Output("last-refresh-label", "children"),
    Input("category-filter", "value"),
    Input("search-text", "value"),
    Input("interval-refresh", "n_intervals"),
)
def update_table(selected_category, search_text, n):
    # Reload fresh data each time (simple + safe)
    df = load_data()

    # Category filter
    if selected_category and selected_category != "ALL" and "category" in df.columns:
        df = df[df["category"] == selected_category]

    # Text search in title + summary
    if search_text:
        text = search_text.lower()
        df = df[
            df["title"].fillna("").str.lower().str.contains(text)
            | df["summary"].fillna("").str.lower().str.contains(text)
        ]

    # Format published nicely as string for display
    if "published" in df.columns and pd.api.types.is_datetime64_any_dtype(df["published"]):
        df["published"] = df["published"].dt.strftime("%Y-%m-%d %H:%M")

    last_refresh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return df.to_dict("records"), last_refresh


if __name__ == "__main__":
    app.run(debug=True)
