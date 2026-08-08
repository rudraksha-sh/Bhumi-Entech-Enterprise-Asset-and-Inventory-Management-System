from django.urls import path

from . import views

app_name = "warehouse"

urlpatterns = [
    path("", views.warehouse_list, name="list"),
    path("create/", views.warehouse_create, name="create"),
    path("<uuid:pk>/edit/", views.warehouse_edit, name="edit"),
    path("<uuid:pk>/delete/", views.warehouse_delete, name="delete"),
]
