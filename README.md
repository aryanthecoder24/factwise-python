# Team Project Planner

## Overview
A Python-based team project planner that provides APIs for managing users, teams, project boards, and tasks. The application uses Django to expose HTTP endpoints and JSON files for local data persistence.

## Technologies
- Python
- Django 5.2.18
- JSON-based file storage

## Project Structure
- `user_service.py` – User management APIs
- `team_service.py` – Team management APIs
- `project_board_service.py` – Project boards and task management
- `storage.py` – JSON storage and utility functions
- `api/` – Django API views and URL routing
- `config/` – Django project configuration
- `db/` – Local application data
- `out/` – Exported project board reports

## Implementation Approach
Each service extends its corresponding provided base class. API methods accept JSON strings, validate inputs and constraints, and return JSON strings. UUIDs identify users, teams, boards, and tasks. Data is persisted locally in JSON files inside the `db/` directory.

Django exposes the service methods through POST endpoints while keeping the storage implementation separate from the API layer.

## Assumptions
- The `add_task` request includes `board_id` because each task must belong to a specific board; this field is missing from the original method documentation.
- Team and task names are checked for uniqueness without considering letter case.
- Timestamps are stored in ISO 8601 format in UTC.
- Project boards can be closed only when all their tasks are marked `COMPLETE`.
- Exported board reports are written as text files in the `out/` directory.

## Setup and Usage
1. Install dependencies:
   `pip install -r requirements.txt`
2. Start the Django server:
   `python manage.py runserver`
3. Send POST requests to endpoints using the following pattern:
   `/api/<service_name>/<method_name>/`

Examples:
- `/api/users/list_users/`
- `/api/teams/list_teams/`
- `/api/boards/list_boards/`

Send JSON request bodies where required by the selected API method.

## Notes
Application data is stored locally in JSON files. The database files and generated reports are excluded from the submission ZIP where appropriate.
