from django.urls import path, include
from .views import AiResponseViewSet

urlpatterns = [
    path('get-ai-summary-for-image', AiResponseViewSet.as_view(), name='ai-response'),
]
