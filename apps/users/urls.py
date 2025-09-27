"""
URL configuration for the users app.
"""
from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('search/', views.UserSearchView.as_view(), name='search'),
    path('stats/', views.user_stats, name='stats'),
    path('<str:username>/', views.UserDetailView.as_view(), name='detail'),
    path('<int:user_id>/follow/', views.FollowActionView.as_view(), name='follow'),
    path('<int:user_id>/followers/', views.FollowListView.as_view(), name='followers'),
]
