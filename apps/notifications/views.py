from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Notification


@login_required
def mark_read(request, notif_id):
    n = get_object_or_404(Notification, id=notif_id, user=request.user)
    n.read = True
    n.save()
    return JsonResponse({'success': True})


@login_required
def mark_all_read(request):
    Notification.objects.filter(user=request.user, read=False).update(read=True)
    return JsonResponse({'success': True})
