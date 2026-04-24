from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Workspace, WorkspaceMember


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'display_name', 'email', 'status', 'created_at']
    list_filter = ['status']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields': ('display_name', 'avatar_color', 'status', 'bio')}),
    )


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'owner', 'created_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(WorkspaceMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ['workspace', 'user', 'role', 'joined_at']
    list_filter = ['role']
