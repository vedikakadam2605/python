"""
Student Record and Academic Management System - Version 3
Modular programming + persistent data (CSV) + exception handling.
"""
import csv
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "students.csv")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
SUBJECTS = ["Maths", "Science", "English", "Computer"]
FIELDS = ["roll_no", "name"] + SUBJECTS + ["attended", "total_classes"]


# ---------- validation helpers ----------
def validate_roll(roll):
    """Return roll number as a positive int or raise ValueError."""
    try:
        roll = int(roll)
    except (TypeError, ValueError):
        raise ValueError("Roll number must be a whole number.")
    if roll <= 0:
        raise ValueError("Roll number must be greater than zero.")
    return roll


def validate_marks(mark):
    """Return mark as float in range 0-100 or raise ValueError."""
    try:
        mark = float(mark)
    except (TypeError, ValueError):
        raise ValueError("Marks must be a number.")
    if not 0 <= mark <= 100:
        raise ValueError("Marks must be between 0 and 100.")
    return mark


# ---------- file handling ----------
def load_data(path=DATA_FILE):
    """Read all student records from the CSV file. Missing file -> empty list."""
    students = []
    try:
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                rec = {"roll_no": int(row["roll_no"]), "name": row["name"]}
                for s in SUBJECTS:
                    rec[s] = float(row[s])
                rec["attended"] = int(row["attended"])
                rec["total_classes"] = int(row["total_classes"])
                students.append(rec)
    except FileNotFoundError:
        print("[INFO] Data file not found. Starting with an empty database.")
    except (KeyError, ValueError):
        print("[ERROR] Data file is corrupted. Starting with an empty database.")
        return []
    return students


def save_data(students, path=DATA_FILE):
    """Write all student records to the CSV file (creates folder/file if needed)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(students)


# ---------- calculations (built-in functions) ----------
def calculate_average(record):
    """Average of all subject marks using sum() and len()."""
    marks = [record[s] for s in SUBJECTS]
    return sum(marks) / len(marks)


def calculate_grade(avg):
    """Convert average marks to a letter grade."""
    if avg >= 90:
        return "A+"
    if avg >= 80:
        return "A"
    if avg >= 70:
        return "B"
    if avg >= 60:
        return "C"
    if avg >= 40:
        return "D"
    return "F"


def calculate_attendance(record):
    """Attendance percentage (0 if no classes held)."""
    if record["total_classes"] == 0:
        return 0.0
    return record["attended"] / record["total_classes"] * 100


# ---------- core operations ----------
def find_student(students, roll):
    """Return the record with the given roll number, or None."""
    for rec in students:
        if rec["roll_no"] == roll:
            return rec
    return None


def add_student(students, roll, name, marks, attended, total_classes):
    """Register a new student. Raises ValueError on invalid/duplicate data."""
    roll = validate_roll(roll)
    if find_student(students, roll):
        raise ValueError(f"Roll number {roll} already exists.")
    if not name or not name.strip():
        raise ValueError("Name cannot be empty.")
    if len(marks) != len(SUBJECTS):
        raise ValueError("Marks for all subjects are required.")
    rec = {"roll_no": roll, "name": name.strip()}
    for subject, m in zip(SUBJECTS, marks):
        rec[subject] = validate_marks(m)
    attended, total_classes = int(attended), int(total_classes)
    if total_classes < 0 or not 0 <= attended <= total_classes:
        raise ValueError("Attendance must satisfy 0 <= attended <= total classes.")
    rec["attended"], rec["total_classes"] = attended, total_classes
    students.append(rec)
    return rec


def search_student(students, roll):
    """Return the student's record or raise LookupError if not found."""
    rec = find_student(students, validate_roll(roll))
    if rec is None:
        raise LookupError(f"No student found with roll number {roll}.")
    return rec


def update_student(students, roll, subject, new_mark):
    """Update one subject mark of an existing student."""
    rec = search_student(students, roll)
    if subject not in SUBJECTS:
        raise ValueError(f"Subject must be one of {SUBJECTS}.")
    rec[subject] = validate_marks(new_mark)
    return rec


