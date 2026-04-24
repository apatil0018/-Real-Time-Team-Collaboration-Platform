from django.urls import path
from . import views

urlpatterns = [
    path('workspace/<slug:workspace_slug>/tasks/', views.task_list, name='task_list'),
    path('workspace/<slug:workspace_slug>/tasks/create/', views.create_task, name='create_task'),
    path('<uuid:task_id>/update/', views.update_task, name='update_task'),
]
