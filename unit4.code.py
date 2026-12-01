"""
Student Academic Management System
Object-Oriented Software Development

Features:
- Add, search, update and delete student records
- Manage subjects and marks
- Calculate averages and grades
- Record and report attendance
- Save and load data using CSV files
- Demonstrate encapsulation, inheritance, abstraction and polymorphism
"""

import csv
import os
from abc import ABC, abstractmethod


DATA_DIR = "data"
STUDENTS_FILE = os.path.join(DATA_DIR, "students.csv")
MARKS_FILE = os.path.join(DATA_DIR, "marks.csv")
ATTENDANCE_FILE = os.path.join(DATA_DIR, "attendance.csv")


class Reportable(ABC):
    """Abstract base class for objects that can produce reports."""

    @abstractmethod
    def generate_report(self):
        pass


class Person:
    """Base class demonstrating inheritance."""

    def __init__(self, name):
        self._name = self._validate_name(name)

    @staticmethod
    def _validate_name(name):
        name = str(name).strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        return name

    @property
    def name(self):
        return self._name


class Student(Person, Reportable):
    """Student class with encapsulated student information."""

    def __init__(self, roll_number, name, department):
        super().__init__(name)
        self.__roll_number = str(roll_number).strip()
        self.__department = str(department).strip()
        self.__marks = {}

        if not self.__roll_number:
            raise ValueError("Roll number cannot be empty.")
        if not self.__department:
            raise ValueError("Department cannot be empty.")

    @property
    def roll_number(self):
        return self.__roll_number

    @property
    def department(self):
        return self.__department

    @property
    def marks(self):
        return dict(self.__marks)

    def update_details(self, name=None, department=None):
        if name is not None:
            self._name = self._validate_name(name)
        if department is not None:
            department = str(department).strip()
            if not department:
                raise ValueError("Department cannot be empty.")
            self.__department = department

    def add_or_update_mark(self, subject_code, mark):
        subject_code = str(subject_code).strip().upper()
        mark = float(mark)
        if not subject_code:
            raise ValueError("Subject code cannot be empty.")
        if not 0 <= mark <= 100:
            raise ValueError("Marks must be between 0 and 100.")
        self.__marks[subject_code] = mark

    def calculate_average(self):
        if not self.__marks:
            return None
        return sum(self.__marks.values()) / len(self.__marks)

    def calculate_grade(self):
        average = self.calculate_average()
        if average is None:
            return "Not available"
        if average >= 90:
            return "A+"
        if average >= 80:
            return "A"
        if average >= 70:
            return "B"
        if average >= 60:
            return "C"
        if average >= 50:
            return "D"
        if average >= 40:
            return "E"
        return "F"

    def get_academic_status(self):
        average = self.calculate_average()
        if average is None:
            return "Marks not entered"
        return "Pass" if average >= 40 else "Needs improvement"

    def generate_report(self):
        average = self.calculate_average()
        average_text = f"{average:.2f}" if average is not None else "Not available"
        mark_lines = [
            f"  {code}: {mark:g}/100"
            for code, mark in sorted(self.__marks.items())
        ]
        marks_text = "\n".join(mark_lines) if mark_lines else "  No marks entered"
        return (
            f"Student Report\n"
            f"Roll Number: {self.roll_number}\n"
            f"Name: {self.name}\n"
            f"Department: {self.department}\n"
            f"Marks:\n{marks_text}\n"
            f"Average: {average_text}\n"
            f"Grade: {self.calculate_grade()}\n"
            f"Academic Status: {self.get_academic_status()}"
        )

    def to_row(self):
        return {
            "roll_number": self.roll_number,
            "name": self.name,
            "department": self.department,
        }


class HonorsStudent(Student):
    """Example subclass overriding a method to demonstrate polymorphism."""

    def get_academic_status(self):
        average = self.calculate_average()
        if average is None:
            return "Marks not entered"
        if average >= 75:
            return "Honours eligible"
        return "Regular academic status"


class Subject:
    def __init__(self, code, name, maximum_marks=100):
        self.code = str(code).strip().upper()
        self.name = str(name).strip()
        self.maximum_marks = int(maximum_marks)
        if not self.code or not self.name:
            raise ValueError("Subject code and name are required.")
        if self.maximum_marks <= 0:
            raise ValueError("Maximum marks must be positive.")


