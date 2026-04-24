from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_http_methods
from apps.core.models import Workspace
from .models import Task
import json


@login_required
@require_POST
def create_task(request, workspace_slug):
    workspace = get_object_or_404(Workspace, slug=workspace_slug)
    data = json.loads(request.body)
    task = Task.objects.create(
        workspace=workspace,
        title=data.get('title', '').strip(),
        description=data.get('description', ''),
        priority=data.get('priority', 'medium'),
        status=data.get('status', 'todo'),
        created_by=request.user,
    )
    assignee_id = data.get('assignee_id')
    if assignee_id:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            task.assignee = User.objects.get(id=assignee_id)
            task.save()
        except User.DoesNotExist:
            pass

    return JsonResponse({
        'id': str(task.id),
        'title': task.title,
        'status': task.status,
        'priority': task.priority,
        'priority_color': task.priority_color(),
    })


@login_required
@require_http_methods(['PATCH'])
def update_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    data = json.loads(request.body)
    if 'status' in data:
        task.status = data['status']
    if 'title' in data:
        task.title = data['title']
    if 'priority' in data:
        task.priority = data['priority']
    task.save()
    return JsonResponse({'success': True, 'status': task.status})


@login_required
def task_list(request, workspace_slug):
    workspace = get_object_or_404(Workspace, slug=workspace_slug)
    tasks = workspace.tasks.select_related('assignee', 'created_by').all()
    data = [{
        'id': str(t.id),
        'title': t.title,
        'status': t.status,
        'status_label': t.status_label(),
        'priority': t.priority,
        'priority_color': t.priority_color(),
        'assignee': t.assignee.get_display_name() if t.assignee else None,
        'assignee_initials': t.assignee.get_initials() if t.assignee else None,
        'assignee_color': t.assignee.avatar_color if t.assignee else '#888',
        'due_date': str(t.due_date) if t.due_date else None,
    } for t in tasks]
    return JsonResponse({'tasks': data})
