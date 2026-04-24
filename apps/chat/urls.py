from django.urls import path
from . import views

urlpatterns = [
    path('channel/<uuid:channel_id>/messages/', views.channel_messages, name='channel_messages'),
    path('workspace/<slug:workspace_slug>/channel/create/', views.create_channel, name='create_channel'),
]
