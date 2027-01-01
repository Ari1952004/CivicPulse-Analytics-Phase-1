
# CivicPulse Analytics Phase 1


A Python-based service analytics project with a virtual environment and Docker support, developed for the Aravali Estates CivicPulse Service Analytics project.

## Features

- Python environment
- Virtual environment support
- Dockerfile configuration
- One-command pipeline execution
- Interactive Streamlit analytics dashboard

## Prerequisites

- Python 3.11 or higher
- Git
- Docker Desktop (optional for local execution)

## Project Structure

```text
CivicPulse-Analytics-Phase-1/
│
├── pipeline.py
├── requirements.txt
├── Dockerfile
├── README.md
├── run.bat
├── streamlit_app/
└── .gitignore
```

## Setup Instructions

Clone the repository:

```bash
git clone https://github.com/Ari1952004/CivicPulse-Analytics-Phase-1.git
```

Navigate into the project:

```bash
cd CivicPulse-Analytics-Phase-1
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Pipeline

```bash
python pipeline.py
```

Or execute:

```powershell
.\run.bat
```

## Docker Execution

Build the Docker image:

```bash
docker build -t civicpulse-analytics-phase-1 .
```

Run the container:

```bash
docker run --rm civicpulse-analytics-phase-1
```

## Expected Output

```text
Pipeline execution started...

Pipeline execution completed successfully!
```

## Team Responsibilities - Phase 1

The project responsibilities have been distributed among the following team members:

- **Nitin Pawar:** Data Loader and Data Checks
- **Ariharapandi M:** Dashboard Development
- **Shikha Gupta:** Data Warehouse and Measures
- **Rashmi:** Report Generation

All team members have agreed upon their respective responsibilities.

---

## Team Responsibilities - Phase 2

The project responsibilities have been distributed among the following team members:

- **Shikha Gupta:** Baseline and Backtest Harness
- **Rashmi:** Models, Features
- **Nitin Pawar:** Leakage Test, Release
- **Ariharapandi M:** Service Card, Change request
  
All team members have agreed upon their respective responsibilities.

---

# Streamlit Service Analytics Dashboard

An interactive dashboard developed for the **Aravali Estates | CivicPulse Service Analytics** project.

## Live Dashboard

**Access the deployed dashboard here:**

[Open CivicPulse Analytics Dashboard](https://civicpulse-analytics-phase-1.streamlit.app/)

The dashboard is deployed using Streamlit Community Cloud.

## Dashboard Features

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

## Technologies Used

- Python
- Streamlit
- Pandas
- DuckDB
- Plotly

## Run the Streamlit Dashboard Locally

From the project root directory, activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the dashboard:

```bash
python -m streamlit run .\streamlit_app\app.py
```

Open the dashboard in your browser:

```text
http://localhost:8501
```

## Database Information

- **Local execution:** Uses the original analytics database stored locally.
- **Cloud deployment:** Uses a separate synthetic demonstration database.
- The cloud deployment does not expose actual client or resident records.

The synthetic database contains demonstration records and is intended for showcasing dashboard functionality. Its metrics do not represent actual client performance.
