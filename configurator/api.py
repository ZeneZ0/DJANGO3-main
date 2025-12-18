# configurator/api.py
from rest_framework import generics, permissions
from django.contrib.auth.models import User
from .models import ComponentType, Manufacturer, Component, PCConfiguration, BuildRequest
from .serializers import (
    ComponentTypeSerializer, ManufacturerSerializer, ComponentSerializer,
    PCConfigurationSerializer, BuildRequestSerializer, UserSerializer
)

# Публичные API (доступны всем)
class ComponentTypeList(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    queryset = ComponentType.objects.all()
    serializer_class = ComponentTypeSerializer

class ManufacturerList(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer

class ComponentList(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    queryset = Component.objects.all()
    serializer_class = ComponentSerializer

class PCConfigurationList(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    queryset = PCConfiguration.objects.all()
    serializer_class = PCConfigurationSerializer

# API требующие аутентификации
class BuildRequestList(generics.ListCreateAPIView):
    serializer_class = BuildRequestSerializer
    
    def get_queryset(self):
        # Пользователи видят только свои заявки
        qs = BuildRequest.objects.all()
        
        if self.request.user.is_superuser:
            # Для суперюзера добавляем возможность фильтрации по пользователю
            user_id = self.request.query_params.get('user_id')
            if user_id:
                qs = qs.filter(user_id=user_id)
        else:
            # Обычные пользователи видят только свое
            qs = qs.filter(user=self.request.user)
            
        return qs

class BuildRequestDetail(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BuildRequestSerializer
    
    def get_queryset(self):
        qs = BuildRequest.objects.all()
        
        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
            
        return qs

# Админские API (только для суперпользователей)
class ComponentTypeCreate(generics.CreateAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = ComponentType.objects.all()
    serializer_class = ComponentTypeSerializer

class ManufacturerCreate(generics.CreateAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer

class ComponentCreate(generics.CreateAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = Component.objects.all()
    serializer_class = ComponentSerializer

class PCConfigurationCreate(generics.CreateAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = PCConfiguration.objects.all()
    serializer_class = PCConfigurationSerializer

# Auth Views
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods
import json

@ensure_csrf_cookie
@require_http_methods(["POST"])
def login_view(request):
    data = json.loads(request.body)
    username = data.get('username')
    password = data.get('password')
    user = authenticate(username=username, password=password)
    
    if user is not None:
        login(request, user)
        return JsonResponse({'status': 'ok', 'user': {'username': user.username, 'is_superuser': user.is_superuser}})
    return JsonResponse({'status': 'error', 'message': 'Invalid credentials'}, status=401)

@require_http_methods(["POST"])
def logout_view(request):
    logout(request)
    return JsonResponse({'status': 'ok'})

@ensure_csrf_cookie
@require_http_methods(["GET"])
def user_info_view(request):
    if request.user.is_authenticated:
        return JsonResponse({
            'is_authenticated': True,
            'username': request.user.username,
            'is_superuser': request.user.is_superuser
        })
    return JsonResponse({'is_authenticated': False})

@ensure_csrf_cookie
@require_http_methods(["GET"])
def dashboard_stats_view(request):
    from django.db.models import Count, Avg
    
    # Filter requests based on permissions
    requests_qs = BuildRequest.objects.all()
    if not request.user.is_superuser:
        requests_qs = requests_qs.filter(user=request.user)
    
    stats = {
        'users_count': User.objects.count(),
        'requests_count': requests_qs.count(),
        'components_count': Component.objects.count(),
        'configs_count': PCConfiguration.objects.count(),
        'avg_request_budget': requests_qs.aggregate(Avg('budget'))['budget__avg'] or 0,
        'avg_component_price': Component.objects.aggregate(Avg('price'))['price__avg'] or 0,
    }
    return JsonResponse(stats)

class UserList(generics.ListAPIView):
    permission_classes = [permissions.IsAdminUser]
    queryset = User.objects.all()
    serializer_class = UserSerializer