class Examination:
    """Handles marks entry and grade-related operations."""

    @staticmethod
    def enter_marks(student, subject, marks):
        marks = float(marks)
        if not 0 <= marks <= subject.maximum_marks:
            raise ValueError(
                f"Marks must be between 0 and {subject.maximum_marks}."
            )
        # Student stores marks on a 100-point scale for consistent averages.
        normalized_marks = marks * 100 / subject.maximum_marks
        student.add_or_update_mark(subject.code, normalized_marks)


class Attendance(Reportable):
    """Stores attendance records for each student."""

    def __init__(self):
        self._records = {}

    def record(self, roll_number, date, status):
        roll_number = str(roll_number).strip()
        date = str(date).strip()
        status = str(status).strip().upper()
        if not roll_number or not date:
            raise ValueError("Roll number and date are required.")
        if status not in ("P", "A"):
            raise ValueError("Attendance status must be P or A.")
        self._records.setdefault(roll_number, {})[date] = status

    def summary(self, roll_number):
        records = self._records.get(str(roll_number), {})
        total = len(records)
        present = sum(1 for status in records.values() if status == "P")
        percentage = (present / total * 100) if total else None
        return total, present, percentage

    def generate_report(self):
        if not self._records:
            return "No attendance records available."
        lines = ["Attendance Report"]
        for roll_number in sorted(self._records):
            total, present, percentage = self.summary(roll_number)
            lines.append(
                f"{roll_number}: Present {present}/{total} "
                f"({percentage:.2f}%)"
            )
        return "\n".join(lines)

    def all_records(self):
        rows = []
        for roll_number, dates in self._records.items():
            for date, status in dates.items():
                rows.append({
                    "roll_number": roll_number,
                    "date": date,
                    "status": status,
                })
        return rows


