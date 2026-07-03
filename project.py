"""Domain model for the project manager.

Defines the core entities and their relationships:
- Task: a unit of work with a priority, status, due date and tags.
- User: a person who can be assigned tasks.
- Project: groups tasks and users together.
- ProjectManager / PriorityTaskManager: own the projects and provide searching
  and reporting; PriorityTaskManager adds priority-based queries.

A Task can be shared between a Project and the Users assigned to it, and a User
can belong to several Projects.
"""

from datetime import datetime


class Task:
    """A single unit of work that can be assigned to a User.

    Priority, status and due_date are validated through properties, so assigning
    an invalid value raises an exception instead of being stored. The description
    is stored privately and falls back to a placeholder string when empty.

    Attributes:
        title (str): Short name of the task.
        description (str): Free-text details; returns 'No description given' if empty.
        due_date (datetime | None): Optional deadline; must be a datetime if set.
        priority (str): One of 'High', 'Medium', 'Low'.
        status (str): One of 'To-Do', 'In Progress', 'Done'.
        tags (list[str]): Labels used for searching and grouping.
    """

    def __init__(self, title, description, due_date, priority, status, tags=None):
        self.title = title
        self.__description = description
        self._priority = priority
        self._status = status
        self._tags = list(tags) if tags else []
        if due_date and not isinstance(due_date, datetime):
            raise TypeError("due_date must be a datetime object") 
        else:
            self.due_date = due_date
            
    @property
    def description(self):
        return self.__description if self.__description else 'No description given'
    
    @description.setter
    def description(self, new_description):
        self.__description = new_description


    @property
    def due_date(self):
        return self._due_date

    @due_date.setter
    def due_date(self, new_due_date):
        if new_due_date and not isinstance(new_due_date, datetime):
            raise ValueError("new_due_date must be a datetime object")
        self._due_date = new_due_date

    @property
    def priority(self):
        return self._priority 

    @priority.setter
    def priority(self, new_priority):
        if new_priority not in ["High", "Medium", "Low"]:
            raise ValueError("priority must be 'High', 'Medium', or 'Low'")
        else:
            self._priority = new_priority

    @property
    def status(self):
        return self._status
    
    @status.setter
    def status(self, new_status):
        if new_status not in ["To-Do", "In Progress", "Done"]:
            raise ValueError("status must be 'To-Do', 'In Progress', or 'Done'")
        else:
            self._status = new_status

    def add_tag(self, tag):
        self._tags.append(tag)

    def remove_tag(self, tag):
        if tag not in self._tags:
            raise ValueError("Tag not found")
        else:
            self._tags.remove(tag)

    @property
    def tags(self):
        return self._tags

    def __str__(self):
        return f"Task: {self.title}\nDescription: {self.description}\nDue Date: {self.due_date}\nPriority: {self.priority}\nStatus: {self.status}\nTags: {', '.join(self.tags)}"


class User:
    """A person who can be assigned tasks.

    The same task is never added twice (add_task raises error if the task already exists).

    Attributes:
        username (str): Display name / identifier of the user.
        tasks (list[Task]): Tasks assigned to this user. The same Task objects held by their Projects.
    """

    def __init__(self, username):
        self.username = username
        self.tasks = []

    def add_task(self, task):
        if task in self.tasks:
            raise ValueError("Task already assigned to this user")
        self.tasks.append(task)

    def remove_task(self, task):
        if task not in self.tasks:
            raise ValueError("Task not found")
        else:
            self.tasks.remove(task)

    def list_tasks(self):
        print("\n".join([task.title for task in self.tasks]))
    
    def __str__(self):
        return f"User: {self.username}\n {len(self.tasks)} tasks"     


class Project:
    """Groups related tasks and users under a name and an optional deadline.

    Attributes:
        name (str): Project name.
        description (str): Free-text description.
        deadline (datetime | None): Optional deadline; must be a datetime if set.
        tasks (list[Task]): Tasks belonging to this project.
        users (list[User]): Users who are members of this project.
    """

    def __init__(self, name, description, deadline):
        self.name = name
        self.description = description
        self.tasks = []
        self.users = []
        if deadline is not None and not isinstance(deadline, datetime):
            raise TypeError("deadline must be None or a datetime object")
        else:
            self.deadline = deadline

    def add_task(self, task):
        self.tasks.append(task)

    def remove_task(self, task):
        if task not in self.tasks:
            raise ValueError("Task not found")
        else:
            self.tasks.remove(task)

    def list_tasks(self):
        print("\n".join([task.title for task in self.tasks]))

    def add_user(self, user):
        if any(u.username.lower() == user.username.lower() for u in self.users):
            raise ValueError("User already exist")
        else:
            self.users.append(user)

    def remove_user(self, user):
        if user not in self.users:
            raise ValueError("User not found")
        else:
            self.users.remove(user)

    def list_users(self):
        print("\n".join([str(user) for user in self.users]))
    
    def __str__(self):
        return f"Project: {self.name}\nDescription: {self.description if self.description else 'No description given'}\nTasks: {', '.join([task.title for task in self.tasks]) if self.tasks else 'None'}\nUsers: {', '.join([user.username for user in self.users]) if self.users else 'None'}\nDeadline: {self.deadline}"


