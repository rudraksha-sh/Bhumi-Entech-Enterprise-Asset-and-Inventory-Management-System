from django.urls import path
from . import views

app_name = "inventory"

urlpatterns = [
    path("", views.item_list, name="list"),
    path("create/", views.item_create, name="create"),
    path("recommendations/", views.recommendation_list,
         name="recommendation_list"),
    path("recommendations/new/", views.recommendation_create,
         name="recommendation_create"),
    path("recommendations/<uuid:pk>/review/",
         views.recommendation_review, name="recommendation_review"),

    path("<uuid:pk>/", views.item_detail, name="detail"),
    path("<uuid:pk>/edit/", views.item_edit, name="edit"),
    path("<uuid:pk>/delete/", views.item_delete, name="delete"),
    path("<uuid:pk>/labels/", views.item_labels, name="labels"),
    path("<uuid:pk>/images/add/", views.item_add_image, name="add_image"),
    path("images/<uuid:pk>/delete/", views.item_delete_image, name="delete_image"),
    path("<uuid:pk>/documents/add/", views.item_add_document, name="add_document"),
    path("documents/<uuid:pk>/delete/", views.item_delete_document,
         name="delete_document"),
]
