from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from users.views import UserViewSet, login_view, logout_view, change_password
from scenarios.views import ScenarioViewSet, StepViewSet, UploadExcel  # UploadExcel view'ini import ediyoruz
from . import views
from rest_framework_simplejwt.views import TokenObtainPairView

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'scenarios', ScenarioViewSet)
router.register(r'scenarios/(?P<scenario_id>\d+)/steps', StepViewSet, basename='step')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/login/', login_view, name='login'),
    path('api/logout/', logout_view, name='logout'),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/change_password/', change_password, name='change_password'),
    path('api/upload-excel/', UploadExcel.as_view(), name='upload-excel'),  # UploadExcel view'ini ekliyoruz
    path('', views.home, name='home'),
]
