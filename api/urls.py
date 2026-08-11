from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CredentialViewSet

router = DefaultRouter()
router.register(r'credentials', CredentialViewSet, basename='credentials')

urlpatterns = [
    path('', include(router.urls)),
]