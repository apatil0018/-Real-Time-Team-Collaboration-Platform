from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard_root'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('workspace/new/', views.create_workspace, name='create_workspace'),
    path('workspace/<slug:slug>/', views.workspace_view, name='workspace'),
]
