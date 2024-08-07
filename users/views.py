from rest_framework import viewsets, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate, login, logout
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404
from .models import CustomUser, UserActivity
from .serializers import UserSerializer
from rest_framework_simplejwt.tokens import RefreshToken, OutstandingToken, BlacklistedToken
from django.contrib.auth.hashers import make_password, check_password

class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        password = self.request.data.get('password')
        user = serializer.save(password=make_password(password))
        
        # Kullanıcının rolüne göre izinleri ayarla
        if user.is_superuser:
            user.can_edit_user = True
            user.can_delete_user = True
            user.can_edit_scenario = True
            user.can_delete_scenario = True
        elif user.is_staff:
            user.can_edit_user = False
            user.can_delete_user = False
            user.can_edit_scenario = True
            user.can_delete_scenario = True
        else:
            user.can_edit_user = False
            user.can_delete_user = False
            user.can_edit_scenario = False
            user.can_delete_scenario = False
        user.save()

    def perform_update(self, serializer):
        password = self.request.data.get('password')
        user = serializer.save(password=make_password(password) if password else None)

        # Kullanıcının rolüne göre izinleri güncelle
        if user.is_superuser:
            user.can_edit_user = True
            user.can_delete_user = True
            user.can_edit_scenario = True
            user.can_delete_scenario = True
        elif user.is_staff:
            user.can_edit_user = False
            user.can_delete_user = False
            user.can_edit_scenario = True
            user.can_delete_scenario = True
        else:
            user.can_edit_user = False
            user.can_delete_user = False
            user.can_edit_scenario = False
            user.can_delete_scenario = False
        user.save()

    @action(detail=True, methods=['post'])
    def update_permissions(self, request, pk=None):
        user = self.get_object()
        current_user = request.user

        if request.data.get('is_superuser', user.is_superuser) and not current_user.is_superuser:
            return Response({'status': 'Sadece süper kullanıcılar süper kullanıcı yetkisi verebilir'}, status=status.HTTP_403_FORBIDDEN)

        if not (current_user.is_superuser or (current_user.is_staff and not user.is_superuser)):
            return Response({'status': 'İzin reddedildi'}, status=status.HTTP_403_FORBIDDEN)

        user.is_superuser = request.data.get('is_superuser', user.is_superuser)
        user.is_staff = request.data.get('is_staff', user.is_staff)

        if user.is_superuser:
            user.can_edit_user = True
            user.can_delete_user = True
            user.can_edit_scenario = True
            user.can_delete_scenario = True
        elif user.is_staff:
            user.can_edit_user = False
            user.can_delete_user = False
            user.can_edit_scenario = True
            user.can_delete_scenario = True
        else:
            user.can_edit_user = False
            user.can_delete_user = False
            user.can_edit_scenario = False
            user.can_delete_scenario = False

        user.save()
        return Response({'status': 'İzinler güncellendi'})

@csrf_exempt
@api_view(['POST'])
def login_view(request):
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response({'error': 'Kullanıcı adı ve şifre gereklidir'}, status=400)

    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        UserActivity.objects.create(user=user, login_time=timezone.now())

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        response_data = {
            'message': 'Login successful',
            'user': UserSerializer(user).data,
            'permissions': {
                'can_edit_user': user.can_edit_user,
                'can_delete_user': user.can_delete_user,
                'can_edit_scenario': user.can_edit_scenario,
                'can_delete_scenario': user.can_delete_scenario
            },
            'access': access_token
        }
        return Response(response_data, status=200)
    else:
        print(f"Invalid credentials: username={username}, password={password}")
        return Response({'error': 'Invalid credentials'}, status=400)

@csrf_exempt
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    user = request.user
    if user.is_authenticated:
        user_activity = UserActivity.objects.filter(user=user).order_by('-login_time').first()
        if user_activity:
            user_activity.logout_time = timezone.now()
            user_activity.save()
        logout(request)
        tokens = OutstandingToken.objects.filter(user=user)
        for token in tokens:
            BlacklistedToken.objects.create(token=token)
        return Response({'message': 'Logout successful'}, status=200)
    else:
        return Response({'error': 'User not authenticated'}, status=400)

@csrf_exempt
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    user = request.user
    current_password = request.data.get('current_password')
    new_password = request.data.get('new_password')
    confirm_new_password = request.data.get('confirm_new_password')

    if not check_password(current_password, user.password):
        return Response({'error': 'Mevcut şifre yanlış'}, status=status.HTTP_400_BAD_REQUEST)

    if new_password != confirm_new_password:
        return Response({'error': 'Yeni şifreler eşleşmiyor'}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(new_password)
    user.save()
    return Response({'message': 'Şifre başarıyla değiştirildi'}, status=status.HTTP_200_OK)
