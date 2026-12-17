"""Download Innovate UK's funded projects spreadsheet and save a smaller copy.

Writes two files:
  data/grants.csv       one row per organisation per project
  data/projects.csv.gz  one row per project, with its title and description

Usage:
  uv run python prepare_data.py                 download, then convert
  uv run python prepare_data.py path/to/file    convert a file you downloaded yourself
"""

import sys
import urllib.request
from pathlib import Path

import pandas as pd

PAGE = "https://www.ukri.org/publications/innovate-uk-funded-projects-since-2004/"
URL = (
    "https://www.ukri.org/wp-content/uploads/2022/03/"
    "IUK-071226-FundedProjectsfromFinancialYear2016-17toPresent.xlsx"
)
DATA = Path("data")
RAW = DATA / "funded_projects.xlsx"

# Spreadsheet column -> shorter name. Anything not listed here is dropped.
GRANT_COLUMNS = {
    "Project Number": "project_id",
    "Is Lead Participant": "is_lead",
    "Sector": "sector",
    "Innovate UK Product Type": "product_type",
    "Competition Year": "competition_year",
    "Enterprise Size": "enterprise_size",
    "Address Region": "region",
    "Industrial Strategy Challenge Fund (ISCF)": "iscf",
    "Project Start Date": "start_date",
    "Project End Date": "end_date",
    "Award Offered (£)": "award_offered",
    "Total Costs (£)": "total_costs",
    "Actual Spend to Date (£)": "actual_spend",
    "Project Status": "project_status",
    "Participant Withdrawn From Project": "participant_status",
}
PROJECT_COLUMNS = {
    "Project Number": "project_id",
    "Project Title": "title",
    "Public Description": "description",
}


def download():
    print("Downloading", URL)
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            RAW.write_bytes(response.read())
    except OSError as error:
        sys.exit(
            f"Download failed: {error}\n"
            f"The file name changes when UKRI updates it. Download the '2016 to 2017 to present'\n"
            f"file from {PAGE}\nthen run: uv run python prepare_data.py path/to/file.xlsx"
        )
    return RAW


def read_spreadsheet(path):
    """Read the main sheet, skipping any title rows above the column names."""
    print("Reading the spreadsheet (this can take a minute or two)")
    for sheet in pd.read_excel(path, sheet_name=None, header=None, dtype=object).values():
        is_header = sheet.head(20).apply(
            lambda row: "Project Number" in [str(v).strip() for v in row], axis=1
        )
        if is_header.any():
            position = is_header.to_numpy().argmax()
            df = sheet.iloc[position + 1 :].copy()
            df.columns = [str(c).strip() for c in sheet.iloc[position]]
            return df.dropna(how="all").reset_index(drop=True)
    sys.exit("Couldn't find a sheet with a 'Project Number' column")


def main():
    DATA.mkdir(exist_ok=True)
    df = read_spreadsheet(Path(sys.argv[1]) if len(sys.argv) > 1 else download())

    needed = set(GRANT_COLUMNS) | set(PROJECT_COLUMNS) | {"CRN", "Participant Name"}
    missing = sorted(needed - set(df.columns))
    if missing:
        sys.exit(f"The spreadsheet has changed. Missing columns: {missing}")

    grants = df[list(GRANT_COLUMNS)].rename(columns=GRANT_COLUMNS)

    # Replace company names and numbers with a plain ID, so we can still tell
    # when the same organisation appears in more than one project.
    organisation = df["CRN"].fillna(df["Participant Name"]).astype(str).str.strip().str.lower()
    grants.insert(1, "organisation_id", pd.factorize(organisation, sort=True)[0])

    for column in ["start_date", "end_date"]:
        grants[column] = pd.to_datetime(grants[column], errors="coerce", dayfirst=True).dt.date

    # Each description is repeated for every partner, so store it once per project.
    projects = (
        df[list(PROJECT_COLUMNS)]
        .rename(columns=PROJECT_COLUMNS)
        .groupby("project_id", as_index=False, sort=False)
        .first()
    )

    grants.to_csv(DATA / "grants.csv", index=False)
    projects.to_csv(
        DATA / "projects.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
    )

    print(f"\ngrants:   {len(grants):,} rows, {grants.shape[1]} columns")
    print(f"projects: {len(projects):,} rows")
    for name in ["grants.csv", "projects.csv.gz"]:
        print(f"{name}: {(DATA / name).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
