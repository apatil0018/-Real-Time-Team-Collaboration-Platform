from django.contrib import admin
from .models import Channel, Message, Reaction


@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ['name', 'workspace', 'is_private', 'created_at']
    list_filter = ['is_private', 'workspace']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['author', 'channel', 'content', 'created_at']
    list_filter = ['channel']
    search_fields = ['content', 'author__username']


admin.site.register(Reaction)
