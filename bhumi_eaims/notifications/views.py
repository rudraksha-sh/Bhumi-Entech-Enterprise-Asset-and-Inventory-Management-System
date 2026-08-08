from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Notification


@login_required
def inbox(request):
    qs = Notification.objects.filter(recipient=request.user)
    return render(request, "notifications/inbox.html", {"notifications": qs})


@login_required
def mark_read(request, pk):
    n = get_object_or_404(Notification, pk=pk, recipient=request.user)
    n.read = True
    n.save(update_fields=["read"])
    return HttpResponseRedirect(n.url or reverse("notifications:inbox"))


@login_required
def mark_all_read(request):
    Notification.objects.filter(recipient=request.user, read=False).update(read=True)
    return redirect("notifications:inbox")
