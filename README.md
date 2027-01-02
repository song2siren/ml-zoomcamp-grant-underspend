# Grant Underspend Predictor

Capstone project for the DataTalksClub [Machine Learning Zoomcamp 2026](https://github.com/DataTalksClub/machine-learning-zoomcamp).

Estimates how likely an organisation is to underspend its Innovate UK grant, using what is known when the project starts.

**Try it:** [web app](https://grant-underspend.streamlit.app) · [API documentation](https://graceful-frost-5685.fly.dev/docs)

Progress against the course's evaluation criteria is tracked in [docs/project-evaluation.md](docs/project-evaluation.md).

## Problem description

Innovate UK, the UK's innovation agency, offers grants to businesses, universities and other organisations working on research and development projects. Each organisation in a project is offered a grant towards its costs, and claims it as the work goes on.

Some organisations finish without claiming all of the grant they were offered. That matters for:

- **funders**, because unclaimed money could have supported other projects
- **organisations**, because a budget built on the full grant leaves a gap to fill
- **grant advisers**, who help organisations plan realistic budgets

This project predicts whether an organisation will **claim less than 80% of its grant**, using only information available when the project starts: the type and size of organisation, the type of funding, the grant amount and costs, the project length, the number of partners, the sector and the region. The model returns a probability and compares it with the average, so that higher-risk grants can be checked on early.

**Why 80%:** most grants are claimed almost in full, and the share claimed tails off gradually with no natural break. 80% ignores small shortfalls and still leaves about 4,600 underspent grants to learn from (13% of the total).

**Limitations**

- It estimates risk; it doesn't predict what will happen to a particular grant. Most grants it rates as high risk are still claimed in full.
- The data records grant claimed, which can't be more than the grant offered, so overspending can't be seen.
- The data doesn't say why a grant was underspent.
- 955 grants with nothing claimed at all were left out, because the data doesn't show whether they were never claimed or simply not recorded.

## Key findings

From the exploration in [`notebook.ipynb`](notebook.ipynb):

- **The type of organisation matters most.** Large organisations underspent 30% of the time, against 8% for micro and small firms, and the gap holds within the same type of funding.
- **Knowledge Transfer Partnerships underspend often** (25%).
- **Partners underspend more often than lead organisations**, and organisations working alone least often.
- **The share of costs covered by the grant mostly repeats the type of organisation**, because Innovate UK sets it largely by organisation size.
- **Project descriptions add little.** Some themes stand out, such as maritime projects (21% underspent), but adding the words didn't improve the models.

## Model

Five models were trained and tuned on a validation set, splitting the data by project so that partners in the same project never appear in both training and testing.

| Model | Validation AUC |
|---|---|
| Logistic regression | 0.706 |
| Decision tree | 0.715 |
| Neural network (PyTorch) | 0.723 |
| XGBoost | 0.733 |
| **Random forest** | **0.737** |

The random forest was chosen and scored **0.739 on the test set**. The 20% of test grants it rated riskiest contained about half of all underspends: 29% of them were underspent, against 3.5% of the lowest-risk 20%.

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

## Web app

A simple web app lets anyone try the model without writing code: https://grant-underspend.streamlit.app

![The web app showing a result](docs/images/web-app.png)

It sends each request to the deployed service on Fly.io, and shows the chance of underspending, how that compares with the average, and which findings from the exploration apply. The code is in [`app/app.py`](app/app.py), and it runs on [Streamlit Community Cloud](https://streamlit.io/cloud).

To run it locally:

```bash
uv run --with streamlit streamlit run app/app.py
```   

## Acknowledgements

Data: UK Research and Innovation, [Innovate UK funded projects](https://www.ukri.org/publications/innovate-uk-funded-projects-since-2004/), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Thanks to [DataTalksClub](https://github.com/DataTalksClub) and Alexey Grigorev for the Machine Learning Zoomcamp.