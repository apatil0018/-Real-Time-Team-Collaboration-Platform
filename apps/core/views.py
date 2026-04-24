from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from django.db.models import Count, Q
from .models import User, Workspace, WorkspaceMember
from apps.chat.models import Channel, Message
from apps.tasks.models import Task
from apps.notifications.models import Notification
import json


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            user.status = 'online'
            user.save()
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'core/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        display_name = request.POST.get('display_name', username)

        COLORS = ['#6366f1','#ec4899','#f59e0b','#10b981','#3b82f6','#8b5cf6','#ef4444','#14b8a6']
        import random
        color = random.choice(COLORS)

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return render(request, 'core/register.html')

        user = User.objects.create_user(
            username=username, email=email, password=password,
            display_name=display_name, avatar_color=color, status='online'
        )
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/register.html')


def logout_view(request):
    if request.user.is_authenticated:
        request.user.status = 'offline'
        request.user.save()
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    workspaces = request.user.workspaces.all()
    my_tasks = Task.objects.filter(assignee=request.user, status__in=['todo','inprogress']).order_by('due_date')[:8]
    notifications = Notification.objects.filter(user=request.user, read=False)[:10]

    # recent messages across all channels user has access to
    recent_messages = Message.objects.filter(
        channel__workspace__in=workspaces
    ).select_related('author', 'channel').order_by('-created_at')[:20]

    context = {
        'workspaces': workspaces,
        'my_tasks': my_tasks,
        'notifications': notifications,
        'recent_messages': recent_messages,
        'unread_count': notifications.count(),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def workspace_view(request, slug):
    workspace = get_object_or_404(Workspace, slug=slug)
    # ensure member
    if not workspace.members.filter(id=request.user.id).exists():
        messages.error(request, 'You are not a member of this workspace.')
        return redirect('dashboard')

    channels = workspace.channels.all().annotate(msg_count=Count('messages'))
    members = workspace.workspacemember_set.select_related('user').all()
    tasks = workspace.tasks.select_related('assignee').order_by('status', 'due_date')
    notifications = Notification.objects.filter(user=request.user, read=False)

    context = {
        'workspace': workspace,
        'channels': channels,
        'members': members,
        'tasks': tasks,
        'active_channel': channels.first(),
        'notifications': notifications,
        'unread_count': notifications.count(),
        'task_statuses': [('todo','To Do'),('inprogress','In Progress'),('review','In Review'),('done','Done')],
    }
    return render(request, 'core/workspace.html', context)


@login_required
def create_workspace(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '')
        icon = request.POST.get('icon', '🚀')
        if not name:
            messages.error(request, 'Workspace name is required')
            return redirect('dashboard')

        slug = slugify(name)
        base_slug = slug
        counter = 1
        while Workspace.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        ws = Workspace.objects.create(name=name, slug=slug, description=description, icon=icon, owner=request.user)
        WorkspaceMember.objects.create(workspace=ws, user=request.user, role='owner')

        # Create default channels
        Channel.objects.create(workspace=ws, name='general', description='General discussion', created_by=request.user)
        Channel.objects.create(workspace=ws, name='announcements', description='Important announcements', created_by=request.user)

        return redirect('workspace', slug=ws.slug)
    return redirect('dashboard')
