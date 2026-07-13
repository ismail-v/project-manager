# Project Manager

A console-based task and project management application built with object-oriented design in Python. Projects, tasks, and users can be created, edited, searched, and reported on through a console based user interface. Application state is saved and loaded from a JSON file.

## Interactive menu hierarchy diagram
https://www.figma.com/make/dF20RauIYOptc9mfFU6NZN/User-Diagram-for-App-Menu?fullscreen=1&t=97UedAo9kFIJeNZf-1&code-node-id=0-9
"""

## How it works

1. Launches a hierarchical console menu where the user can create and manage projects, tasks, and users.
2. Generates objects for tasks, projects, and users, managing relationships between them through the ProjectManager class.
3. Implements encapsulation, inheritance, and operator overloading (`+` / `-` to add or remove projects, `len()` for project count)
4. Preserves application state through a JSON file. Data can be saved, loaded, or replaced with bundled test data from the Data menu.



## Features

- Create and manage multiple projects, each with tasks, assigned users, deadlines, and descriptions
- Search tasks across all projects by status, due date, tag, or priority
- Generate various reports: brief report, detailed preport, priority-grouped report 
alongside ovirvew for each task, user, and project. 
- Save and load application state to/from a JSON file
- Load bundled test data to explore the app with pre-populated projects, tasks, and users

## Installation

Clone the repository:
```bash
git clone https://github.com/ismail-v/project-manager
cd project-manager
```

No external dependencies — standard Python 3 only.

## Usage

```bash
python app.py
```

You can navigate through menu by typing the option number you want to navigate than pressing enter.

To explore the app immediately with pre-populated data, choose option `7 → Load Test Data` from the main menu.

Check the [Menu hierarchy diagram](#menu-hierarchy-diagram) to see all the functions.