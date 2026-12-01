"""
Student Record and Academic Management System
Academic Performance Analytics Dashboard

Course: Python
Libraries: pandas, numpy, matplotlib, seaborn

Run:
    pip install pandas numpy matplotlib seaborn
    python student_academic_analytics.py

Optional input:
    Place a CSV file named students.csv in the same folder.
    Required columns:
    Student_ID, Name, Department, Semester, Subject, Marks, Attendance

If students.csv is not found, a small sample dataset is created automatically.
Charts, cleaned data, and a text summary are saved in the output folder.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "students.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

REQUIRED_COLUMNS = [
    "Student_ID", "Name", "Department", "Semester",
    "Subject", "Marks", "Attendance"
]


def create_sample_dataset():
    """Create sample academic records when no input CSV is available."""
    data = [
        [101, "Aarav", "AI & DS", 1, "Python", 88, 92],
        [102, "Diya", "AI & DS", 1, "Python", 76, 85],
        [103, "Ishaan", "Computer", 1, "Python", 91, 96],
        [104, "Meera", "AI & DS", 1, "Python", 64, 78],
        [105, "Kabir", "Computer", 1, "Python", 72, 81],
        [106, "Anaya", "AI & DS", 2, "Mathematics", 84, 90],
        [107, "Vivaan", "Computer", 2, "Mathematics", 69, 74],
        [108, "Sara", "AI & DS", 2, "Mathematics", 95, 98],
        [109, "Reyansh", "Computer", 2, "Mathematics", 58, 68],
        [110, "Myra", "AI & DS", 2, "Mathematics", 81, 88],
        [111, "Arjun", "AI & DS", 1, "Physics", 73, 83],
        [112, "Kiara", "Computer", 1, "Physics", 87, 94],
    ]
    df = pd.DataFrame(data, columns=REQUIRED_COLUMNS)
    df.to_csv(DATA_FILE, index=False)
    print(f"Sample dataset created: {DATA_FILE.name}")
    return df


def load_dataset():
    """Read CSV data or create sample records."""
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE)
        print(f"Loaded dataset: {DATA_FILE.name}")
    else:
        df = create_sample_dataset()

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError("CSV is missing required columns: " + ", ".join(missing_columns))
    return df


def clean_dataset(df):
    """Clean records, handle missing values, and validate numeric ranges."""
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()
    cleaned["Name"] = cleaned["Name"].fillna("Unknown").astype(str).str.strip()
    cleaned["Department"] = cleaned["Department"].fillna("Not specified")
    cleaned["Subject"] = cleaned["Subject"].fillna("Not specified")

    for column in ["Marks", "Attendance", "Semester"]:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned["Marks"] = cleaned["Marks"].fillna(cleaned["Marks"].median())
    cleaned["Attendance"] = cleaned["Attendance"].fillna(cleaned["Attendance"].median())
    cleaned["Semester"] = cleaned["Semester"].fillna(1).astype(int)

    cleaned["Marks"] = cleaned["Marks"].clip(0, 100)
    cleaned["Attendance"] = cleaned["Attendance"].clip(0, 100)
    cleaned["Student_ID"] = cleaned["Student_ID"].fillna(0).astype(int)

    cleaned["Grade"] = cleaned["Marks"].apply(assign_grade)
    cleaned["Academic_Status"] = np.where(
        (cleaned["Marks"] < 40) | (cleaned["Attendance"] < 75),
        "Needs Support", "Satisfactory"
    )
    cleaned.to_csv(OUTPUT_DIR / "cleaned_students.csv", index=False)
    return cleaned


def assign_grade(marks):
    """Assign a grade based on marks out of 100."""
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 40:
        return "D"
    return "F"


def calculate_statistics(df):
    """Calculate descriptive statistics using NumPy."""
    marks = df["Marks"].to_numpy(dtype=float)
    attendance = df["Attendance"].to_numpy(dtype=float)
    return {
        "total_students": int(df["Student_ID"].nunique()),
        "average_marks": float(np.mean(marks)),
        "median_marks": float(np.median(marks)),
        "highest_marks": float(np.max(marks)),
        "lowest_marks": float(np.min(marks)),
        "marks_std_dev": float(np.std(marks)),
        "average_attendance": float(np.mean(attendance)),
    }


def perform_analysis(df):
    """Create subject, grade, semester, and student-level summaries."""
    subject_avg = df.groupby("Subject")["Marks"].mean().sort_values(ascending=False)
    grade_counts = df["Grade"].value_counts().sort_index()
    semester_avg = df.groupby("Semester")["Marks"].mean().sort_index()
    student_avg = (
        df.groupby(["Student_ID", "Name"], as_index=False)
        .agg(Average_Marks=("Marks", "mean"),
             Average_Attendance=("Attendance", "mean"))
        .sort_values("Average_Marks", ascending=False)
    )
    support_students = df[df["Academic_Status"] == "Needs Support"][
        ["Student_ID", "Name", "Marks", "Attendance", "Academic_Status"]
    ]
    return subject_avg, grade_counts, semester_avg, student_avg, support_students


def create_visualizations(df, subject_avg, grade_counts, semester_avg):
    """Generate required charts with Matplotlib and Seaborn."""
    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(8, 5))
    sns.barplot(x=subject_avg.index, y=subject_avg.values)
    plt.title("Average Marks by Subject")
    plt.xlabel("Subject")
    plt.ylabel("Average Marks")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "subject_performance.png", dpi=150)
    plt.close()

    plt.figure(figsize=(7, 5))
    plt.pie(grade_counts.values, labels=grade_counts.index, autopct="%1.1f%%",
            startangle=90)
    plt.title("Grade Distribution")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "grade_distribution.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.histplot(df["Marks"], bins=8, kde=True)
    plt.title("Distribution of Student Marks")
    plt.xlabel("Marks")
    plt.ylabel("Number of Records")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "marks_histogram.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.barplot(x=semester_avg.index.astype(str), y=semester_avg.values)
    plt.title("Average Marks by Semester")
    plt.xlabel("Semester")
    plt.ylabel("Average Marks")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "semester_performance.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.scatterplot(data=df, x="Attendance", y="Marks", hue="Grade", s=90)
    plt.title("Attendance vs Marks")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "attendance_vs_marks.png", dpi=150)
    plt.close()


def save_summary(stats, subject_avg, grade_counts, student_avg, support_students):
    """Save a concise academic analytics report."""
    lines = [
        "ACADEMIC PERFORMANCE ANALYTICS SUMMARY",
        "=" * 42,
        f"Total students: {stats['total_students']}",
        f"Average marks: {stats['average_marks']:.2f}",
        f"Median marks: {stats['median_marks']:.2f}",
        f"Highest marks: {stats['highest_marks']:.2f}",
        f"Lowest marks: {stats['lowest_marks']:.2f}",
        f"Standard deviation: {stats['marks_std_dev']:.2f}",
        f"Average attendance: {stats['average_attendance']:.2f}%",
        "",
        "Subject-wise average marks:",
        subject_avg.to_string(),
        "",
        "Grade distribution:",
        grade_counts.to_string(),
        "",
        "Top students:",
        student_avg.head(5).to_string(index=False),
        "",
        "Students requiring academic support:",
        support_students.to_string(index=False) if not support_students.empty else "None",
        "",
        "Charts and cleaned dataset are available in the output folder."
    ]
    (OUTPUT_DIR / "academic_summary.txt").write_text("\n".join(lines), encoding="utf-8")


def display_dashboard(stats, subject_avg, grade_counts, student_avg, support_students):
    """Display a text-based dashboard in the terminal."""
    print("\n" + "=" * 54)
    print("       ACADEMIC PERFORMANCE ANALYTICS DASHBOARD")
    print("=" * 54)
    print(f"Total students       : {stats['total_students']}")
    print(f"Average marks        : {stats['average_marks']:.2f}")
    print(f"Highest marks        : {stats['highest_marks']:.2f}")
    print(f"Average attendance   : {stats['average_attendance']:.2f}%")
    print("\nSubject-wise averages:\n", subject_avg.round(2))
    print("\nGrade distribution:\n", grade_counts)
    print("\nTop 5 students:\n", student_avg.head(5).to_string(index=False))
    print("\nStudents needing support:")
    print(support_students.to_string(index=False) if not support_students.empty else "None")
    print("=" * 54)


def main():
    raw_data = load_dataset()
    data = clean_dataset(raw_data)
    stats = calculate_statistics(data)
    subject_avg, grade_counts, semester_avg, student_avg, support_students = perform_analysis(data)
    create_visualizations(data, subject_avg, grade_counts, semester_avg)
    save_summary(stats, subject_avg, grade_counts, student_avg, support_students)
    display_dashboard(stats, subject_avg, grade_counts, student_avg, support_students)
    print(f"\nCompleted. Check the '{OUTPUT_DIR.name}' folder for output files.")


if __name__ == "__main__":
    main()