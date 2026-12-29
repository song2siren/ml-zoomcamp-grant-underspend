# Grant Underspend Predictor

Capstone project for the DataTalksClub [Machine Learning Zoomcamp 2026](https://github.com/DataTalksClub/machine-learning-zoomcamp).

Estimates how likely an organisation is to underspend its Innovate UK grant, using what is known when the project starts.

> **Work in progress.** Progress against the course criteria is tracked in [docs/project-evaluation.md](docs/project-evaluation.md).

## Problem description

Innovate UK offers grants to organisations working on innovation projects. Some finish without claiming all of the grant they were offered. That money could have supported other work, and an organisation that budgeted for the full amount has a gap to fill.

This project predicts whether an organisation will claim less than 80% of its grant, so that higher-risk grants can be looked at early.

## Dataset

[Innovate UK funded projects](https://www.ukri.org/publications/innovate-uk-funded-projects-since-2004/), 2016/17 to present, published by UK Research and Innovation (UKRI). This project uses the version dated 7 December 2026.

| File | Contents |
|---|---|
| `data/grants.csv` | One row per organisation per project: grant details, dates, amounts and status |
| `data/projects.csv.gz` | One row per project: title and public description |

The copy in this repository leaves out the columns holding organisation names, company numbers and addresses. To rebuild it from the original spreadsheet, run `uv run python prepare_data.py`.

**Licence:** [UKRI's terms of use](https://www.ukri.org/who-we-are/terms-of-use/) license most of its website content under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The data files here are adapted from UKRI's and shared on the same terms.

## Set up the environment

Requires [uv](https://docs.astral.sh/uv/), which also installs the right version of Python.

```bash
pip install uv
uv sync
source .venv/bin/activate
```

## Train the model

`model.bin` is already in the repository, so this step is optional. To retrain it:

```bash
uv run python train.py
```

This repeats the cleaning, split and final model from `notebook.ipynb`, prints the test AUC (0.739) and saves the model to `model.bin`.

## Run the web service

```bash
uv run python predict.py
```

The service runs on port 9696. In a second terminal, send it two example grants:

```bash
uv run python test.py
```

You can also open http://localhost:9696/docs to try it in the browser.

![The web service responding to a request](docs/images/predict-docs.png)

## Run with Docker

```bash
docker build -t grant-underspend .
docker run -it --rm -p 9696:9696 grant-underspend
```

Then run `uv run python test.py` in a second terminal, as above.