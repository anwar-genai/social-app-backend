"""
URL configuration for the core app.
"""
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.api_info, name='api_info'),
    path('health/', views.health_check, name='health_check'),
]
