from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("", views.report_index, name="index"),
    path("<str:report_type>/pdf/", views.export_pdf, name="export_pdf"),
    path("<str:report_type>/excel/", views.export_excel, name="export_excel"),
]
