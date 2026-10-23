
import json

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

from user_service import UserService
from team_service import TeamService
from project_board_service import ProjectBoardService


services = {
    "users": UserService(),
    "teams": TeamService(),
    "boards": ProjectBoardService(),
}

methods_without_request = {"list_users", "list_teams"}

allowed_methods = {
    "users": {
        "create_user", "list_users", "describe_user",
        "update_user", "get_user_teams",
    },
    "teams": {
        "create_team", "list_teams", "describe_team",
        "update_team", "add_users_to_team",
        "remove_users_from_team", "list_team_users",
    },
    "boards": {
        "create_board", "close_board", "add_task",
        "update_task_status", "list_boards", "export_board",
    },
}


@csrf_exempt
def api_handler(request, service_name, method_name):
    if request.method != "POST":
        return HttpResponse(
            json.dumps({"error": "Use POST requests"}),
            content_type="application/json",
            status=405,
        )

    if service_name not in services:
        return HttpResponse(
            json.dumps({"error": "Unknown service"}),
            content_type="application/json",
            status=404,
        )

    if method_name not in allowed_methods[service_name]:
        return HttpResponse(
            json.dumps({"error": "Unknown method"}),
            content_type="application/json",
            status=404,
        )

    try:
        if request.body:
            payload = json.loads(request.body.decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Request must be a JSON object")
        else:
            payload = {}

        service = services[service_name]
        method = getattr(service, method_name)

        if method_name in methods_without_request:
            result = method()
        else:
            result = method(json.dumps(payload))

        return HttpResponse(result, content_type="application/json")

    except (json.JSONDecodeError, UnicodeDecodeError):
        return HttpResponse(
            json.dumps({"error": "Invalid JSON request"}),
            content_type="application/json",
            status=400,
        )
    except (ValueError, KeyError) as error:
        return HttpResponse(
            json.dumps({"error": str(error)}),
            content_type="application/json",
            status=400,
        )
