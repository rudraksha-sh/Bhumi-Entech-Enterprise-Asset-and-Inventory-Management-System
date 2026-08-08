from django.urls import path
from . import views

app_name = "requestsystem"

urlpatterns = [
    path("", views.request_list, name="list"),
    path("new/", views.request_create, name="create"),
    path("<uuid:pk>/", views.request_detail, name="detail"),
    path("<uuid:pk>/approve/", views.request_approve, name="approve"),
    path("<uuid:pk>/reject/", views.request_reject, name="reject"),
    path("<uuid:pk>/issue/", views.request_issue, name="issue"),
    path("<uuid:pk>/return/", views.request_return, name="return"),
    path("<uuid:pk>/cancel/", views.request_cancel, name="cancel"),
]