def delete_student(students, roll):
    """Remove a student record."""
    rec = search_student(students, roll)
    students.remove(rec)
    return rec


def generate_report(record, write_file=True):
    """Build a report card; optionally save it to reports/report_<roll>.txt."""
    avg = calculate_average(record)
    att = calculate_attendance(record)
    lines = ["=" * 36, "          REPORT CARD", "=" * 36,
             f"Roll No : {record['roll_no']}", f"Name    : {record['name']}", "-" * 36]
    for i, s in enumerate(SUBJECTS, start=1):
        lines.append(f"{i}. {s:<10}: {record[s]:.1f}")
    lines += ["-" * 36,
              f"Total      : {sum(record[s] for s in SUBJECTS):.1f}",
              f"Highest    : {max(record[s] for s in SUBJECTS):.1f}",
              f"Lowest     : {min(record[s] for s in SUBJECTS):.1f}",
              f"Average    : {avg:.2f}",
              f"Grade      : {calculate_grade(avg)}",
              f"Attendance : {att:.1f}%", "=" * 36]
    text = "\n".join(lines)
    if write_file:
        os.makedirs(REPORT_DIR, exist_ok=True)
        with open(os.path.join(REPORT_DIR, f"report_{record['roll_no']}.txt"), "w") as f:
            f.write(text + "\n")
    return text


def class_summary(students):
    """Ranked class list using sorted()/max()/min()/enumerate()."""
    if not students:
        raise LookupError("No records available.")
    ranked = sorted(students, key=calculate_average, reverse=True)
    lines = ["Rank  Roll  Name            Avg    Grade"]
    for rank, rec in enumerate(ranked, start=1):
        avg = calculate_average(rec)
        lines.append(f"{rank:<5} {rec['roll_no']:<5} {rec['name']:<15} {avg:<6.2f} {calculate_grade(avg)}")
    avgs = [calculate_average(r) for r in students]
    lines.append(f"Highest avg: {max(avgs):.2f} | Lowest avg: {min(avgs):.2f} | Students: {len(students)}")
    return "\n".join(lines)


# ---------- user interface ----------
def read_menu_choice():
    choice = input("Enter your choice (1-8): ").strip()
    if choice not in {str(i) for i in range(1, 9)}:
        raise ValueError("Invalid menu choice. Please enter a number from 1 to 8.")
    return int(choice)


def show_menu():
    print("\n===== STUDENT RECORD SYSTEM v3 =====")
    for n, label in enumerate(["Add student", "Search student", "Update marks",
                               "Delete student", "Generate report card",
                               "Class summary", "Save records", "Exit"], start=1):
        print(f"{n}. {label}")


def main():
    students = load_data()
    print(f"Loaded {len(students)} record(s).")
    while True:
        show_menu()
        try:
            choice = read_menu_choice()
            if choice == 1:
                roll = input("Roll no: ")
                name = input("Name: ")
                marks = [input(f"{s} marks: ") for s in SUBJECTS]
                att = input("Classes attended: ")
                tot = input("Total classes: ")
                add_student(students, roll, name, marks, att, tot)
                save_data(students)
                print("Student added and saved.")
            elif choice == 2:
                print(generate_report(search_student(students, input("Roll no: ")), write_file=False))
            elif choice == 3:
                update_student(students, input("Roll no: "), input("Subject: "), input("New marks: "))
                save_data(students)
                print("Record updated and saved.")
            elif choice == 4:
                delete_student(students, input("Roll no: "))
                save_data(students)
                print("Record deleted and saved.")
            elif choice == 5:
                print(generate_report(search_student(students, input("Roll no: "))))
                print("Report saved in reports/ folder.")
            elif choice == 6:
                print(class_summary(students))
            elif choice == 7:
                save_data(students)
                print("Records saved.")
            elif choice == 8:
                save_data(students)
                print("Goodbye!")
                break
        except (ValueError, LookupError) as err:
            print(f"[ERROR] {err}")
        except (EOFError, KeyboardInterrupt):
            print("\nInput interrupted. Saving and exiting.")
            save_data(students)
            break


if __name__ == "__main__":
    main()