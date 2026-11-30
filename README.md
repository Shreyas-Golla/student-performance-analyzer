
# Student Performance Analyzer

A Streamlit dashboard that analyzes student marks and attendance, highlights students who may need support, and creates a readable class summary.

## Features

- Calculate total and average marks.
- Identify class topper.
- Detect pass and fail students.
- Calculate subject-wise averages.
- Rank students.
- Generate performance visualization charts.
- Show subject means, population variances, and correlations between subjects and attendance.
- Flag at-risk students using visible rules: average below 50, any subject below 40, or attendance below the configured threshold.
- Display subject-wise and overall linear trend charts. Since the sample CSV has no term history, the trend is explicitly labelled illustrative and generated from current marks.
- Generate a rule-based, AI-style narrative summary from the loaded dataset; no external AI service is required.

## Technologies Used

- Python
- Pandas
- Matplotlib
- Git and GitHub

## Project Structure

student-performance-analyzer/
- main.py
- students.csv
- requirements.txt
- charts/

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Dashboard

```bash
streamlit run app.py
```

The dashboard uses `students.csv` by default. Upload a replacement CSV with `Name`, `USN`, the five subject columns (`Maths`, `Python`, `DSD`, `CO`, `English`) and `Attendance` to analyze another class.

The command-line report and chart generator is also available with `python main.py`.

## Visualizations

The dashboard displays subject averages, student rankings, attendance, correlation and trend charts, and risk indicators.

## Author

Shreyas Golla
