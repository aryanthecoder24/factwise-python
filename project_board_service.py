import json
from pathlib import Path
from project_board_base import ProjectBoardBase
from storage import read_data, save_data, generate_id, get_time, read_request


class ProjectBoardService(ProjectBoardBase):

    def create_board(self, request: str) -> str:
        data = read_request(request)

        name = data.get("name")
        description = data.get("description")
        team_id = data.get("team_id")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Board name is required")

        name = name.strip()
        if len(name) > 64:
            raise ValueError("Board name cannot exceed 64 characters")

        if not isinstance(description, str):
            raise ValueError("Description is required")

        description = description.strip()
        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        if not isinstance(team_id, str) or not team_id:
            raise ValueError("Team ID is required")

        teams = read_data("teams.json")
        if team_id not in teams:
            raise ValueError("Team not found")

        boards = read_data("boards.json")

        for board in boards.values():
            if board["team_id"] == team_id and board["name"].lower() == name.lower():
                raise ValueError("Board name already exists for this team")

        board_id = generate_id()
        boards[board_id] = {
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": data.get("creation_time") or get_time(),
            "status": "OPEN",
            "end_time": None,
            "tasks": {}
        }

        save_data("boards.json", boards)
        return json.dumps({"id": board_id})
    
    def close_board(self, request: str) -> str:
        data = read_request(request)
        board_id = data.get("id")

        if not board_id:
            raise ValueError("Board ID is required")

        boards = read_data("boards.json")

        if board_id not in boards:
            raise ValueError("Board not found")

        board = boards[board_id]

        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed")

        for task in board["tasks"].values():
            if task["status"] != "COMPLETE":
                raise ValueError("All tasks must be COMPLETE before closing the board")

        board["status"] = "CLOSED"
        board["end_time"] = get_time()

        save_data("boards.json", boards)

        return json.dumps({"success": True})

    def add_task(self, request: str) -> str:
        data = read_request(request)

        board_id = data.get("board_id")
        title = data.get("title")
        description = data.get("description")
        user_id = data.get("user_id")

        if not board_id:
            raise ValueError("Board ID is required")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title is required")

        title = title.strip()

        if len(title) > 64:
            raise ValueError("Task title cannot exceed 64 characters")

        if not isinstance(description, str):
            raise ValueError("Description is required")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        if not isinstance(user_id, str) or not user_id:
            raise ValueError("User ID is required")

        boards = read_data("boards.json")
        users = read_data("users.json")

        if board_id not in boards:
            raise ValueError("Board not found")

        board = boards[board_id]

        if board["status"] != "OPEN":
            raise ValueError("Cannot add tasks to a closed board")

        if user_id not in users:
            raise ValueError("User not found")

        teams = read_data("teams.json")
        team = teams[board["team_id"]]

        if user_id not in team["users"]:
            raise ValueError("User is not a member of this board's team")

        for task in board["tasks"].values():
            if task["title"].lower() == title.lower():
                raise ValueError("Task title already exists on this board")

        task_id = generate_id()

        board["tasks"][task_id] = {
            "id": task_id,
            "title": title,
            "description": description.strip(),
            "user_id": user_id,
            "creation_time": data.get("creation_time") or get_time(),
            "status": "OPEN"
        }

        save_data("boards.json", boards)

        return json.dumps({"id": task_id})

    def update_task_status(self, request: str) -> str:
        data = read_request(request)

        task_id = data.get("id")
        status = data.get("status")

        if not task_id:
            raise ValueError("Task ID is required")

        if status not in ["OPEN", "IN_PROGRESS", "COMPLETE"]:
            raise ValueError("Invalid task status")

        boards = read_data("boards.json")

        for board in boards.values():
            if task_id in board["tasks"]:
                board["tasks"][task_id]["status"] = status
                save_data("boards.json", boards)
                return json.dumps({"success": True})

        raise ValueError("Task not found")

    def list_boards(self, request: str) -> str:
        data = read_request(request)
        team_id = data.get("id")

        if not team_id:
            raise ValueError("Team ID is required")

        teams = read_data("teams.json")
        boards = read_data("boards.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        result = []

        for board in boards.values():
            if board["team_id"] == team_id and board["status"] == "OPEN":
                result.append({
                    "id": board["id"],
                    "name": board["name"]
                })

        return json.dumps(result)

    def export_board(self, request: str) -> str:
        data = read_request(request)
        board_id = data.get("id")

        if not board_id:
            raise ValueError("Board ID is required")

        boards = read_data("boards.json")
        users = read_data("users.json")

        if board_id not in boards:
            raise ValueError("Board not found")

        board = boards[board_id]

        output_dir = Path(__file__).resolve().parent / "out"
        output_dir.mkdir(exist_ok=True)

        file_path = output_dir / f"{board_id}.txt"

        lines = [
            f"Project Board: {board['name']}",
            f"Description: {board['description']}",
            f"Status: {board['status']}",
            f"Created: {board['creation_time']}",
            "",
            "Tasks",
            "=" * 40
        ]

        for task in board["tasks"].values():
            user = users.get(task["user_id"], {})
            lines.extend([
                f"Title: {task['title']}",
                f"Description: {task['description']}",
                f"Assigned to: {user.get('display_name', 'Unknown')}",
                f"Status: {task['status']}",
                f"Created: {task['creation_time']}",
                "-" * 40
            ])

        with open(file_path, "w", encoding="utf-8") as file:
            file.write("\n".join(lines))

        return json.dumps({"out_file": file_path.name})