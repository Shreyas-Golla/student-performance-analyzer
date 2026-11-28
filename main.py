
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. LOAD STUDENT DATA
# ==========================================

students = pd.read_csv("students.csv")

subjects = ["Maths", "Python", "DSD", "CO", "English"]

print("\n====================================")
print("     STUDENT PERFORMANCE ANALYZER")
print("====================================")

# ==========================================
# 2. CALCULATE TOTAL AND AVERAGE
# ==========================================

students["Total"] = students[subjects].sum(axis=1)

students["Average"] = students[subjects].mean(axis=1).round(2)

# ==========================================
# 3. DETERMINE PASS / FAIL
# ==========================================

# A student must score at least 40 in every subject.

students["Result"] = students[subjects].ge(40).all(axis=1)

students["Result"] = students["Result"].map({
    True: "PASS",
    False: "FAIL"
})

# ==========================================
# 4. DISPLAY COMPLETE STUDENT REPORT
# ==========================================

print("\n--- STUDENT PERFORMANCE REPORT ---\n")

print(
    students[
        ["Name", "Total", "Average", "Result"]
    ].to_string(index=False)
)

# ==========================================
# 5. IDENTIFY CLASS TOPPER
# ==========================================

topper = students.loc[students["Average"].idxmax()]

print("\n--- CLASS TOPPER ---")

print("Name:", topper["Name"])
print("Total Marks:", topper["Total"])
print("Average:", topper["Average"])

# ==========================================
# 6. PASS AND FAIL STATISTICS
# ==========================================

passed = students[students["Result"] == "PASS"]
failed = students[students["Result"] == "FAIL"]

print("\n--- CLASS STATISTICS ---")

print("Total Students:", len(students))
print("Passed Students:", len(passed))
print("Failed Students:", len(failed))

pass_percentage = len(passed) / len(students) * 100

print("Pass Percentage:", round(pass_percentage, 2), "%")

# ==========================================
# 7. SUBJECT-WISE AVERAGE
# ==========================================

subject_average = students[subjects].mean().round(2)

print("\n--- SUBJECT-WISE AVERAGES ---")

print(subject_average)

# ==========================================
# 8. RANK STUDENTS
# ==========================================

students["Rank"] = students["Total"].rank(
    ascending=False,
    method="min"
).astype(int)

ranked_students = students.sort_values("Rank")

print("\n--- STUDENT RANKINGS ---\n")

print(
    ranked_students[
        ["Rank", "Name", "Total", "Average"]
    ].to_string(index=False)
)

# ==========================================
# 9. GENERATE GRAPHS
# ==========================================

Path("charts").mkdir(exist_ok=True)

# Graph 1: Subject-wise average marks

plt.figure(figsize=(9, 5))

subject_average.plot(
    kind="bar",
    title="Subject-wise Average Marks",
    xlabel="Subjects",
    ylabel="Average Marks"
)

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("charts/subject_averages.png")
plt.show()

# Graph 2: Student performance

plt.figure(figsize=(10, 5))

ranked_students.plot(
    x="Name",
    y="Average",
    kind="bar",
    legend=False,
    title="Student Performance Comparison"
)

plt.xlabel("Students")
plt.ylabel("Average Marks")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("charts/student_performance.png")
plt.show()

print("\n====================================")
print("       ANALYSIS COMPLETED!")
print("====================================")
