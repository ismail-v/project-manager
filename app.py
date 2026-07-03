"""
Console UI for the project manager.

Defines the App class, a text-menu interface for creating and managing projects,
tasks and users, searching, and reporting.

With Data option on the main menu you can load the bundled test
data, save the current data to a JSON file, load it back, or clear everything in
memory. Persistence is handled by the JSON storage layer.

This module only handles user interaction; the data model lives in project.py
and persistence in storage.py.

Menu hierarchy diagram:
https://www.figma.com/make/dF20RauIYOptc9mfFU6NZN/User-Diagram-for-App-Menu?fullscreen=1&t=97UedAo9kFIJeNZf-1&code-node-id=0-9
"""

from datetime import datetime
from project import Project, Task, User, PriorityTaskManager, ProjectManager
from storage import save_manager, load_manager

DATA_FILE = "projects.json"
TEST_DATA_FILE = "test_data.json"


class App:
    """
    Runs the interactive menu loop and routes each choice to a handler method.

    Holds one PriorityTaskManager as the in-memory store for the session; data is
    kept only in memory until the user explicitly saves it to a file.
    """

    def __init__(self):
        # Start empty; test data can be loaded on demand from the Data menu (option 7)
        self.manager = PriorityTaskManager()

    def run(self):
        
        while True:
            print("\n=== Task Manager ===")
            print("1. Add Project")
            print("2. Remove Project")
            print("3. Manage Project")
            print("4. Search Tasks")
            print("5. Report")
            print("6. List All Projects")
            print("7. Data (save / load / import test data / clear data)")
            print("0. Exit")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.add_project()
            elif choice == "2":
                self.remove_project()
            elif choice == "3":
                self.manage_project()
            elif choice == "4":
                self.search_tasks()
            elif choice == "5":
                self.report()
            elif choice == "6":
                self.list_projects()
            elif choice == "7":
                self.data_menu()
            elif choice == "0":
                print("Exiting...")
                break
            else:
                print("Invalid choice")
         
