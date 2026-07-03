"""JSON persistence for the project manager.

Kept separate from the domain model (project.py) and the UI (app.py) so the
storage format can change without touching the rest of the app. Swapping this
module for an SQLite-based one later would not require changes elsewhere.

The tricky part this handles correctly: a User shares the *same* Task objects
with its Project, and the same User can belong to several Projects. A naive
dump/load would turn those shared references into separate copies and break the
links, so on load we rebuild a single object per task / per user and re-link.
"""

import json
from datetime import datetime

from project import Project, Task, User, PriorityTaskManager


# --- helpers: object -> plain dict -------------------------------------------

def _task_to_dict(task):
    # Read the raw stored description, not the property, which substitutes a
    # "No description given" placeholder that we must not persist.
    raw_description = task.__dict__.get("_Task__description", "")
    return {
        "title": task.title,
        "description": raw_description,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "priority": task.priority,
        "status": task.status,
        "tags": list(task.tags),
    }


def _project_to_dict(project):
    return {
        "name": project.name,
        "description": project.description,
        "deadline": project.deadline.isoformat() if project.deadline else None,
        "tasks": [_task_to_dict(t) for t in project.tasks],
        "users": [u.username for u in project.users],  # membership by username
    }


def _user_to_dict(user, project_of_task):
    # A user's tasks can span several projects, so reference each one by the
    # (project name, task title) pair that uniquely identifies it.
    return {
        "username": user.username,
        "tasks": [
            {"project": project_of_task.get(id(t)), "title": t.title}
            for t in user.tasks
        ],
    }


# --- public API --------------------------------------------------------------

def save_manager(manager, path):
    """Write the manager's projects, tasks and users to a JSON file."""
    # Map every task object to the project that owns it, so user task
    # references can be stored as (project, title).
    project_of_task = {}
    for project in manager.projects:
        for task in project.tasks:
            project_of_task[id(task)] = project.name

    # Collect the unique User objects (the same instance may appear in several
    # projects) so each user is written exactly once.
    unique_users = {}
    for project in manager.projects:
        for user in project.users:
            unique_users.setdefault(id(user), user)

    data = {
        "projects": [_project_to_dict(p) for p in manager.projects],
        "users": [_user_to_dict(u, project_of_task) for u in unique_users.values()],
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_manager(path):
    """Read a JSON file and rebuild a PriorityTaskManager from it.

    Raises FileNotFoundError if the file does not exist.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    manager = PriorityTaskManager()

    # 1) Rebuild projects and their tasks. Index every task by
    #    (project name, task title) so users can be linked to the real objects.
    tasks_index = {}
    projects_by_name = {}
    for pd in data.get("projects", []):
        deadline = datetime.fromisoformat(pd["deadline"]) if pd["deadline"] else None
        project = Project(pd["name"], pd["description"], deadline)
        for td in pd["tasks"]:
            due_date = datetime.fromisoformat(td["due_date"]) if td["due_date"] else None
            task = Task(td["title"], td["description"], due_date,
                        td["priority"], td["status"], td.get("tags"))
            project.add_task(task)
            tasks_index[(pd["name"], task.title)] = task
        manager.add_project(project)
        projects_by_name[pd["name"]] = project

    # 2) Rebuild each user once and link to the shared task objects.
    users_by_name = {}
    for ud in data.get("users", []):
        user = User(ud["username"])
        for ref in ud["tasks"]:
            task = tasks_index.get((ref["project"], ref["title"]))
            if task is not None:
                user.add_task(task)
        users_by_name[ud["username"]] = user

    # 3) Attach the shared user objects back to the projects they belong to.
    for pd in data.get("projects", []):
        project = projects_by_name[pd["name"]]
        for username in pd["users"]:
            user = users_by_name.get(username)
            if user is not None:
                project.add_user(user)

    return manager
