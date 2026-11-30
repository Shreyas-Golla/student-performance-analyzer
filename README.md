
# Student Performance Analyzer

A Streamlit dashboard that analyzes student marks and attendance, highlights students who may need support, and creates a readable class summary.

The dashboard uses a light theme with blue accents for navigation and passing results, and red accents for failures and at-risk alerts.

## Features

- Calculate total and average marks.
- Identify class topper.
- Detect pass and fail students.
- Calculate subject-wise averages.
- Rank students.
- Generate performance visualization charts.
- Show subject means, population variances, and correlations between subjects and attendance.
- Flag at-risk students using the configurable average cutoff, optional failed-subject rule (below 40), and attendance threshold.
- Let instructors adjust the at-risk average cutoff and choose whether a failed subject flags a student.
- Filter analytics by selected students and subjects. Add an optional `Group` column to compare cohorts.
- Summarize strongest and lowest subjects, configured risk counts, class trend, and students with declining term averages.
- Export a formatted PDF report with class metrics, subject chart and statistics, trend chart when available, risk rules, and flagged students.
- Display subject-wise and overall linear trend charts from actual term history when a `Term` column is supplied. The sample CSV remains a single snapshot, so the dashboard asks for term history instead of inventing earlier results.
- Generate a rule-based, AI-style narrative summary from the loaded dataset; no external AI service is required.

## Technologies Used

- Python
- Pandas
- Matplotlib
- Git and GitHub

## Project Structure

student-performance-analyzer/
- main.py
- app.py
- pdf_report.py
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

The dashboard uses `students.csv` by default. Upload a replacement CSV with `Name`, `USN`, the five subject columns (`Maths`, `Python`, `DSD`, `CO`, `English`) and `Attendance` to analyze another class. Add an optional `Group` column to filter cohorts. To show real trends, add a `Term` column and provide one row per student per term, ordered oldest to newest. The dashboard uses each student's latest row for the current overview and risk indicators.

Example term-history CSV:

```csv
Name,USN,Term,Maths,Python,DSD,CO,English,Attendance
Rahul,101,2025 Term 1,72,76,70,74,78,86
Ananya,102,2025 Term 1,83,88,82,85,87,93
Rahul,101,2025 Term 2,79,81,75,80,82,90
Ananya,102,2025 Term 2,88,91,86,89,90,95
```

Each `USN` and `Term` pair must be unique. Term order follows its first appearance in the CSV, so keep rows in chronological order.

The command-line report and chart generator is also available with `python main.py`.

## Visualizations

The dashboard displays subject averages, student rankings, attendance, correlation and trend charts, and risk indicators.

## Author

Shreyas Golla
