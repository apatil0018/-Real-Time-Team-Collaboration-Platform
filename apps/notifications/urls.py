from django.urls import path
from . import views

urlpatterns = [
    path('<uuid:notif_id>/read/', views.mark_read, name='mark_notification_read'),
    path('mark-all-read/', views.mark_all_read, name='mark_all_notifications_read'),
]
