from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    # API endpoints
    path("api/users/", include("backend.users.urls")),
    path("api/strategies/", include("backend.strategies.urls")),
    path("api/backtests/", include("backend.backtesting.urls")),
    path("api/alerts/", include("backend.alerts.urls")),
    path("api/market/", include("backend.market_data.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "StrategyProof Admin"
admin.site.site_title = "StrategyProof"
admin.site.index_title = "Dashboard"
