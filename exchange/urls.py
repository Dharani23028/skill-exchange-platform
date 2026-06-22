from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('search/', views.search_users, name='search'),
    path('users/<int:user_id>/', views.user_detail, name='user_detail'),
    path('requests/', views.requests_view, name='requests'),
    path('requests/send/<int:user_id>/', views.send_request, name='send_request'),
    path('requests/<int:request_id>/accept/', views.accept_request, name='accept_request'),
    path('requests/<int:request_id>/reject/', views.reject_request, name='reject_request'),
    path('chat/<int:request_id>/', views.chat_view, name='chat'),
    path('video/<int:request_id>/', views.video_call, name='video_call'),
    path('video/<int:request_id>/signal/', views.video_signal, name='video_signal'),
    path('booking/<int:request_id>/', views.booking_view, name='booking'),
    path('booking/<int:booking_id>/complete/', views.complete_session, name='complete_session'),
    path('credits/', views.credits_view, name='credits'),
]