class AcademicSystem:
    """Main application class coordinating all system operations."""

    def __init__(self):
        self.students = {}
        self.subjects = {}
        self.attendance = Attendance()
        self.load_data()

    def add_student(self, roll_number, name, department, honors=False):
        roll_number = str(roll_number).strip()
        if roll_number in self.students:
            raise ValueError("A student with this roll number already exists.")
        student_class = HonorsStudent if honors else Student
        self.students[roll_number] = student_class(
            roll_number, name, department
        )
        self.save_data()

    def search_student(self, roll_number):
        return self.students.get(str(roll_number).strip())

    def update_student(self, roll_number, name=None, department=None):
        student = self.search_student(roll_number)
        if student is None:
            raise LookupError("Student record not found.")
        student.update_details(name, department)
        self.save_data()

    def delete_student(self, roll_number):
        roll_number = str(roll_number).strip()
        if roll_number not in self.students:
            raise LookupError("Student record not found.")
        del self.students[roll_number]
        self.attendance._records.pop(roll_number, None)
        self.save_data()

    def add_subject(self, code, name, maximum_marks=100):
        subject = Subject(code, name, maximum_marks)
        self.subjects[subject.code] = subject

    def enter_marks(self, roll_number, subject_code, marks):
        student = self.search_student(roll_number)
        if student is None:
            raise LookupError("Student record not found.")
        subject = self.subjects.get(str(subject_code).strip().upper())
        if subject is None:
            raise LookupError("Subject not found. Add the subject first.")
        Examination.enter_marks(student, subject, marks)
        self.save_data()

    def record_attendance(self, roll_number, date, status):
        if self.search_student(roll_number) is None:
            raise LookupError("Student record not found.")
        self.attendance.record(roll_number, date, status)
        self.save_data()

    def save_data(self):
        os.makedirs(DATA_DIR, exist_ok=True)

        with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as file:
            fields = ["roll_number", "name", "department", "student_type"]
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for student in self.students.values():
                row = student.to_row()
                row["student_type"] = (
                    "honors" if isinstance(student, HonorsStudent) else "regular"
                )
                writer.writerow(row)

        with open(MARKS_FILE, "w", newline="", encoding="utf-8") as file:
            fields = ["roll_number", "subject_code", "marks"]
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for student in self.students.values():
                for code, mark in student.marks.items():
                    writer.writerow({
                        "roll_number": student.roll_number,
                        "subject_code": code,
                        "marks": mark,
                    })

        with open(ATTENDANCE_FILE, "w", newline="", encoding="utf-8") as file:
            fields = ["roll_number", "date", "status"]
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.attendance.all_records())

    def load_data(self):
        os.makedirs(DATA_DIR, exist_ok=True)

        if os.path.exists(STUDENTS_FILE):
            with open(STUDENTS_FILE, newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    student_class = (
                        HonorsStudent
                        if row.get("student_type") == "honors"
                        else Student
                    )
                    student = student_class(
                        row["roll_number"], row["name"], row["department"]
                    )
                    self.students[student.roll_number] = student

        if os.path.exists(MARKS_FILE):
            with open(MARKS_FILE, newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    student = self.search_student(row["roll_number"])
                    if student:
                        student.add_or_update_mark(
                            row["subject_code"], float(row["marks"])
                        )

        if os.path.exists(ATTENDANCE_FILE):
            with open(ATTENDANCE_FILE, newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    if self.search_student(row["roll_number"]):
                        self.attendance.record(
                            row["roll_number"], row["date"], row["status"]
                        )


def read_required(prompt):
    value = input(prompt).strip()
    if not value:
        raise ValueError("This field cannot be empty.")
    return value


def main():
    system = AcademicSystem()

    # Example subject setup. Add more subjects through this list if required.
    if not system.subjects:
        system.add_subject("PY101", "Python Programming")
        system.add_subject("MA101", "Mathematics")
        system.add_subject("PH101", "Physics")

    menu = """
===== STUDENT ACADEMIC MANAGEMENT SYSTEM =====
1. Add student
2. Search student
3. Update student
4. Delete student
5. Enter or update marks
6. Display student academic report
7. Record attendance
8. Display attendance report
9. List all students
0. Exit
"""

    while True:
        print(menu)
        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                roll = read_required("Roll number: ")
                name = read_required("Student name: ")
                department = read_required("Department: ")
                honors = input("Honours student? (y/n): ").strip().lower() == "y"
                system.add_student(roll, name, department, honors)
                print("Student added successfully.")

            elif choice == "2":
                roll = read_required("Enter roll number: ")
                student = system.search_student(roll)
                if student:
                    print(student.generate_report())
                else:
                    print("Student record not found.")

            elif choice == "3":
                roll = read_required("Enter roll number: ")
                name = input("New name (press Enter to keep unchanged): ").strip()
                department = input(
                    "New department (press Enter to keep unchanged): "
                ).strip()
                system.update_student(
                    roll, name or None, department or None
                )
                print("Student record updated.")

            elif choice == "4":
                roll = read_required("Enter roll number: ")
                system.delete_student(roll)
                print("Student record deleted.")

            elif choice == "5":
                roll = read_required("Student roll number: ")
                print("Available subjects:")
                for subject in system.subjects.values():
                    print(f"{subject.code} - {subject.name}")
                code = read_required("Subject code: ")
                marks = float(input("Marks obtained: "))
                system.enter_marks(roll, code, marks)
                print("Marks saved successfully.")

            elif choice == "6":
                roll = read_required("Enter roll number: ")
                student = system.search_student(roll)
                if student:
                    print(student.generate_report())
                else:
                    print("Student record not found.")

            elif choice == "7":
                roll = read_required("Student roll number: ")
                date = read_required("Date (YYYY-MM-DD): ")
                status = read_required("Status (P=Present, A=Absent): ")
                system.record_attendance(roll, date, status)
                print("Attendance recorded.")

            elif choice == "8":
                print(system.attendance.generate_report())

            elif choice == "9":
                if not system.students:
                    print("No student records available.")
                else:
                    print("\nStudent List")
                    for student in system.students.values():
                        print(
                            f"{student.roll_number} | {student.name} | "
                            f"{student.department}"
                        )

            elif choice == "0":
                system.save_data()
                print("Data saved. Thank you for using the system.")
                break

            else:
                print("Invalid choice. Please select an option from 0 to 9.")

        except (ValueError, LookupError, OSError, csv.Error) as error:
            print(f"Error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nProgram interrupted. Saving data...")
            system.save_data()
            break


if __name__ == "__main__":
    main()