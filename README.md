
# Python Docker Pipeline

A simple Python pipeline project using Python 3.15+
with a virtual environment and Docker support.

## Features

- Python 3.15+ environment
- Virtual environment support
- Dockerfile configuration
- One-command pipeline execution
- Simple pipeline execution stub

## Prerequisites

- Python 3.11 or higher
- Git
- Docker Desktop (optional for local execution)

## Project Structure

python-docker-pipeline/
│
├── pipeline.py
├── requirements.txt
├── Dockerfile
├── README.md
├── run.bat
└── .gitignore

## Setup Instructions

Clone the repository:

    git clone https://github.com/Ari1952004/python-docker-pipeline.git

Navigate into the project:

    cd python-docker-pipeline

Create a virtual environment:

    python -m venv .venv

Activate the environment:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Run the Pipeline

    python pipeline.py

Or execute:

    .\run.bat

## Docker Execution

Build the Docker image:

    docker build -t python-docker-pipeline .

Run the container:

    docker run --rm python-docker-pipeline

## Expected Output

Pipeline execution started...

Pipeline execution completed successfully!

## Team Responsibilities
## The project responsibilities have been distributed among the following team members:

Nitin Pawar: Data Loader and Data Checks

Ariharapandi M: Dashboard Development

Shikha Gupta: Data Warehouse and Measures

Rashmi: Report Generation

All team members have agreed upon their respective responsibilities.

## Streamlit Service Analytics Dashboard

An interactive dashboard developed for the Aravali Estates | CivicPulse Service Analytics project.

### Dashboard Features

The dashboard contains 12 analytical pages:

1. Executive Summary
2. Weekly Request Position
3. Volume & Backlog
4. Completion Time
5. Contract Compliance
6. Emergencies
7. Penalty Exposure & Cap
8. What Drives Exposure
9. On-Hold Analysis
10. Monthly Site Statement
11. Breach Explorer
12. Data Quality & Reconciliation

### Technologies Used

- Python
- Streamlit
- Pandas
- DuckDB
- Plotly

### Run the Streamlit Dashboard

From the project root directory, activate the virtual environment:

    .\.venv\Scripts\Activate.ps1

Install the required dependencies:

    pip install -r requirements.txt

Launch the dashboard:

    python -m streamlit run .\streamlit_app\app.py

Open the dashboard in your browser:

    http://localhost:8501

### Database Location

The dashboard reads the analytics database from:

    Loaded 12 moths of data/database/analytics.duckdb

Ensure the database is available locally before launching the dashboard.

