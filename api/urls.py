
from django.urls import path
from .views import api_handler

urlpatterns = [
    path(
        "<str:service_name>/<str:method_name>/",
        api_handler,
        name="api_handler",
    ),
]
