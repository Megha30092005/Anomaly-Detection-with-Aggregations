# Anomaly Detection with Aggregations using Groq AI

## Project Title
**Anomaly Detection with Aggregations**

## Project Idea
This project detects unusual business patterns using **SQL aggregations**, not a machine learning model.

It flags patterns such as:

- Spike in chargebacks
- Drop in signups
- Surge in refunds

The project then uses **Groq AI** to explain the anomalies in business language and prioritize which alerts deserve attention.

---

## Why This Project Matters

Real anomaly detection is not only about mathematics. It is about communication.

A value may be statistically unusual, but the business team still needs to know:

- Is it important?
- Is it seasonal?
- Is it large enough to act on?
- Should someone be alerted?

This project teaches why thresholds are business decisions, not only technical decisions.

---

## Tech Stack

- Python
- SQLite
- SQL Aggregations
- Streamlit
- Pandas
- Plotly
- Groq AI

---

## Main Features

### 1. SQL-Based Anomaly Detection
The project uses SQL queries to calculate:

- Rolling average
- Rolling standard deviation
- Z-score
- Percentage change
- Seasonal baseline by weekday
- Severity score

No ML model is used.

### 2. Business Threshold Control
Users can change:

- Z-score threshold
- Minimum percentage change
- Maximum alerts per day
- Business weight by metric

### 3. Seasonality Handling
The project compares each day with historical values from the same weekday.

For example:

- Monday signups are compared with previous Mondays
- December spikes are treated differently from random spikes if seasonal behavior exists

### 4. Groq AI Explanation
Groq AI explains:

- What happened
- Why it was flagged
- Whether it needs attention
- Which anomalies should be prioritized

### 5. Streamlit Dashboard
The dashboard displays:

- Metric trends
- Anomaly table
- Top alert recommendations
- AI-generated explanation

---

## Project Structure

```text
anomaly-detection-groq-sql/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── data/
│   └── business_events.csv
├── sql/
│   └── anomaly_detection.sql
├── src/
│   ├── generate_data.py
│   ├── database.py
│   ├── detector.py
│   └── groq_explainer.py
└── output/
    └── business_metrics.db
```

---

## How to Run

### Step 1: Install requirements

```bash
pip install -r requirements.txt
```

### Step 2: Add Groq API key

Create a `.env` file:

```bash
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

### Step 3: Generate sample business data

```bash
python src/generate_data.py
```

### Step 4: Create SQLite database

```bash
python src/database.py
```

### Step 5: Run the dashboard

```bash
streamlit run app.py
```

---

## How the Detection Logic Works

The system calculates a z-score:

```text
z_score = (current_value - baseline_average) / baseline_standard_deviation
```

Example:

```text
If refunds normally average 100 per day,
and today refunds are 180,
the system checks how far 180 is from the normal range.
```

A value becomes an anomaly only if:

```text
absolute z-score >= selected threshold
AND
absolute percentage change >= minimum business change
```

This avoids alerting on tiny changes that are statistically unusual but not useful.

---

## Pressure Test Answers

### How many standard deviations should count as an anomaly?

A 2σ threshold may catch around 5% of normal observations in a normal distribution. That can create many false positives in business dashboards.

This project lets users increase the threshold to 2.5σ or 3σ when the business wants fewer alerts.

### Is December 1 an anomaly if Q4 always spikes?

Not always.

If Q4 normally spikes, then December 1 should be compared against seasonal history, not only the previous few days.

This project uses same-weekday seasonal baselines so recurring patterns are less likely to be flagged incorrectly.

### What if the system flags 1000 anomalies per day?

The project does not alert on all anomalies.

It ranks anomalies using severity score, metric importance, and business impact. Only the highest priority anomalies are shown in the alert section.

---

## Resume Description

**Anomaly Detection with Aggregations — SQL + Groq AI Project**

- Built a SQL-based anomaly detection dashboard to identify unusual spikes and drops in chargebacks, refunds, and signups without using a machine learning model.
- Designed rolling baseline, z-score thresholding, seasonality comparison, and alert prioritization using Python, SQLite, Pandas, and Streamlit.
- Integrated Groq AI to convert technical anomaly results into business-readable explanations and alert recommendations.
