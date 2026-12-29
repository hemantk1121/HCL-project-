"""
Student Performance and Attendance Dashboard
Python Data Cleaning, Analysis, and Visualization Script

Uses only beginner-friendly Pandas, NumPy, and Matplotlib.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# Define project paths relative to this script
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def assign_grade_and_result(row):
    """Assign Grade and Result based on Exam_Status and Percentage."""
    if str(row["Exam_Status"]).strip().lower() == "absent":
        return pd.Series(["AB", "Absent"])

    pct = row["Percentage"]
    if pct >= 90:
        return pd.Series(["A+", "Pass"])
    if pct >= 80:
        return pd.Series(["A", "Pass"])
    if pct >= 70:
        return pd.Series(["B", "Pass"])
    if pct >= 60:
        return pd.Series(["C", "Pass"])
    if pct >= 50:
        return pd.Series(["D", "Pass"])
    return pd.Series(["F", "Fail"])


def clean_and_analyze():
    """Load raw CSVs, clean data, compute metrics, and save outputs."""
    # 1. Load raw CSV files
    marks_df = pd.read_csv(DATA_DIR / "raw_marks.csv")
    att_df = pd.read_csv(DATA_DIR / "raw_attendance.csv")

    print("=== 1. RAW DATASET SUMMARY ===")
    print(f"Raw Marks Shape      : {marks_df.shape}")
    print(f"Raw Attendance Shape : {att_df.shape}")
    print("\nMissing values in raw_marks.csv:")
    print(marks_df.isnull().sum())
    print("\nMissing values in raw_attendance.csv:")
    print(att_df.isnull().sum())
    print(f"\nDuplicate rows in raw_marks.csv      : {marks_df.duplicated(subset=['Student_ID']).sum()}")
    print(f"Duplicate rows in raw_attendance.csv : {att_df.duplicated(subset=['Student_ID']).sum()}")

    # 2. Remove duplicates
    marks_df = marks_df.drop_duplicates(subset=["Student_ID"], keep="first").copy()
    att_df = att_df.drop_duplicates(subset=["Student_ID"], keep="first").copy()

    # 3. Clean missing values using median of present students
    present_mask = marks_df["Exam_Status"].str.strip().str.lower() == "present"
    internal_median = int(round(marks_df.loc[present_mask, "Internal_Marks"].median()))
    external_median = int(round(marks_df.loc[present_mask, "External_Marks"].median()))
    attendance_median = int(round(att_df["Attendance"].median()))

    marks_df["Internal_Marks"] = marks_df["Internal_Marks"].fillna(internal_median).astype(int)
    marks_df["External_Marks"] = marks_df["External_Marks"].fillna(external_median).astype(int)
    att_df["Attendance"] = att_df["Attendance"].fillna(attendance_median).astype(int)
    att_df["Classes_Attended"] = att_df["Classes_Attended"].fillna(att_df["Attendance"]).astype(int)
    att_df["Total_Classes"] = att_df["Total_Classes"].astype(int)

    # 4. Merge marks and attendance datasets on Student_ID
    df = pd.merge(marks_df, att_df, on="Student_ID", how="inner")

    # 5. Calculate Total_Marks and Percentage using NumPy
    df["Total_Marks"] = df["Internal_Marks"] + df["External_Marks"]
    df["Percentage"] = np.round((df["Total_Marks"] / 100.0) * 100.0, 2)

    # 6. Assign Grade, Result, Attendance_Status, and Rank
    df[["Grade", "Result"]] = df.apply(assign_grade_and_result, axis=1)
    df["Attendance_Status"] = np.where(df["Attendance"] < 75, "Low Attendance", "Eligible")
    df["Rank"] = df["Total_Marks"].rank(method="min", ascending=False).astype(int)

    # Sort neatly by Student_ID for storage
    df = df.sort_values("Student_ID").reset_index(drop=True)

    # Save cleaned dataset
    cleaned_path = DATA_DIR / "cleaned_student_data.csv"
    df.to_csv(cleaned_path, index=False)
    print(f"\nSaved cleaned dataset to: {cleaned_path} ({len(df)} students)")

    # 7. Display key analytical outputs
    total_students = len(df)
    avg_marks = round(float(np.mean(df["Total_Marks"])), 2)
    pass_count = int((df["Result"] == "Pass").sum())
    pass_pct = round((pass_count / total_students) * 100, 2)
    avg_attendance = round(float(np.mean(df["Attendance"])), 2)
    topper_count = int((df["Percentage"] >= 90).sum())
    low_att_count = int((df["Attendance"] < 75).sum())
    absent_count = int((df["Exam_Status"] == "Absent").sum())

    print("\n=== 2. OVERALL KPI SUMMARY ===")
    print(f"Total Students         : {total_students}")
    print(f"Average Marks          : {avg_marks}")
    print(f"Pass Percentage        : {pass_pct}% ({pass_count}/{total_students})")
    print(f"Average Attendance     : {avg_attendance}%")
    print(f"Number of Toppers (A+) : {topper_count}")
    print(f"Low Attendance (<75%)  : {low_att_count}")
    print(f"Absent Students        : {absent_count}")

    # Save KPI summary CSV
    summary_df = pd.DataFrame({
        "Metric": [
            "Total Students",
            "Average Marks",
            "Pass Percentage",
            "Average Attendance",
            "Number of Toppers",
            "Low Attendance Students",
            "Absent Students",
        ],
        "Value": [
            total_students,
            avg_marks,
            pass_pct,
            avg_attendance,
            topper_count,
            low_att_count,
            absent_count,
        ],
    })
    summary_df.to_csv(OUTPUT_DIR / "summary_metrics.csv", index=False)

    print("\n=== 3. TOP 10 STUDENTS (WITH TIED RANKS) ===")
    top10 = df.sort_values(by=["Total_Marks", "Student_ID"], ascending=[False, True]).head(10)
    print(top10[["Rank", "Student_ID", "Student_Name", "Department", "Subject", "Total_Marks", "Grade"]].to_string(index=False))

    print("\n=== 4. LOW ATTENDANCE STUDENTS (< 75%) ===")
    low_att = df[df["Attendance"] < 75].sort_values("Attendance")
    print(low_att[["Student_ID", "Student_Name", "Department", "Attendance", "Total_Marks", "Result"]].to_string(index=False))

    print("\n=== 5. ABSENT STUDENTS ===")
    absent_df = df[df["Exam_Status"] == "Absent"]
    print(absent_df[["Student_ID", "Student_Name", "Department", "Subject", "Internal_Marks", "External_Marks", "Grade", "Result"]].to_string(index=False))

    print("\n=== 6. SUBJECT-WISE AVERAGE MARKS ===")
    subj_avg = (
        df.groupby("Subject", as_index=False)
        .agg(
            Students=("Student_ID", "count"),
            Avg_Marks=("Total_Marks", "mean"),
            Avg_Attendance=("Attendance", "mean"),
        )
        .sort_values("Avg_Marks", ascending=False)
    )
    subj_avg["Avg_Marks"] = subj_avg["Avg_Marks"].round(2)
    subj_avg["Avg_Attendance"] = subj_avg["Avg_Attendance"].round(2)
    print(subj_avg.to_string(index=False))

    # 8. Generate 4 clean Matplotlib charts (White & Green Theme)
    generate_charts(df, top10, subj_avg)


def generate_charts(df, top10, subj_avg):
    """Create 4 clear, presentation-ready Matplotlib charts in outputs/."""
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["axes.facecolor"] = "white"

    # Chart 1: Grade Distribution
    grade_order = ["A+", "A", "B", "C", "D", "F", "AB"]
    grade_counts = df["Grade"].value_counts().reindex(grade_order, fill_value=0)
    colors_grade = ["#1B5E20", "#2E7D32", "#43A047", "#66BB6A", "#A5D6A7", "#E57373", "#9E9E9E"]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(grade_counts.index, grade_counts.values, color=colors_grade, edgecolor="#1B5E20")
    ax.set_title("Grade Distribution of Students", fontsize=14, fontweight="bold", color="#1B5E20")
    ax.set_xlabel("Grade", fontsize=11)
    ax.set_ylabel("Number of Students", fontsize=11)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 0.2, str(int(height)), ha="center", va="bottom", fontsize=10)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "grade_distribution.png", dpi=150)
    plt.close()

    # Chart 2: Subject-wise Average Marks
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(subj_avg["Subject"], subj_avg["Avg_Marks"], color="#2E7D32", edgecolor="#1B5E20", width=0.55)
    ax.set_title("Subject-wise Average Marks", fontsize=14, fontweight="bold", color="#1B5E20")
    ax.set_xlabel("Subject", fontsize=11)
    ax.set_ylabel("Average Total Marks (out of 100)", fontsize=11)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.xticks(rotation=15, ha="right")
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 1.2, f"{height:.1f}", ha="center", va="bottom", fontsize=10)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "subject_wise_average.png", dpi=150)
    plt.close()

    # Chart 3: Top 10 Students
    top10_sorted = top10.sort_values(by=["Total_Marks", "Student_ID"], ascending=[True, False])
    labels = [f"{name} (#{rank})" for name, rank in zip(top10_sorted["Student_Name"], top10_sorted["Rank"])]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.barh(labels, top10_sorted["Total_Marks"], color="#43A047", edgecolor="#1B5E20")
    ax.set_title("Top 10 Performing Students", fontsize=14, fontweight="bold", color="#1B5E20")
    ax.set_xlabel("Total Marks (out of 100)", fontsize=11)
    ax.set_xlim(0, 105)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.8, bar.get_y() + bar.get_height() / 2, f"{int(width)}", va="center", fontsize=10)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "top_10_students.png", dpi=150)
    plt.close()

    # Chart 4: Attendance Distribution
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bins = [50, 60, 70, 75, 80, 90, 100]
    counts, edges, patches = ax.hist(df["Attendance"], bins=bins, color="#66BB6A", edgecolor="#1B5E20")
    for patch, left_edge in zip(patches, edges[:-1]):
        if left_edge < 75:
            patch.set_facecolor("#EF9A9A")
    ax.axvline(75, color="#B71C1C", linestyle="--", linewidth=2, label="75% Eligibility Threshold")
    ax.set_title("Student Attendance Distribution", fontsize=14, fontweight="bold", color="#1B5E20")
    ax.set_xlabel("Attendance (%)", fontsize=11)
    ax.set_ylabel("Number of Students", fontsize=11)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "attendance_distribution.png", dpi=150)
    plt.close()

    print(f"\nGenerated 4 charts in: {OUTPUT_DIR}")


if __name__ == "__main__":
    clean_and_analyze()
