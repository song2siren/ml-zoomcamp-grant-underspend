"""Feature preparation shared by train.py and predict.py."""

import numpy as np
import pandas as pd

CATEGORICAL = ["enterprise_size", "product_type", "sector_group", "region", "is_lead", "iscf"]
NUMERICAL = ["log_award", "grant_share_of_costs", "months", "partners", "start_year"]

SIZE_NAMES = {
    "Micro": "Micro/Small",
    "Small": "Micro/Small",
    "Micro or small": "Micro/Small",
    "Micro/ Small": "Micro/Small",
    "Industrial: Large": "Large",
}


def add_features(df, main_sectors):
    """Add the model's features to a data frame of grants.

    Needs: enterprise_size, product_type, sector, region, is_lead, iscf,
    award_offered, total_costs, start_date, end_date and partners.
    """
    df = df.copy()
    df["enterprise_size"] = df["enterprise_size"].replace(SIZE_NAMES)
    df["sector_group"] = df["sector"].where(df["sector"].isin(main_sectors), "Other")
    df["log_award"] = np.log1p(df["award_offered"])
    df["grant_share_of_costs"] = (df["award_offered"] / df["total_costs"]).clip(upper=1)
    df["months"] = (df["end_date"] - df["start_date"]).dt.days / 30.4
    df["start_year"] = df["start_date"].dt.year
    df[CATEGORICAL] = df[CATEGORICAL].fillna("Unknown")
    return df


def to_dicts(df):
    return df[CATEGORICAL + NUMERICAL].to_dict(orient="records")
