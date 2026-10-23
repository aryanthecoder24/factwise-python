
import json

from team_base import TeamBase
from storage import read_data, save_data, generate_id, get_time, read_request


class TeamService(TeamBase):

    def create_team(self, request: str) -> str:
        data = read_request(request)

        name = data.get("name")
        description = data.get("description")
        admin = data.get("admin")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")

        if len(name.strip()) > 64:
            raise ValueError("Team name cannot exceed 64 characters")

        if not isinstance(description, str):
            raise ValueError("Description is required")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        if not isinstance(admin, str) or not admin:
            raise ValueError("Admin user ID is required")

        users = read_data("users.json")

        if admin not in users:
            raise ValueError("Admin user not found")

        teams = read_data("teams.json")

        for team in teams.values():
            if team["name"].lower() == name.strip().lower():
                raise ValueError("Team name already exists")

        team_id = generate_id()

        teams[team_id] = {
            "id": team_id,
            "name": name.strip(),
            "description": description.strip(),
            "admin": admin,
            "users": [admin],
            "creation_time": get_time()
        }

        save_data("teams.json", teams)

        return json.dumps({"id": team_id})
    
    def describe_team(self, request: str) -> str:
       data = read_request(request)
       team_id = data.get("id")

       if not team_id:
         raise ValueError("Team ID is required")

       teams = read_data("teams.json")

       if team_id not in teams:
         raise ValueError("Team not found")

       team = teams[team_id]

       result = {
        "name": team["name"],
        "description": team["description"],
        "creation_time": team["creation_time"],
        "admin": team["admin"]
    }

       return json.dumps(result)

    
    def list_teams(self) -> str:
        teams = read_data("teams.json")
        result = []

        for team_id, team in teams.items():
            result.append({
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            })

        return json.dumps(result)


    def update_team(self, request: str) -> str:
        data = read_request(request)
        team_id = data.get("id")
        updated_team = data.get("team")

        if not team_id:
            raise ValueError("Team ID is required")

        if not isinstance(updated_team, dict):
            raise ValueError("Team details are required")

        teams = read_data("teams.json")
        users = read_data("users.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        team = teams[team_id]

        if "name" in updated_team:
            name = updated_team["name"]

            if not isinstance(name, str) or not name.strip():
                raise ValueError("Team name is required")

            name = name.strip()

            if len(name) > 64:
                raise ValueError("Team name cannot exceed 64 characters")

            for other_id, other_team in teams.items():
                if other_id != team_id and other_team["name"].lower() == name.lower():
                    raise ValueError("Team name already exists")

            team["name"] = name

        if "description" in updated_team:
            description = updated_team["description"]

            if not isinstance(description, str):
                raise ValueError("Description must be a string")

            if len(description) > 128:
                raise ValueError("Description cannot exceed 128 characters")

            team["description"] = description.strip()

        if "admin" in updated_team:
            admin = updated_team["admin"]

            if not isinstance(admin, str) or admin not in users:
                raise ValueError("Admin user not found")

            team["admin"] = admin

            if admin not in team["users"]:
                team["users"].append(admin)

        save_data("teams.json", teams)

        return json.dumps({"success": True})
    
    def add_users_to_team(self, request: str) -> str:
        data = read_request(request)
        team_id = data.get("id")
        user_ids = data.get("users")

        if not team_id:
            raise ValueError("Team ID is required")

        if not isinstance(user_ids, list):
            raise ValueError("Users must be a list")

        if len(user_ids) > 50:
            raise ValueError("Cannot add more than 50 users at once")

        teams = read_data("teams.json")
        users = read_data("users.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        team = teams[team_id]

        for user_id in user_ids:
            if not isinstance(user_id, str) or user_id not in users:
                raise ValueError("User not found")

            if user_id not in team["users"]:
                team["users"].append(user_id)

        save_data("teams.json", teams)

        return json.dumps({"success": True})
    
    def list_team_users(self, request: str) -> str:
        data = read_request(request)
        team_id = data.get("id")

        if not team_id:
            raise ValueError("Team ID is required")

        teams = read_data("teams.json")
        users = read_data("users.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        result = []

        for user_id in teams[team_id]["users"]:
            if user_id in users:
                user = users[user_id]

                result.append({
                    "id": user_id,
                    "name": user["name"],
                    "display_name": user["display_name"]
                })

        return json.dumps(result)
    
    def remove_users_from_team(self, request: str) -> str:
        data = read_request(request)
        team_id = data.get("id")
        user_ids = data.get("users")

        if not team_id:
            raise ValueError("Team ID is required")

        if not isinstance(user_ids, list):
            raise ValueError("Users must be a list")

        if len(user_ids) > 50:
            raise ValueError("Cannot remove more than 50 users at once")

        teams = read_data("teams.json")

        if team_id not in teams:
            raise ValueError("Team not found")

        team = teams[team_id]

        for user_id in user_ids:
            if user_id not in team["users"]:
                raise ValueError("User is not a member of this team")

        team["users"] = [
            user_id for user_id in team["users"]
            if user_id not in user_ids
        ]

        save_data("teams.json", teams)

        return json.dumps({"success": True})