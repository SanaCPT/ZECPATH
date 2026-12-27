students = []

def create():
    name = input("Enter name: ")
    students.append(name)

def read():
    print(students)

def update():
    old = input("Old name: ")
    new = input("New name: ")

    if old in students:
        index = students.index(old)
        students[index] = new

def delete():
    name = input("Delete name: ")

    if name in students:
        students.remove(name)

create()
create()
read()
update()
read()
delete()
read()