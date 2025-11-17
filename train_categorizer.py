import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib

"""
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
"""

MERGE_MAP = {
    "ARTS": "ARTS",
    "ARTS & CULTURE": "ARTS",
    "CULTURE & ARTS": "ARTS",

    "PARENTING": "PARENTING",
    "PARENTS": "PARENTING",
    "DIVORCE":"PARENTING",

    "WORLDPOST": "WORLD NEWS",
    "THE WORLDPOST": "WORLD NEWS",
    "WORLD NEWS": "WORLD NEWS",

    "STYLE": "STYLE & BEAUTY",
    "STYLE & BEAUTY": "STYLE & BEAUTY",

    "GREEN": "ENVIRONMENT",
    "ENVIRONMENT": "ENVIRONMENT",

    "BLACK VOICES": "VOICES",
    "QUEER VOICES": "VOICES",
    "LATINO VOICES": "VOICES",
    "WOMEN":"VOICES",

    "HEALTHY LIVING": "WELLNESS",
    "WELLNESS": "WELLNESS",
    "FIFTY": "WELLNESS",

    "FOOD & DRINK": "FOOD & DRINK",
    "TASTE": "FOOD & DRINK",

    "EDUCATION":"EDUCATION",
    "COLLEGE":"EDUCATION",

    "GOOD NEWS":"OTHER",
    "U.S. NEWS":"OTHER",
    "WEIRD NEWS":"OTHER",
    "IMPACT":"OTHER",

    "MONEY":"BUSINESS",
    "MEDIA":"ENTERTAINMENT"
}

json_path="categorizer/News_Category_Dataset_v3.json"

text_col = "short_description"
title_col = "headline"
topic_col = "category"

model_path = "categorizer.joblib"

df = pd.read_json(json_path,lines=True)
df = df.dropna(subset=[text_col,title_col,topic_col])
# Replace overlapping categories
df[topic_col] = df[topic_col].replace(MERGE_MAP)


def text(df):
    return (df[title_col].fillna("")+" "+df[text_col].fillna("")).str.strip()

df['text'] = text(df)
X = df['text'].astype(str).values
y = df[topic_col].astype(str).values

X_train, X_test, y_train, y_test = train_test_split(
    X,y,test_size=0.2, random_state=42, stratify=y
)

model = make_pipeline(
    TfidfVectorizer(max_features=20000, stop_words="english"),
    LogisticRegression(max_iter=2000)
)

model.fit(X_train,y_train)
y_pred=model.predict(X_test)
print(classification_report(y_test,y_pred,zero_division=0))
joblib.dump(model, model_path)