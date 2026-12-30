# Project Evaluation

Reference: the [evaluation criteria](https://github.com/DataTalksClub/machine-learning-zoomcamp/tree/main/projects#evaluation-criteria) of the [Machine Learning Zoomcamp](https://github.com/DataTalksClub/machine-learning-zoomcamp), as of 17/12/2026.

Key: ✅ criterion fully met · 🟨 partly met · ⬜ not started

**Self-assessed total so far: 16 / 16** (last updated 30/12/2026)

- ✅ Problem description
  - [ ] 0 points: Problem is not described
  - [ ] 1 point: Problem is described in README briefly without much details
  - [x] 2 points: Problem is described in README with enough context, so it's clear what the problem is and how the solution will be used

  **Evidence:** the README's [Problem description](../README.md#problem-description) explains the problem, who would use the model and how, why 80% was chosen, and the limitations. [Key findings](../README.md#key-findings) and [Model](../README.md#model) summarise the results.

  **Still to do:** –

- ✅ EDA
  - [ ] 0 points: No EDA
  - [ ] 1 point: Basic EDA (looking at min-max values, checking for missing values)
  - [x] 2 points: Extensive EDA (ranges of values, missing values, analysis of target variable, feature importance analysis)
    - For images: analysing the content of the images
    - For texts: frequent words, word clouds, etc

  **Evidence:** [`notebook.ipynb`](../notebook.ipynb):
  - **Ranges and missing values:** section 2 checks column types, gaps and value ranges, counts the data problems and explains which rows were removed.
  - **Target variable:** section 3 plots the share of each grant spent, examines grants with nothing spent and compares cut-offs before choosing 80%.
  - **Feature analysis:** section 5.1 compares underspend rates by organisation type, funding type, region, role and sector. Section 5.2 does the same for grant size, share of costs covered, project length and number of partners.
  - **Text:** section 5.3 shows the most frequent words in project descriptions, and those most and least linked to underspending.
  - **Feature importance:** section 5.4 ranks the categories by mutual information and the numbers by correlation.

  **Still to do:** –

- ✅ Model training
  - [ ] 0 points: No model training
  - [ ] 1 point: Trained only one model, no parameter tuning
  - [ ] 2 points: Trained multiple models (linear and tree-based)
    - For neural networks: tried multiple variations - with dropout or without, with extra inner layers or without
  - [x] 3 points: Trained multiple models and tuned their parameters
    - For neural networks: same as previous, but also with tuning: adjusting learning rate, dropout rate, size of the inner layer, etc.

  **Evidence:** [`notebook.ipynb`](../notebook.ipynb) section 6: logistic regression (6.2), decision tree (6.3), random forest (6.4), XGBoost (6.5) and a neural network (6.7), each tuned on the validation set. The neural network was tuned for learning rate, inner layer size, dropout and an extra inner layer. Section 7 tests the chosen random forest on the test set (AUC 0.739).

  **Still to do:** –

- ✅ Exporting notebook to script
  - [ ] 0 points: No script for training a model
  - [x] 1 point: The logic for training the model is exported to a separate script

  **Evidence:** [`train.py`](../train.py) repeats the notebook's cleaning, split and final model, then saves it to `model.bin`. Shared feature preparation is in [`features.py`](../features.py).

  **Still to do:** –

- ✅ Reproducibility
  - [ ] 0 points: Not possible to execute the notebook and the training script. Data is missing or it's not easily accessible
  - [x] 1 point: It's possible to re-execute the notebook and the training script without errors. The dataset is committed in the project repository or there are clear instructions on how to download the data

  **Evidence:** the data is committed in [`data/`](../data), and [`prepare_data.py`](../prepare_data.py) rebuilds it from UKRI's original spreadsheet. The notebook and `train.py` both ran without errors from a fresh clone, following the README's setup steps (30/12/2026).

  **Still to do:** –

- ✅ Model deployment
  - [ ] 0 points: Model is not deployed
  - [x] 1 point: Model is deployed (with Flask, BentoML or a similar framework)

  **Evidence:** [`predict.py`](../predict.py) serves the model with FastAPI, and [`test.py`](../test.py) sends it two example grants. [Screenshot of the service responding](images/predict-docs.png).

  **Still to do:** –

- ✅ Dependency and environment management
  - [ ] 0 points: No dependency management
  - [ ] 1 point: Provided a file with dependencies (requirements.txt, pipfile, bentofile.yaml with dependencies, etc)
  - [x] 2 points: Provided a file with dependencies and used virtual environment. README says how to install the dependencies and how to activate the env

  **Evidence:** [`pyproject.toml`](../pyproject.toml) and [`uv.lock`](../uv.lock), with the virtual environment set up and activated as described in the README's [Set up the environment](../README.md#set-up-the-environment) section.

  **Still to do:** –

- ✅ Containerization
  - [ ] 0 points: No containerization
  - [ ] 1 point: Dockerfile is provided or a tool that creates a docker image is used (e.g. BentoML)
  - [x] 2 points: The application is containerized and the README describes how to build a container and how to run it

  **Evidence:** [`Dockerfile`](../Dockerfile), with build and run commands in the README's [Run with Docker](../README.md#run-with-docker) section.

  **Still to do:** –

- ✅ Cloud deployment (bonus)
  - [ ] 0 points: No deployment to the cloud
  - [ ] 1 point: Docs describe clearly (with code) how to deploy the service to cloud or kubernetes cluster (local or remote)
  - [x] 2 points: There's code for deployment to cloud or kubernetes cluster (local or remote). There's a URL for testing - or video/screenshot of testing it

  **Evidence:** [`fly.toml`](../fly.toml) and the deployment steps in the README's [Deploy to the cloud](../README.md#deploy-to-the-cloud) section. Live service at https://graceful-frost-5685.fly.dev, with a [screenshot of it responding](images/fly-deployment.png).

  **Still to do:** keep the service running until peer reviews close on 11 January.