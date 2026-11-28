
import streamlit as st
import pandas as pd

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Performance Analyzer")
st.caption("Academic Performance Monitoring Dashboard")

# ==========================================
# DATA LOADING
# ==========================================

st.sidebar.header("Data Management")

uploaded_file = st.sidebar.file_uploader(
    "Upload Student CSV",
    type=["csv"]
)

if uploaded_file is not None:
    students = pd.read_csv(uploaded_file)
else:
    students = pd.read_csv("students.csv")

subjects = ["Maths", "Python", "DSD", "CO", "English"]

required_columns = ["Name", "USN"] + subjects

if not all(col in students.columns for col in required_columns):
    st.error("CSV is missing one or more required columns.")
    st.stop()

# Convert marks into numeric values
for subject in subjects:
    students[subject] = pd.to_numeric(
        students[subject], errors="coerce"
    )

if students[subjects].isna().any().any():
    st.error("Some subject marks are missing or invalid.")
    st.stop()

if not students[subjects].apply(
    lambda col: col.between(0, 100).all()
).all():
    st.error("Marks must be between 0 and 100.")
    st.stop()

# ==========================================
# PERFORMANCE CALCULATIONS
# ==========================================

students["Total"] = students[subjects].sum(axis=1)

students["Average"] = students[subjects].mean(axis=1).round(2)

students["Result"] = students[subjects].ge(40).all(axis=1)

students["Result"] = students["Result"].map({
    True: "PASS",
    False: "FAIL"
})

students["Rank"] = students["Total"].rank(
    ascending=False,
    method="min"
).astype(int)

# ==========================================
# DASHBOARD METRICS
# ==========================================

total_students = len(students)

passed = (students["Result"] == "PASS").sum()
failed = (students["Result"] == "FAIL").sum()

pass_percentage = (
    passed / total_students * 100
    if total_students > 0 else 0
)

class_average = students["Average"].mean()

st.subheader("📊 Class Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Students", total_students)
col2.metric("Passed", int(passed))
col3.metric("Failed", int(failed))
col4.metric("Pass Percentage", f"{pass_percentage:.1f}%")

st.metric("Class Average", f"{class_average:.2f}/100")

st.divider()

# ==========================================
# STUDENT SEARCH AND FILTER
# ==========================================

st.subheader("🔍 Student Records")

search = st.text_input(
    "Search by student name or USN"
)

status_filter = st.selectbox(
    "Filter by result",
    ["All", "PASS", "FAIL"]
)

filtered = students.copy()

if search:
    mask = (
        filtered["Name"].astype(str).str.contains(
            search, case=False, na=False
        )
        |
        filtered["USN"].astype(str).str.contains(
            search, case=False, na=False
        )
    )

    filtered = filtered[mask]

if status_filter != "All":
    filtered = filtered[
        filtered["Result"] == status_filter
    ]

st.dataframe(
    filtered[
        ["Rank", "Name", "USN", "Total", "Average", "Result"]
    ],
    use_container_width=True,
    hide_index=True
)

# ==========================================
# INDIVIDUAL STUDENT DETAILS
# ==========================================

st.divider()
st.subheader("👤 Individual Student Analysis")

student_names = students["Name"].astype(str).tolist()

selected_student = st.selectbox(
    "Select a student",
    student_names
)

student = students[
    students["Name"].astype(str) == selected_student
].iloc[0]

a, b, c = st.columns(3)

a.metric("Total Marks", int(student["Total"]))
b.metric("Average Marks", student["Average"])
c.metric("Class Rank", int(student["Rank"]))

st.write("### Subject-wise Marks")

student_marks = student[subjects]

st.bar_chart(student_marks)

# ==========================================
# CLASS PERFORMANCE ANALYSIS
# ==========================================

st.divider()
st.subheader("📈 Class Performance Analysis")

left, right = st.columns(2)

with left:
    st.write("**Subject-wise Class Average**")

    subject_average = students[subjects].mean()

    st.bar_chart(subject_average)

with right:
    st.write("**Student Average Comparison**")

    chart_data = students.set_index("Name")["Average"]

    st.bar_chart(chart_data)

# ==========================================
# PASS / FAIL DISTRIBUTION
# ==========================================

st.divider()
st.subheader("📋 Result Distribution")

result_counts = students["Result"].value_counts()

st.bar_chart(result_counts)

# ==========================================
# TOPPER
# ==========================================

st.divider()
st.subheader("🏆 Class Topper")

topper = students.loc[students["Total"].idxmax()]

st.success(
    f"Congratulations {topper['Name']}! "
    f"Total: {topper['Total']}/500 | "
    f"Average: {topper['Average']}%"
)

# ==========================================
# DOWNLOAD ANALYSIS
# ==========================================

st.divider()
st.subheader("📥 Export Results")

csv_data = students.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Complete Student Report",
    data=csv_data,
    file_name="student_performance_report.csv",
    mime="text/csv"
)

st.caption(
    "Student Performance Analyzer | Built with Python, "
    "Pandas and Streamlit"
)