# Main menu functions

    def add_project(self):
        name = self.normalize_name(input("Project name: "))
        if not name:
            print("Project name cannot be empty!")
            return
        desc = input("Description: ")
        deadline = self.deadline_input()

        new_project = Project(name, desc, deadline)
        self.manager += new_project

    def remove_project(self):
        name = input("Project name to remove: ")
        project_to_remove = next((p for p in self.manager.projects if self.names_match(p.name, name)), None)
        if project_to_remove:
            self.manager -= project_to_remove
            print(f"Project '{name}' removed successfully!")
        else:
            print("Project not found!")

    def search_tasks(self):
        while True:
            print("\n--- Search Tasks ---")
            print("1. Search by Status")
            print("2. Search by Due Date (tasks due before a date)")
            print("3. Search by Tag")
            print("4. Search by Priority")
            print("0. Back to Main Menu")
            
            choice = input("Choose an option: ").strip()

            
            if choice == "1":
                status = self.status_input()
                tasks = self.manager.find_by_status(status)
                print(f"\n--- Tasks with status '{status}' ---")
                if tasks:
                    for task in tasks:
                        print(task)
                else:
                    print("No tasks found with this status.")
            elif choice == "2":
                due_date = self.deadline_input()
                if due_date:
                    tasks = self.manager.find_by_due_date(due_date)
                    print(f"\n--- Tasks due before {due_date.strftime('%d-%m-%Y')} ---")
                    if tasks:
                        for task_title in tasks:
                            print(task_title)
                    else:
                        print("No tasks found before this date.")
            elif choice == "3":
                tag = input("Enter tag to search for: ").strip()
                if tag:
                    tasks = self.manager.find_by_tag(tag)
                    print(f"\n--- Tasks with tag '{tag}' ---")
                    if tasks:
                        for task_title in tasks:
                            print(task_title)
                    else:
                        print("No tasks found with this tag.")
                else:
                    print("Tag cannot be empty.")
            elif choice == "4":
                self.search_by_priority()
            elif choice == "0":
                break
            else:
                print("Invalid choice")

    def search_by_priority(self):
        while True:
            print("\n--- Search by Priority ---")
            print("1. High Priority Tasks")
            print("2. Medium Priority Tasks")
            print("3. Low Priority Tasks")
            print("0. Back to Search Tasks Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                tasks = self.manager.find_high_priority_tasks()
                print("\n--- High Priority Tasks ---")
                if tasks:
                    for task in tasks:
                        print(task)
                else:
                    print("No high priority tasks found.")
            elif choice == "2":
                tasks = self.manager.find_medium_priority_tasks()
                print("\n--- Medium Priority Tasks ---")
                if tasks:
                    for task in tasks:
                        print(task)
                else:
                    print("No medium priority tasks found.")
            elif choice == "3":
                tasks = self.manager.find_low_priority_tasks()
                print("\n--- Low Priority Tasks ---")
                if tasks:
                    for task in tasks:
                        print(task)
                else:
                    print("No low priority tasks found.")
            elif choice == "0":
                break
            else:
                print("Invalid choice")
                
    def report(self):
        while True:
            print("\n--- Report Options ---")
            print("1. Projects Brief report")
            print("2. Projects Detailed report")
            print("3. Tasks Report by Priority")
            print("0. Back to Main Menu")
            choice = input("Choose a report: ").strip()

            if choice == "1":
                print(str(self.manager))
            elif choice == "2":
                print(ProjectManager.report(self.manager))
            elif choice == "3":
                print(self.manager.report())
            elif choice == "0":
                break
            else:
                print("Invalid choice")

    def list_projects(self):
        if not self.manager.projects:
            print("No projects available.")
        else:
            for project in sorted(self.manager.projects, key=lambda p: p.name):
                print(project.name)

    def manage_project(self):

        name = input("Project name to manage: ")
        project = next((p for p in self.manager.projects if self.names_match(p.name, name)), None)
        if not project:
            print("Project not found!")
            return
        
        while True:
            print(f"\n--- Managing: {project.name} ---")
            print("1. Edit Current Project")
            print("2. Manage Tasks")
            print("3. Manage Users")
            print("4. Project overview")
            print("0. Back to Main Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.edit_project(project)
            elif choice == "2":
                self.manage_tasks(project)
            elif choice == "3":
                self.manage_users(project)
            elif choice == "4":
                self.project_overview(project)
            elif choice == "0":
                break
            else:
                print("Invalid choice")

# Manage_project functions
    def edit_project(self, project):
        
        while True:
            print(f"\n--- Editing: {project.name} ---")
            print("1. Edit Title")
            print("2. Edit Description")
            print("3. Edit Deadline")
            print("0. Back to Project Menu")                
        
            choice = input("Choose an option: ").strip()

            if choice == "1":
                new_title = self.normalize_name(input("New title: "))
                project.name = new_title
            elif choice == "2":
                new_description = input("New description: ")
                project.description = new_description
            elif choice == "3":
                project.deadline = self.deadline_input()
            elif choice == "0":
                break
            else:
                print("Invalid choice")
            
    def manage_tasks(self, project):

        while True:
            print(f"\n--- Managing Tasks for: {project.name} ---")
            print("1. Add Task")
            print("2. Remove Task")
            print("3. List Tasks")
            print("4. Edit Task")
            print("0. Back to Project Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.add_task(project)
            elif choice == "2":
                self.remove_task(project)
            elif choice == "3":
                self.list_tasks(project)
            elif choice == "4":
                self.edit_task(project)
            elif choice == "0":
                break
            else:
                print("Invalid choice")

    def manage_users(self, project):

        while True:
            print(f"\n--- Managing Users for: {project.name} ---")
            print("1. Add User")
            print("2. Remove User")
            print("3. List Users")
            print("4. Edit User")
            print("0. Back to Project Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.add_user(project)
            elif choice == "2":
                self.remove_user(project)
            elif choice == "3":
                self.list_users(project)
            elif choice == "4":
                self.edit_user(project)
            elif choice == "0":
                break
            else:
                print("Invalid choice")

    def project_overview(self, project):
        print(str(project))

# Manage_task functions

    def add_task(self, project):

        title = self.normalize_name(input("Task title: "))
        description = input("Description: ")
        deadline = self.deadline_input()
        priority = self.prio_input()
        status = self.status_input()
        
        new_task = Task(title, description, deadline, priority, status)
        project.add_task(new_task)        

    def remove_task(self, project):
        name = input("Task title to remove: ")
        task_to_remove = next((t for t in project.tasks if self.names_match(t.title, name)), None)
        if task_to_remove:
            project.remove_task(task_to_remove)
            print(f"Task '{name}' removed successfully!")
        else:
            print("Task not found!")

    def list_tasks(self, project):
        if not project.tasks:
            print("No tasks available.")
        else:
            for task in sorted(project.tasks, key=lambda t: t.title):
                print(task.title)

    def edit_task(self, project):
        name = input("Task title to edit: ")
        task = next((t for t in project.tasks if self.names_match(t.title, name)), None)
        if not task:
            print("Task not found!")
            return
        
        while True:
            print(f"\n--- Managing Task: {task.title} ---")
            print("1. Manage Tags")
            print("2. Edit Title")
            print("3. Edit Description")
            print("4. Edit Deadline")
            print("5. Edit Priority")
            print("6. Edit Status")
            print("7. Assign Selected Task to a User")
            print("8. Task overview")
            print("0. Back to Task Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.manage_tags(task)
            elif choice == "2":
                new_title = self.normalize_name(input("New title: "))
                task.title = new_title
            elif choice == "3":
                new_description = input("New description: ")
                task.description = new_description
            elif choice == "4":
                task.deadline = self.deadline_input()
            elif choice == "5":
                task.priority = self.prio_input() 
            elif choice == "6":
                task.status = self.status_input()
            elif choice == "7":
                self.assign_task(task)
            elif choice == "8":
                print(str(task))
            elif choice == "0":
                break
            else:
                print("Invalid choice")

    def assign_task(self, task):
        
        user = input("Username to Assign this Task To: ")
        user_to_assign = next((u for p in self.manager.projects for u in p.users if self.names_match(u.username, user)), None)
        if user_to_assign:
            try:
                user_to_assign.add_task(task)
                print(f"Task '{task.title}' assigned to '{user_to_assign.username}' successfully!")
            except ValueError as e:
                print(e)
        else:
            print("User not found!")

    def manage_tags(self, task):
        while True:
            print(f"\n--- Managing Tags for Task: {task.title} ---")
            print("1. Add Tag")
            print("2. Remove Tag")
            print("3. List Tags")
            print("0. Back to Task Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                tag = input("Tag to add: ")
                task.add_tag(tag)
                print(f"Tag '{tag}' added successfully!")
            elif choice == "2":
                tag = input("Tag to remove: ")
                if tag in task.tags:
                    task.remove_tag(tag)
                    print(f"Tag '{tag}' removed successfully!")
                else:
                    print("Tag not found!")
            elif choice == "3":
                if not task.tags:
                    print("No tags available.")
                else:
                    for tag in sorted(task.tags):
                        print(tag)
            elif choice == "0":
                break
            else:
                print("Invalid choice")


# Manage_user functions

    def add_user(self, project):
        username = self.normalize_name(input("Username: "))
        user = User(username)
        try:
            project.add_user(user)
        except ValueError as e:
            print(e)

    def remove_user(self, project):
        username = input("Username to remove: ")
        user_to_remove = next((u for u in project.users if self.names_match(u.username, username)), None)
        if user_to_remove:
            project.remove_user(user_to_remove)
            print(f"User '{username}' removed successfully!")
        else:
            print("User not found!")

    def list_users(self, project):
        if not project.users:
            print("No users available.")
        else:
            for user in sorted(project.users, key=lambda u: u.username):
                print(user.username)

    def edit_user(self, project):
        username = input("Username to edit: ")
        user = next((u for u in project.users if self.names_match(u.username, username)), None)
        if not user:
            print("User not found!")
            return
        
        while True:
            print(f"\n--- Editing User: {user.username} ---")
            print("1. Edit Username")
            print("2. Assign Task to User")
            print("3. Remove Task from User")
            print("4. User overview")
            print("0. Back to User Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                new_username = self.normalize_name(input("New username: "))
                user.username = new_username
                print(f"Username changed to '{new_username}' successfully!")

            elif choice == "2":
                while True:
                    task_title = input("Task title to assign: (press enter to see tasks in this project)")
                    if not task_title:
                        self.list_tasks(project)
                        task_title = input("Task title to assign: ")
                    task = next((t for t in project.tasks if self.names_match(t.title, task_title)), None)
                    if task:
                        try:
                            user.add_task(task)
                            print(f"Task '{task_title}' assigned to '{user.username}' successfully!")
                            break
                        except ValueError as e:
                            print(e)
                    else:
                        print("Task not found!")

            elif choice == "3":
                while True:
                    task_title = input("Task title to remove: (press enter to see tasks assigned to this user)")
                    if not task_title:
                        user.list_tasks()
                        task_title = input("Task title to remove: ")
                    task = next((t for t in user.tasks if self.names_match(t.title, task_title)), None)
                    if task:
                        user.remove_task(task)
                        print(f"Task '{task_title}' removed from '{user.username}' successfully!")
                        break
                    else:
                        print("Task not found in user's tasks!")
            elif choice == "4":
                print(str(user))
                user.list_tasks()

            elif choice == "0":
                break
            else:
                print("Invalid choice")

    # Data functions (save/load, test data, clear)

    def data_menu(self):
        while True:
            print("\n--- Data ---")
            print("1. Save to File")
            print("2. Load from File")
            print("3. Load Test Data")
            print("4. Clear All Data")
            print("0. Back to Main Menu")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.save_data()
            elif choice == "2":
                self.load_data()
            elif choice == "3":
                self.load_test_data()
            elif choice == "4":
                self.clear_data()
            elif choice == "0":
                break
            else:
                print("Invalid choice")

    def save_data(self):
        save_manager(self.manager, DATA_FILE)
        print(f"Saved {len(self.manager)} project(s) to '{DATA_FILE}'.")

    def load_data(self):
        try:
            self.manager = load_manager(DATA_FILE)
            print(f"Loaded {len(self.manager)} project(s) from '{DATA_FILE}'.")
        except FileNotFoundError:
            print(f"No saved file found ('{DATA_FILE}'). Nothing loaded.")

    def load_test_data(self):
        self.manager = load_manager(TEST_DATA_FILE)
        tasks = sum(len(p.tasks) for p in self.manager.projects)
        users = sum(len(p.users) for p in self.manager.projects)
        print("Test data loaded successfully!")
        print(f"Loaded {len(self.manager)} projects, {tasks} tasks, and {users} users.")

    def clear_data(self):
        # Clears the in-memory data only; saved files on disk are left untouched.
        if not self.manager.projects:
            print("No data to clear.")
            return
        confirm = input("This will delete all projects in memory and wont affect the saved data. Continue? (y/n): ").strip().lower()
        if confirm == "y":
            self.manager = PriorityTaskManager()
            print("All data cleared.")
        else:
            print("Clear cancelled.")

    # Helper functions (input parsing and name normalization)

    @staticmethod
    def normalize_name(text):
        """Trim spaces and Title-Case a name so stored names look consistent."""
        return text.strip().title()

    @staticmethod
    def names_match(a, b):
        """Compare two names ignoring case and surrounding spaces."""
        return a.strip().lower() == b.strip().lower()

    def deadline_input(self):
        deadline = None
        while True:
            deadline_str = input("Deadline (DD-MM-YYYY): ").strip()
            if deadline_str:
                try:
                    deadline = datetime.strptime(deadline_str, "%d-%m-%Y") 
                    break
                except ValueError:
                    print("Invalid date format!")
            else:
                break
        return deadline

    def prio_input(self):
        priority = "Medium"
        while True:
            prio_input = input("Priority (High, Medium, Low): ").strip().lower()
            if prio_input:
                if prio_input in ["high", "medium", "low"]:
                    priority = prio_input.title()
                    break
                else:
                    print("Invalid priority! Please enter High, Medium, or Low.")
            else:
                break
        return priority
    
    def status_input(self):
        status = "To-Do"
        while True:
            status_input = input("Status (To-Do, In Progress, Done): ").strip().lower()
            if status_input:
                if status_input in ["to-do", "in progress", "done"]:
                    status = status_input.title()
                    break
                else:
                    print("Invalid status! Please enter To-Do, In Progress, or Done.")
            else:
                break
        return status

if __name__ == "__main__":
    try:
        App().run()
    except KeyboardInterrupt:
        print("\nExiting...")