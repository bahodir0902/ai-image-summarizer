from django.urls import path, include

urlpatterns = [
    path('ai/', include('src.api.ai.urls'))
]
