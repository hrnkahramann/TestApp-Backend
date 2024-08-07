from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ScenarioViewSet, StepViewSet, UploadExcel  

router = DefaultRouter()
router.register(r'scenarios', ScenarioViewSet)
router.register(r'steps', StepViewSet, basename='step')

urlpatterns = [
    path('', include(router.urls)),
    path('upload-excel/', UploadExcel.as_view(), name='upload-excel'),  
]
