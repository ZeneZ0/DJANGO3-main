from django.urls import path
from . import views
from . import api # Import module for functional views
from .api import (
    ComponentTypeList, ManufacturerList, ComponentList, PCConfigurationList,
    BuildRequestList, BuildRequestDetail, UserList,
    ComponentTypeCreate, ManufacturerCreate, ComponentCreate, PCConfigurationCreate
)

urlpatterns = [
    # HTML pages
    path('', views.home_page, name='home'),
    path('about/', views.about_page, name='about'),
    
    # Публичные API (чтение)
    path('component-types/', ComponentTypeList.as_view(), name='componenttype-list'),
    path('manufacturers/', ManufacturerList.as_view(), name='manufacturer-list'),
    path('components/', ComponentList.as_view(), name='component-list'),
    path('configurations/', PCConfigurationList.as_view(), name='pcconfiguration-list'),
    
    # API для заявок (требуют аутентификации)
    path('build-requests/', BuildRequestList.as_view(), name='buildrequest-list'),
    path('build-requests/<int:pk>/', BuildRequestDetail.as_view(), name='buildrequest-detail'),
    
    # Админские API (создание)
    path('management/component-types/', ComponentTypeCreate.as_view(), name='componenttype-create'),
    path('management/manufacturers/', ManufacturerCreate.as_view(), name='manufacturer-create'),
    path('management/components/', ComponentCreate.as_view(), name='component-create'),
    path('management/configurations/', PCConfigurationCreate.as_view(), name='pcconfiguration-create'),
    
    # Пользователи (только для админа)
    path('management/users/', UserList.as_view(), name='user-list'),

    # Auth
    path('auth/login/', api.login_view, name='login'),
    path('auth/logout/', api.logout_view, name='logout'),
    path('auth/user/', api.user_info_view, name='user_info'),
    
    # Stats
    path('stats/', api.dashboard_stats_view, name='stats'),
]