from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    RegisterView,
    UploadCSVView,
    HistoryView,
    DatasetDetailView,
    DatasetDeleteView,
    GenerateReportView,
    HealthCheckView,
)

urlpatterns = [
    # Health check
    path('health/', HealthCheckView.as_view(), name='health-check'),
    
    # Authentication endpoints
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Data endpoints
    path('upload/', UploadCSVView.as_view(), name='upload-csv'),
    path('history/', HistoryView.as_view(), name='history'),
    path('datasets/<int:pk>/', DatasetDetailView.as_view(), name='dataset-detail'),
    path('datasets/<int:pk>/delete/', DatasetDeleteView.as_view(), name='dataset-delete'),
    
    # Report generation
    path('report/<int:pk>/', GenerateReportView.as_view(), name='generate-report'),
]
