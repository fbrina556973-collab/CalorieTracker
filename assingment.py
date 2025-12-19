
name = input("Enter your name: ")
age = input("Enter your age: ")
course = input("Enter your course: ")


with open("students.txt", "w") as file:
    file.write(f"Name: {name}\n")
    file.write(f"Age: {age}\n")
    file.write(f"Course: {course}\n")


print("\n--- File Contents ---")
with open("students.txt", "r") as file:
    print(file.read())

with open("students.txt", "a") as file:
    file.write("\nThank you for providing your information!")

print("\n--- Updated File Contents ---")
with open("students.txt", "r") as file:
    print(file.read())
