import json

student = {
    "name":"Sana",
    "age":22,
    "course":"Python"
}

with open("../student.json", "w") as file:
    json.dump(student,file,indent=4)

with open("../student.json", "r") as file:
    data = json.load(file)

print(data)