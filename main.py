from fastapi import FastAPI
from typing import Optional
from pydantic import BaseModel
app = FastAPI()

@app.get("/")
def read_root():
    return {"Full Name": "Nguyen Bao Dai", "Nickname": "NOBITARO",  "Hobbies": ["Football", "Cooking"]}

@app.get("/greet")
def greet() :
    return {"Message": "Hello, welcome to my FastAPI application!"}

@app.get("/greet/{name}")
def greet_name(name: str , age: Optional[int] = None):
    return {"Message": f"Hello, {name}! You are {age} years old."}


class Student(BaseModel):
    name: str
    age: int
    roll: str

@app.post("/create_student") 
def create_student(student: Student):
    return {
        "name": student.name,
        "age": student.age,
        "roll": student.roll
        }