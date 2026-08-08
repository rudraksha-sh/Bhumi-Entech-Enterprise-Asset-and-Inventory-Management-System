from django.urls import path
from . import views

app_name = "categories"

urlpatterns = [
    path("", views.category_list, name="list"),
    path("create/", views.category_create, name="create"),
    path("<uuid:pk>/edit/", views.category_edit, name="edit"),
    path("sub/create/", views.subcategory_create, name="sub_create"),
    path("sub/<uuid:pk>/edit/", views.subcategory_edit, name="sub_edit"),
]
