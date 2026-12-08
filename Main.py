import json
from abc import ABC, abstractmethod
from pathlib import Path

database = "school_data.json"
data = {"Students" : [], "Teachers": []}

if Path(database).exists():
    with open(database, "r") as f:
        content = f.read()
        if content:
            data = json.loads(content)

def save():
    with open(database, "w") as f:
        json.dump(data, f, indent=4)

class persons(ABC):
    @abstractmethod
    def get_Roles(self):
        pass

    @abstractmethod
    def register(self):
        pass
    @abstractmethod
    def show_details(self):
        pass

    @staticmethod
    def Validate_Email(email):
        if "@" in email and "." in email:
            return True
        else:
            return False
        

class Students(persons):
    def get_Roles(self):
        return "Student"

    def register(self):
        name = input("Enter your name : ")
        age = int(input("Enter your age : "))
        email = input("Enter your Email : ")
        Roll_no = input("Enter your Roll Number : ")

        if not persons.Validate_Email(email):
            print("invalid email format. please try again.")
            return

        for i in data["Students"]:
            if i ["Roll_no"] == Roll_no:
                print("Roll Number already exists. please try again.")
                return

        data["Students"].append({
            "name" : name,
            "age" : age,
            "email" : email,
            "Roll_no" : Roll_no,
            "Grades" : {}
        })
        save()
        print(f"student {name} registered successfully. ")

    def show_details(self):
        roll_no = input("Enter your roll number : ")
        for s in data["Students"]:
            if s["Roll_no"] == roll_no:
                grades = s["Grades"]
                avg = sum(grades.values()) / len(grades) if grades else 0

                print(f'\n Name : {s["name"]}')
                print(f' Roll no : {s["Roll_no"]}')
                print(f' Grades : {grades}')
                print(f' Average : {avg:.1f}')
                return

    def add_grade(self):
        roll_no = input("Enter your roll number : ")
        subject = input("Enter your subject : ")
        Marks = float(input("Marks obtained : "))

        for i in data["Students"]:
            if i ["Roll_no"] == roll_no:
                i["Grades"][subject] = Marks
                save()
                print(f"Grade added for student {i['name']} in subject {subject}.")
                return
        print("Student not found.")

class Teachers(persons):
    def get_Roles(self):
        return "Teacher"

    def register(self):
        name = input("Enter your name : ")
        age = int(input("Enter your age : "))
        email = input("Enter your email : ")
        Subject = input("Enter your Subject : ")
        Emp_id = input("Enter your Employ id : ")

        if not persons.Validate_Email(email):
            print("invalid email format. pleasem try again.")
            return

        for i in data["Teachers"]:
            if i ["Emp_id"] == Emp_id:
                print("Employ id already exists. please try again.")
                return

        data["Teachers"].append({
            "name" : name,
            "age" : age,
            "email" : email,
            "Subject" : Subject,
            "Emp_id" : Emp_id
        })
        save()
        print(f"Teacher {name} registered successfully.")

    def show_details(self):
        emp_id = input("Employee ID : ")

        for t in data["Teachers"]:
            if t["Emp_id"] == emp_id:
                print(f'\n Name : {t["name"]}')
                print(f'\n Subject : {t["Subject"]}')
                print(f'\n Emp_ID : {t["Emp_id"]}')
                return
        print("Teacher not found.")


stud = Students()
tech = Teachers()


print("press 1 to register Students")
print("press 2 to register Teachers")
print("press 3 to add grades for Students ")
print("press 4 to show details of Students")
print("press 5 to show details of Teachers")

choice = int(input("Enter Your Choice : "))

if choice == 1:
    stud.register()
elif choice == 2:
    tech.register()
elif choice == 3:
    stud.add_grade()
elif choice == 4:
    stud.show_details()
elif choice == 5:
    tech.show_details()
else:
    print("Invalid choice. please try again.")