"""Train the final model and save it to model.bin.

Repeats the steps in notebook.ipynb: clean the data, split it by project,
then train a random forest on the training and validation sets combined
and check it on the test set.
"""

import pickle

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from features import add_features, to_dicts

UNDERSPEND_CUTOFF = 0.8
MIN_SECTOR_GRANTS = 500
OUTPUT_FILE = "model.bin"


def load_data():
    grants = pd.read_csv("data/grants.csv", parse_dates=["start_date", "end_date"])
    grants["partners"] = grants.groupby("project_id")["project_id"].transform("size")

    df = grants[
        (grants["project_status"] == "Closed")
        & (grants["award_offered"] > 0)
        & (grants["actual_spend"] >= 0)
        & (grants["product_type"] != "Innovation Loans")
        & grants["start_date"].notna()
    ].copy()

    df["share_spent"] = df["actual_spend"] / df["award_offered"]
    df = df[df["share_spent"] > 0].copy()
    df["underspent"] = (df["share_spent"] < UNDERSPEND_CUTOFF).astype(int)
    return df


def split_by_project(df):
    project_ids = df["project_id"].unique()
    full_train_ids, test_ids = train_test_split(project_ids, test_size=0.2, random_state=1)
    train_ids, _ = train_test_split(full_train_ids, test_size=0.25, random_state=1)

    df_train = df[df["project_id"].isin(train_ids)]
    df_full_train = df[df["project_id"].isin(full_train_ids)].reset_index(drop=True)
    df_test = df[df["project_id"].isin(test_ids)].reset_index(drop=True)
    return df_train, df_full_train, df_test


def train_model(df_full_train, main_sectors):
    df_full_train = add_features(df_full_train, main_sectors)
    pipeline = make_pipeline(
        DictVectorizer(sparse=False),
        RandomForestClassifier(n_estimators=200, max_depth=20, min_samples_leaf=5,
                               random_state=1, n_jobs=-1),
    )
    pipeline.fit(to_dicts(df_full_train), df_full_train["underspent"])
    return pipeline


def main():
    df = load_data()
    df_train, df_full_train, df_test = split_by_project(df)
    print(f"{len(df_full_train):,} grants for training, {len(df_test):,} for testing")

    counts = df_train["sector"].value_counts()
    main_sectors = sorted(counts[counts >= MIN_SECTOR_GRANTS].index.drop("Decommissioned", errors="ignore"))

    pipeline = train_model(df_full_train, main_sectors)

    df_test = add_features(df_test, main_sectors)
    test_pred = pipeline.predict_proba(to_dicts(df_test))[:, 1]
    print(f"Test AUC: {roc_auc_score(df_test['underspent'], test_pred):.3f}")

    with open(OUTPUT_FILE, "wb") as f_out:
        pickle.dump({"pipeline": pipeline, "main_sectors": main_sectors,
                     "average_rate": df_full_train["underspent"].mean()}, f_out)
    print(f"Model saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
