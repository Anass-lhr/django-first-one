from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.index, name='index'),
    path('<str:room_name>/', views.room, name='room'),
    path('users/', views.user_list, name='user_list'),
    path('private/<int:user_id>/', views.private_chat, name='private_chat'),
]