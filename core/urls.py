from django.urls import path
from . import api

urlpatterns = [
    # Authentication
    path('auth/login/', api.login, name='api-login'),
    path('auth/register/', api.register, name='api-register'),
    path('auth/logout/', api.logout, name='api-logout'),
    
    # User
    path('user/profile/', api.user_profile, name='api-user-profile'),
    
    # Chat
    path('chat/message/', api.chat_message, name='api-chat-message'),
    path('chat/history/', api.chat_history, name='api-chat-history'),
    path('chat/sessions/', api.chat_sessions, name='api-chat-sessions'),
    path('chat/sessions/create/', api.create_chat_session, name='api-create-chat-session'),
]
