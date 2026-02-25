from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

# 1. Initialize your app
app = FastAPI()

# --- STEP 1: Define Data Models (Page 5 of PDF) ---

# Task Model: Used for reading and returning full task data
class Task(BaseModel):
    id: int
    title: str
    description: str | None = None
    completed: bool = False

# TaskCreate Model: Used for receiving new task data (no ID required)
class TaskCreate(BaseModel):
    title: str
    description: str | None = None

# --- STEP 2: File Operations (Page 6 of PDF) ---

FILE_NAME = "tasks.txt"

def load_tasks():
    """Reads tasks from the .txt file and returns a list of dictionaries."""
    if not os.path.exists(FILE_NAME):
        # Create the file if it doesn't exist to avoid errors
        with open(FILE_NAME, "w") as f:
            pass
        return []
    
    tasks = []
    with open(FILE_NAME, "r") as f:
        for line in f:
            if line.strip():
                tasks.append(json.loads(line))
    return tasks

def save_tasks(tasks):
    """Writes the entire list of tasks back to the .txt file in JSON Lines format."""
    with open(FILE_NAME, "w") as f:
        for task in tasks:
            f.write(json.dumps(task) + "\n")

# --- STEP 3: API Endpoints (Page 7 of PDF) ---

@app.get("/")
def root():
    return {"status": "Success", "message": "FastAPI is set up correctly!"}



@app.get("/tasks/statistics")
def get_statistics():
    """Returns statistics about the tasks."""
    tasks = load_tasks()
    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task["completed"])
    pending_tasks = total_tasks - completed_tasks
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks
    }



@app.get("/tasks")
def get_all_tasks():
    """Returns the complete list of tasks."""
    tasks = load_tasks()
    return tasks

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    """Returns a specific task by ID."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")

@app.post("/tasks")
def create_task(task: TaskCreate):
    """Creates a new task and saves it to the .txt file."""
    tasks = load_tasks()
    
    # Generate a new ID (incremental based on existing tasks)
    new_id = max((t["id"] for t in tasks), default=0) + 1
    
    new_task = {
        "id": new_id,
        "title": task.title,
        "description": task.description,
        "completed": False
    }
    
    tasks.append(new_task)
    save_tasks(tasks)
    
    return new_task

@app.put("/tasks/{task_id}")
def update_task(task_id: int, updated_task: TaskCreate):
    """Updates a specific task by ID."""
    tasks = load_tasks()
    updated = False
    for task in tasks:
        if task["id"] == task_id:
            task["title"] = updated_task.title
            task["description"] = updated_task.description
            updated = True
            break

    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")

    save_tasks(tasks)
    return {"message": "Task updated successfully"}



@app.delete("/tasks")
def delete_all_tasks():
    """Deletes all tasks."""
    save_tasks([])  # Save an empty list to clear all tasks
    return {"message": "All tasks deleted successfully"}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Deletes a specific task by ID."""
    tasks = load_tasks()
    updated_tasks = [task for task in tasks if task["id"] != task_id]
    
    if len(updated_tasks) == len(tasks):
        raise HTTPException(status_code=404, detail="Task not found")
    
    save_tasks(updated_tasks)
    return {"message": "Task deleted successfully"}

