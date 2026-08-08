from django.urls import path
from . import views

app_name = "settingsapp"

urlpatterns = [
    path("", views.index, name="index"),
    path("backup/", views.backup_now, name="backup_now"),
    path("backup/<str:name>/", views.backup_download, name="backup_download"),
]
