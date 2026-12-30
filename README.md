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

## Deploy to the cloud

The service runs on [Fly.io](https://fly.io), which builds the image from the `Dockerfile` and runs it on a small machine in London. The settings are in [`fly.toml`](fly.toml). The machine stops when idle, so the first request after a quiet spell can take a few seconds.

**Live service:** https://graceful-frost-5685.fly.dev (try it at [`/docs`](https://graceful-frost-5685.fly.dev/docs))

Test it with the same script, passing the address:

```bash
uv run python test.py https://graceful-frost-5685.fly.dev
```

![Testing the deployed service through its /docs page](docs/images/fly-deployment.png)

### Deploy your own copy

1. Install the Fly.io command-line tool and sign up or log in:

   ```bash
   curl -L https://fly.io/install.sh | sh
   export PATH="$HOME/.fly/bin:$PATH"
   fly auth login
   ```

2. Create an app from `fly.toml`, with a new name and one machine:

   ```bash
   fly launch --copy-config --generate-name --ha=false --no-deploy
   ```

3. Build and deploy it:

   ```bash
   fly deploy --ha=false
   ```

   The output ends with the app's address.

4. When you've finished, delete the app so there are no further charges:

   ```bash
   fly apps destroy <app-name>
   ```
   