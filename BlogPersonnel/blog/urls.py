from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('post/new/', views.post_create, name='post_create'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/like/<int:pk>', views.like_post, name='like_post'),
    path('post/signaler/<int:pk>', views.signaler_post, name='signaler_post'),
    path('post/modifier/<int:id>', views.Postmodifier.as_view(), name='modifier_post'),
    path('post/supprimer/<int:id>', views.PostSupprimer.as_view(), name='supprimer_post'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/<int:user_id>/', views.profile_view, name='profile_id'),
    path('notification/mark/', views.mark_notifications_as_read, name='mark_notification_as_read'),

    
]
