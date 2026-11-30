
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    [data-testid="stMetric"] {
        background: #ffffff;
        padding: 18px 20px;
        border-radius: 14px;
        border: 1px solid #dbeafe;
        box-shadow: 0 2px 8px rgba(30, 64, 175, 0.06);
    }

    [data-testid="stMetricLabel"] p {
        color: #475569;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #1d4ed8;
    }

    [data-testid="stSidebar"] {
        background: #eff6ff;
        border-right: 1px solid #dbeafe;
    }

    [data-testid="stTabs"] button[role="tab"] {
        color: #475569;
        font-weight: 600;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #1d4ed8;
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    h1, h2, h3 {
        color: #172554;
        letter-spacing: -0.02em;
    }

    div.stButton > button, div.stDownloadButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #dbeafe;
        border-radius: 12px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================

st.title("🎓 Student Performance Analyzer")

st.markdown(
    "Academic analytics, attendance monitoring "
    "and individual student insights."
)

st.divider()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚙️ Dashboard Settings")

uploaded_file = st.sidebar.file_uploader(
    "Upload student CSV",
    type=["csv"]
)

attendance_threshold = st.sidebar.slider(
    "Minimum attendance requirement (%)",
    min_value=50,
    max_value=100,
    value=75
)

# ==========================================
# LOAD DATA
# ==========================================

try:
    if uploaded_file is not None:
        students = pd.read_csv(uploaded_file)
    else:
        students = pd.read_csv("students.csv")

except Exception as error:
    st.error(f"Could not load the dataset: {error}")
    st.stop()

subjects = [
    "Maths",
    "Python",
    "DSD",
    "CO",
    "English"
]

required_columns = [
    "Name",
    "USN",
    *subjects,
    "Attendance"
]

missing_columns = [
    col for col in required_columns
    if col not in students.columns
]

if missing_columns:
    st.error(
        "Missing columns in CSV: "
        + ", ".join(missing_columns)
    )
    st.info(
        "Your CSV must contain Name, USN, "
        "all five subject columns and Attendance."
    )
    st.stop()

if students.empty:
    st.warning("The uploaded dataset contains no students.")
    st.stop()

# ==========================================
# DATA VALIDATION
# ==========================================

students["Name"] = students["Name"].astype(str).str.strip()
students["USN"] = students["USN"].astype(str).str.strip()

if students[["Name", "USN"]].eq("").any().any():
    st.error("Student names and USNs cannot be empty.")
    st.stop()

has_term_history = "Term" in students.columns
if has_term_history:
    students["Term"] = students["Term"].astype(str).str.strip()
    if students["Term"].eq("").any():
        st.error("Term values cannot be empty.")
        st.stop()
    if students.duplicated(["USN", "Term"]).any():
        st.error("Each student can have only one row per term. Duplicate USN and Term found.")
        st.stop()
    term_order = students["Term"].drop_duplicates().tolist()
    term_positions = {term: position for position, term in enumerate(term_order)}
    students["_term_order"] = students["Term"].map(term_positions)
    students = students.sort_values(["USN", "_term_order"], kind="stable")
    history = students.copy()
    students = students.groupby("USN", sort=False, as_index=False).tail(1).copy()
    students = students.drop(columns="_term_order")
else:
    if students["USN"].duplicated().any():
        st.error("Duplicate USNs detected. Add a Term column to analyze multiple records per student.")
        st.stop()
    history = students.copy()
    term_order = []

for column in subjects + ["Attendance"]:
    students[column] = pd.to_numeric(
        students[column],
        errors="coerce"
    )
    history[column] = pd.to_numeric(history[column], errors="coerce")

if history[subjects + ["Attendance"]].isna().any().any():
    st.error("Invalid or missing numeric values found in marks or attendance.")
    st.stop()

if not history[subjects].apply(
    lambda col: col.between(0, 100).all()
).all():
    st.error("Subject marks must be between 0 and 100.")
    st.stop()

if not history["Attendance"].between(0, 100).all():
    st.error("Attendance must be between 0 and 100.")
    st.stop()

# ==========================================
# PERFORMANCE CALCULATIONS
# ==========================================

students["Total"] = students[subjects].sum(axis=1)

students["Average"] = (
    students[subjects].mean(axis=1).round(2)
)

students["Result"] = students[subjects].ge(40).all(axis=1)

students["Result"] = students["Result"].map({
    True: "PASS",
    False: "FAIL"
})

students["Rank"] = students["Total"].rank(
    ascending=False,
    method="min"
).astype(int)

students["Attendance Status"] = students["Attendance"].apply(
    lambda value:
        "Eligible" if value >= attendance_threshold
        else "Shortage"
)

# Risk combines low marks, a failing subject, and attendance below the
# configured requirement. The labels are transparent rules, not predictions.
students["At Risk"] = (
    (students["Average"] < 50)
    | (~students[subjects].ge(40).all(axis=1))
    | (students["Attendance"] < attendance_threshold)
)
students["Risk Reasons"] = students.apply(
    lambda row: ", ".join(
        (["average below 50"] if row["Average"] < 50 else [])
        + (["failed subject"] if not row[subjects].ge(40).all() else [])
        + (["low attendance"] if row["Attendance"] < attendance_threshold else [])
    ) or "No current indicators",
    axis=1
)

if has_term_history:
    history["Average"] = history[subjects].mean(axis=1)
    term_subject_means = history.groupby("Term", sort=False)[subjects].mean().reindex(term_order)
    term_class_means = term_subject_means.mean(axis=1)
    trend_slope = (
        float(np.polyfit(np.arange(len(term_class_means)), term_class_means, 1)[0])
        if len(term_class_means) >= 2 else None
    )
else:
    term_subject_means = pd.DataFrame()
    term_class_means = pd.Series(dtype=float)
    trend_slope = None

def make_summary():
    best_subject = students[subjects].mean().idxmax()
    weakest_subject = students[subjects].mean().idxmin()
    risk_count = int(students["At Risk"].sum())
    attendance_corr = students["Attendance"].corr(students["Average"])
    trend_note = "No term history is available, so a real trend cannot be calculated."
    if trend_slope is not None:
        direction = "improving" if trend_slope > 0.1 else "declining" if trend_slope < -0.1 else "stable"
        trend_note = f"Across {len(term_class_means)} terms, the class trend is {direction} ({trend_slope:+.1f} marks per term)."
    return (
        f"The class average is {class_average:.1f}/100 with {pass_percentage:.0f}% passing. "
        f"{best_subject} is the strongest subject ({students[best_subject].mean():.1f}), while "
        f"{weakest_subject} is the area to review ({students[weakest_subject].mean():.1f}). "
        f"{risk_count} of {total_students} students meet at least one at-risk rule. "
        f"Attendance and average marks have a {attendance_corr:+.2f} correlation. "
        f"{trend_note}"
    )

# ==========================================
# CLASS OVERVIEW
# ==========================================

st.subheader("📊 Class Overview")

total_students = len(students)

passed = int((students["Result"] == "PASS").sum())
failed = int((students["Result"] == "FAIL").sum())

pass_percentage = passed / total_students * 100

class_average = students["Average"].mean()

attendance_average = students["Attendance"].mean()

attendance_shortage = int(
    (students["Attendance Status"] == "Shortage").sum()
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Students", total_students)
c2.metric("Passed", passed)
c3.metric("Failed", failed)
c4.metric("Pass Percentage", f"{pass_percentage:.1f}%")

c5, c6, c7 = st.columns(3)

c5.metric("Class Average", f"{class_average:.2f}/100")
c6.metric("Average Attendance", f"{attendance_average:.1f}%")
c7.metric("Attendance Shortage", attendance_shortage)

st.divider()

# ==========================================
# TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Analytics",
    "👤 Student Profiles",
    "📋 Student Records",
    "📥 Reports"
])

