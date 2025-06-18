# health_app/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.health_input_view, name='health_input'),
    path('results/', views.health_results_view, name='health_results'),
    # path('status/<str:task_id>/', views.check_task_status, name='check_task_status'), # Optional polling endpoint
]