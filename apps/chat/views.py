from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Channel, Message
import json


@login_required
def channel_messages(request, channel_id):
    channel = get_object_or_404(Channel, id=channel_id)
    messages = channel.messages.select_related('author').order_by('created_at')[:100]
    data = [{
        'id': str(m.id),
        'content': m.content,
        'author_name': m.author.get_display_name(),
        'author_initials': m.author.get_initials(),
        'author_color': m.author.avatar_color,
        'timestamp': m.created_at.strftime('%H:%M'),
        'date': m.created_at.strftime('%b %d, %Y'),
    } for m in messages]
    return JsonResponse({'messages': data, 'channel_name': channel.name})


@login_required
@require_POST
def create_channel(request, workspace_slug):
    from apps.core.models import Workspace
    workspace = get_object_or_404(Workspace, slug=workspace_slug)
    data = json.loads(request.body)
    name = data.get('name', '').strip().lower().replace(' ', '-')
    if not name:
        return JsonResponse({'error': 'Name required'}, status=400)
    channel, created = Channel.objects.get_or_create(
        workspace=workspace, name=name,
        defaults={'created_by': request.user, 'description': data.get('description', '')}
    )
    return JsonResponse({'id': str(channel.id), 'name': channel.name, 'created': created})