class ProjectManager:
    """Contains the list of projects and provides search and reporting.

    allows adding and removing porject by 'manager +/- project' or 'manager.add/remove_project(project)'
    also allows 'len(project)' to access number of projects.

    Attributes:
        projects (list[Project]): All projects managed by this instance.
    """

    def __init__(self):
        self.projects = []

    def add_project(self, project):
        self.projects.append(project)

    def remove_project(self, project):
        if project not in self.projects:
            raise ValueError("Project not found")
        else:
            self.projects.remove(project)

    def __add__(self, project):
        self.add_project(project)  
        return self  
    
    def __sub__(self, project):
        self.remove_project(project)
        return self

    def __len__(self):
        return len(self.projects)

    def find_by_status(self, status):
        tasks = []
        for project in self.projects:
            for task in project.tasks:
                if task.status == status:
                    tasks.append(task.title)
        return tasks
    
    def find_by_due_date(self,due_date):
        if not isinstance(due_date, datetime):
            raise TypeError("due_date must be a datetime object")
        else:
            tasks = []
            for project in self.projects:
                for task in project.tasks:
                    if isinstance(task.due_date, datetime):
                        if task.due_date < due_date:
                            tasks.append(task.title)
                    else: continue
            return tasks
    
    def find_by_tag(self, tag):
        tasks = []
        for project in self.projects:
            for task in project.tasks:
                if tag in task.tags:
                    tasks.append(task.title)
        return tasks

    def report(self):
        report = "=== Projects Report ===\n"
        report +=f"{len(self.projects)} projects:\n"
        for project in self.projects:
            if not isinstance(project, Project):
                raise TypeError("Each item in projects must be a Project object")
            report += f"\nProject: {project.name}\nDescription: {project.description}\n tasks: {', '.join([task.title for task in project.tasks]) if project.tasks else 'None'}\n users: {' ,'.join([user.username for user in project.users]) if project.users else 'None'} \n Deadline: {project.deadline.strftime('%d-%m-%Y') if project.deadline else 'No deadline set'}\n"
        return report
    
    def __str__(self):
        tasks = sum(len(p.tasks) for p in self.projects)
        users = sum(len(p.users) for p in self.projects)
        return f"{len(self.projects)} projects, {tasks} tasks, {users} users\n"


class PriorityTaskManager(ProjectManager):
    """A ProjectManager with priority-aware queries.

    Adds helpers to fetch tasks by priority level, overrides find_by_status to
    return Task objects sorted from high to low priority, and produces a
    detailed priority-grouped report. Inherits the 'projects' attribute and all
    operators from ProjectManager.
    """

    def find_high_priority_tasks(self):
        high_priority_tasks = []
        for project in self.projects:
            high_priority_tasks.extend([task for task in project.tasks if task.priority == "High"])
        return high_priority_tasks
    
    def find_medium_priority_tasks(self):
        medium_priority_tasks = []
        for project in self.projects:
            medium_priority_tasks.extend([task for task in project.tasks if task.priority == "Medium"])
        return medium_priority_tasks

    def find_low_priority_tasks(self):
        low_priority_tasks = []
        for project in self.projects:
            low_priority_tasks.extend([task for task in project.tasks if task.priority == "Low"])
        return low_priority_tasks

    def find_by_status(self, status):
        tasks = []
        for project in self.projects:
            for task in project.tasks:
                if task.status == status:
                    tasks.append(task)
        priority_order = {"High": 3, "Medium": 2, "Low": 1}
        return sorted(tasks, key=lambda task: priority_order[task.priority], reverse=True)

    
    def report(self):

        report = "\n=== Priority Tasks Report ===\n"
        report += f"\nTotal tasks: {len([task for project in self.projects for task in project.tasks])}\n"

        report += f"\n\nHigh-Priority Tasks ({len(self.find_high_priority_tasks())} found):\n\n"
        report += "\n".join(str(task) + '\n' + '-'*30 for task in self.find_high_priority_tasks()) if self.find_high_priority_tasks() else "None"
        report += f"\n{'-'*30}"
        report += f"\n\nMedium-Priority Tasks ({len(self.find_medium_priority_tasks())} found):\n\n"
        report += "\n".join(str(task) + '\n' + '-'*30 for task in self.find_medium_priority_tasks()) if self.find_medium_priority_tasks() else "None"
        report += f"\n{'-'*30}"
        report += f"\n\nLow-Priority Tasks ({len(self.find_low_priority_tasks())} found):\n\n"
        report += "\n".join(str(task) + '\n' + '-'*30 for task in self.find_low_priority_tasks()) if self.find_low_priority_tasks() else "None"
        
        return report
