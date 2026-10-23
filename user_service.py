
import json

from user_base import UserBase
from storage import read_data, save_data, generate_id, get_time, read_request


class UserService(UserBase):

    def create_user(self, request: str) -> str:
        data = read_request(request)

        name = data.get("name")
        display_name = data.get("display_name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name is required")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("Display name is required")

        name = name.strip()
        display_name = display_name.strip()

        if len(name) > 64:
            raise ValueError("Name cannot exceed 64 characters")

        if len(display_name) > 64:
            raise ValueError("Display name cannot exceed 64 characters")

        users = read_data("users.json")

        for user in users.values():
            if user["name"].lower() == name.lower():
                raise ValueError("Username already exists")

        user_id = generate_id()

        users[user_id] = {
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "description": "",
            "creation_time": get_time(),
            "teams": []
        }

        save_data("users.json", users)

        return json.dumps({"id": user_id})
    
    def list_users(self) -> str:
        users = read_data("users.json")

        result = []

        for user in users.values():
            result.append({
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"]
            })

        return json.dumps(result)
    
    def describe_user(self, request: str) -> str:
        data = read_request(request)
        user_id = data.get("id")

        if not user_id:
            raise ValueError("User ID is required")

        users = read_data("users.json")

        if user_id not in users:
            raise ValueError("User not found")

        user = users[user_id]

        result = {
            "name": user["name"],
            "description": user["description"],
            "creation_time": user["creation_time"]
        }

        return json.dumps(result)
    
    def update_user(self, request: str) -> str:
        data = read_request(request)

        user_id = data.get("id")
        updated_user = data.get("user")

        if not user_id:
            raise ValueError("User ID is required")

        if not isinstance(updated_user, dict):
            raise ValueError("User details are required")

        users = read_data("users.json")

        if user_id not in users:
            raise ValueError("User not found")

        user = users[user_id]

        if "name" in updated_user and updated_user["name"] != user["name"]:
            raise ValueError("Username cannot be changed")

        if "display_name" in updated_user:
            display_name = updated_user["display_name"]

            if not isinstance(display_name, str) or not display_name.strip():
                raise ValueError("Display name is required")

            display_name = display_name.strip()

            if len(display_name) > 128:
                raise ValueError("Display name cannot exceed 128 characters")

            user["display_name"] = display_name

        save_data("users.json", users)

        return json.dumps({"success": True})
    
    def get_user_teams(self, request: str) -> str:
        data = read_request(request)
        user_id = data.get("id")

        if not user_id:
            raise ValueError("User ID is required")

        users = read_data("users.json")

        if user_id not in users:
            raise ValueError("User not found")

        teams = read_data("teams.json")
        result = []

        for team in teams.values():
            if user_id in team.get("users", []):
                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return json.dumps(result)