# ==========================================
# TAB 1: ANALYTICS
# ==========================================

with tab1:

    st.subheader("Academic Performance Analytics")

    st.info("AI-generated summary (rule-based, using the current dataset)")
    st.write(make_summary())

    st.subheader("📐 Class Statistics")
    stat_left, stat_right = st.columns(2)
    with stat_left:
        st.caption("Subject mean and population variance")
        statistics = pd.DataFrame({
            "Mean": students[subjects].mean(),
            "Variance": students[subjects].var(ddof=0),
        }).round(2)
        st.dataframe(statistics, use_container_width=True)
    with stat_right:
        st.caption("Correlation matrix (marks and attendance)")
        corr_data = students[subjects + ["Attendance"]].corr().round(2)
        st.dataframe(corr_data, use_container_width=True)

    st.subheader("📈 Subject and Class Trends")
    if trend_slope is None:
        st.info("Upload term history to view real trends. Include a Term column and one row per student per term; no synthetic trend is shown.")
    else:
        st.caption("Trends use actual marks from the uploaded Term column. The latest row for each student is used for the overview and risk indicators.")
        trend_left, trend_right = st.columns(2)
        with trend_left:
            trend_long = term_subject_means.rename_axis("Term").reset_index().melt(id_vars="Term", var_name="Subject", value_name="Mean marks")
            st.plotly_chart(px.line(trend_long, x="Term", y="Mean marks", color="Subject", markers=True, title="Subject-wise mean across terms"), use_container_width=True)
        with trend_right:
            trend_frame = term_class_means.rename("Class average").reset_index()
            trend_frame["Linear trend"] = np.polyval(np.polyfit(np.arange(len(trend_frame)), trend_frame["Class average"], 1), np.arange(len(trend_frame)))
            trend_plot = go.Figure()
            trend_plot.add_trace(go.Scatter(x=trend_frame["Term"], y=trend_frame["Class average"], mode="lines+markers", name="Class average"))
            trend_plot.add_trace(go.Scatter(x=trend_frame["Term"], y=trend_frame["Linear trend"], mode="lines", name="Linear trend", line={"dash": "dash"}))
            trend_plot.update_layout(title="Overall class performance trend", yaxis_title="Mean marks", yaxis_range=[0, 100])
            st.plotly_chart(trend_plot, use_container_width=True)

    st.subheader("🚩 At-risk students")
    at_risk = students[students["At Risk"]]
    if at_risk.empty:
        st.success("No students meet the current at-risk rules.")
    else:
        st.error(f"{len(at_risk)} student(s) need attention under the current risk rules.")
        st.dataframe(at_risk[["Name", "USN", "Average", "Attendance", "Risk Reasons"]], use_container_width=True, hide_index=True)

    left, right = st.columns(2)

    # SUBJECT AVERAGES

    subject_average = students[subjects].mean().reset_index()

    subject_average.columns = ["Subject", "Average"]

    with left:

        fig = px.bar(
            subject_average,
            x="Subject",
            y="Average",
            color="Average",
            color_continuous_scale="Blues",
            title="Subject-wise Average Marks",
            text_auto=".1f"
        )

        fig.update_layout(
            yaxis_range=[0, 100],
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    # PASS FAIL DISTRIBUTION

    with right:

        result_counts = (
            students["Result"]
            .value_counts()
            .reset_index()
        )

        result_counts.columns = ["Result", "Count"]

        fig = px.pie(
            result_counts,
            names="Result",
            values="Count",
            hole=0.55,
            title="Pass / Fail Distribution",
            color="Result",
            color_discrete_map={"PASS": "#2563EB", "FAIL": "#DC2626"}
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # TOP STUDENTS

    st.subheader("🏆 Top Performing Students")

    top_students = students.nlargest(10, "Total").sort_values(
        "Total",
        ascending=True
    )

    fig = px.bar(
        top_students,
        x="Total",
        y="Name",
        orientation="h",
        color="Average",
        color_continuous_scale="Viridis",
        title="Student Rankings",
        hover_data=["USN", "Average", "Result"]
    )

    fig.update_layout(
        xaxis_range=[0, 500]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # ATTENDANCE ANALYTICS

    st.subheader("📅 Attendance Analytics")

    left, right = st.columns(2)

    with left:

        attendance_data = students.copy()

        attendance_data["Status"] = attendance_data[
            "Attendance Status"
        ]

        fig = px.bar(
            attendance_data.sort_values("Attendance"),
            x="Name",
            y="Attendance",
            color="Status",
            color_discrete_map={
                "Eligible": "#16A34A",
                "Shortage": "#DC2626"
            },
            title="Student Attendance Percentage",
            hover_data=["USN"]
        )

        fig.add_hline(
            y=attendance_threshold,
            line_dash="dash",
            annotation_text="Minimum requirement"
        )

        fig.update_layout(
            yaxis_range=[0, 100]
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        attendance_counts = students[
            "Attendance Status"
        ].value_counts().reset_index()

        attendance_counts.columns = ["Status", "Students"]

        fig = px.pie(
            attendance_counts,
            names="Status",
            values="Students",
            hole=0.55,
            title="Attendance Eligibility"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ACADEMIC VS ATTENDANCE

    st.subheader("Academic Performance vs Attendance")

    fig = px.scatter(
        students,
        x="Attendance",
        y="Average",
        size="Total",
        color="Result",
        color_discrete_map={"PASS": "#2563EB", "FAIL": "#DC2626"},
        hover_name="Name",
        hover_data=["USN", "Rank"],
        title="Attendance vs Academic Average"
    )

    fig.update_layout(
        xaxis_range=[0, 100],
        yaxis_range=[0, 100]
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# TAB 2: INDIVIDUAL STUDENT PROFILES
# ==========================================

with tab2:

    st.subheader("👤 Individual Student Profile")

    selected_usn = st.selectbox(
        "Select student by USN",
        students["USN"].tolist(),
        format_func=lambda usn: (
            f"{students.loc[students['USN'] == usn, 'Name'].iloc[0]}"
            f" — {usn}"
        )
    )

    student = students[
        students["USN"] == selected_usn
    ].iloc[0]

    st.markdown(
        f"### {student['Name']}"
    )

    st.caption(f"Student USN: {student['USN']}")

    p1, p2, p3, p4 = st.columns(4)

    p1.metric("Total Marks", f"{student['Total']}/500")
    p2.metric("Average", f"{student['Average']}%")
    p3.metric("Class Rank", int(student["Rank"]))
    p4.metric("Attendance", f"{student['Attendance']}%")

    if student["Result"] == "PASS":
        st.success("Academic Result: PASS")
    else:
        st.error("Academic Result: FAIL")

    if student["Attendance"] >= attendance_threshold:
        st.success("Attendance: Eligible")
    else:
        st.warning(
            f"Attendance Shortage: "
            f"{attendance_threshold - student['Attendance']:.1f} "
            "percentage points below the requirement."
        )

    st.divider()

    st.subheader("Subject-wise Performance")

    profile_marks = pd.DataFrame({
        "Subject": subjects,
        "Marks": [student[s] for s in subjects]
    })

    fig = px.bar(
        profile_marks,
        x="Subject",
        y="Marks",
        color="Marks",
        color_continuous_scale="Blues",
        text_auto=True,
        title=f"{student['Name']}'s Subject Performance"
    )

    fig.update_layout(
        yaxis_range=[0, 100],
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Attendance Overview")

    attendance_fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=float(student["Attendance"]),
            number={"suffix": "%"},
            title={"text": "Attendance Percentage"},
            gauge={
                "axis": {"range": [0, 100]},
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "value": attendance_threshold
                }
            }
        )
    )

    st.plotly_chart(
        attendance_fig,
        use_container_width=True
    )

    st.subheader("Complete Student Record")

    st.dataframe(
        student.to_frame("Value"),
        use_container_width=True
    )


# ==========================================
# TAB 3: STUDENT RECORDS
# ==========================================

with tab3:

    st.subheader("📋 Student Database")

    search = st.text_input(
        "Search by student name or USN"
    )

    result_filter = st.selectbox(
        "Academic result",
        ["All", "PASS", "FAIL"]
    )

    attendance_filter = st.selectbox(
        "Attendance status",
        ["All", "Eligible", "Shortage"]
    )

    filtered = students.copy()

    if search:

        mask = (
            filtered["Name"].str.contains(
                search,
                case=False,
                na=False
            )
            |
            filtered["USN"].str.contains(
                search,
                case=False,
                na=False
            )
        )

        filtered = filtered[mask]

    if result_filter != "All":
        filtered = filtered[
            filtered["Result"] == result_filter
        ]

    if attendance_filter != "All":
        filtered = filtered[
            filtered["Attendance Status"] == attendance_filter
        ]

    st.dataframe(
        filtered[
            [
                "Rank",
                "Name",
                "USN",
                "Total",
                "Average",
                "Result",
                "Attendance",
                "Attendance Status"
                , "At Risk", "Risk Reasons"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered)} of {total_students} students."
    )


# ==========================================
# TAB 4: REPORT DOWNLOAD
# ==========================================

with tab4:

    st.subheader("📥 Download Reports")

    st.write(
        "Export the complete academic and attendance report."
    )

    st.subheader("AI-generated class summary")
    st.write(make_summary())

    csv_data = students.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Complete Student Report",
        data=csv_data,
        file_name="student_performance_report.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.write(
        "The report includes marks, averages, ranks, "
        "academic results and attendance status."
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Student Performance Analyzer v3.0 | "
    "Built with Python, Pandas, Streamlit and Plotly"
)
