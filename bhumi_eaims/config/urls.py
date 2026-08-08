"""Root URL routes for BHUMI EAIMS."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),

    # HTML app routes
    path("", RedirectView.as_view(pattern_name="dashboard:index", permanent=False)),
    path("auth/", include("accounts.urls", namespace="accounts")),
    path("dashboard/", include("dashboard.urls", namespace="dashboard")),
    path("inventory/", include("inventory.urls", namespace="inventory")),
    path("categories/", include("categories.urls", namespace="categories")),
    path("suppliers/", include("suppliers.urls", namespace="suppliers")),
    path("departments/", include("department.urls", namespace="department")),
    path("warehouses/", include("warehouse.urls", namespace="warehouse")),
    path("transactions/", include("transactions.urls", namespace="transactions")),
    path("requests/", include("requestsystem.urls", namespace="requestsystem")),
    path("notifications/", include("notifications.urls", namespace="notifications")),
    path("reports/", include("reports.urls", namespace="reports")),
    path("audit/", include("audit.urls", namespace="audit")),
    path("settings/", include("settingsapp.urls", namespace="settingsapp")),

    # REST API endpoints (JWT protected)
    path("api/v1/", include("accounts.api_urls")),
    path("api/v1/", include("inventory.api_urls")),
    path("api/v1/", include("categories.api_urls")),
    path("api/v1/", include("suppliers.api_urls")),
    path("api/v1/", include("department.api_urls")),
    path("api/v1/", include("warehouse.api_urls")),
    path("api/v1/", include("transactions.api_urls")),
    path("api/v1/", include("requestsystem.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

admin.site.site_header = f"{settings.COMPANY_SHORT} Administration"
admin.site.site_title = settings.COMPANY_SHORT
admin.site.index_title = f"{settings.COMPANY_NAME} - Control Panel"
