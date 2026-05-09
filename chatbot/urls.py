from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path('manage-kb/', views.manage_kb, name='manage_kb'),
    path('logs/', views.chatbot_logs, name='logs'),
    path('logs/users/', views.chatbot_logs_users, name='logs_users'),
    path('logs/user/<int:user_id>/', views.chatbot_user_chats, name='user_chats'),
    path('analytics/', views.performance_analytics, name='performance_analytics'),
]
