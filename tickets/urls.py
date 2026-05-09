from django.urls import path
from . import views

app_name = 'tickets'

urlpatterns = [
    path('create/', views.create_ticket, name='create_ticket'),
    path('my/', views.user_tickets, name='user_tickets'),
    path('all/', views.all_tickets, name='all_tickets'),
    path('update/<int:ticket_id>/', views.update_ticket, name='update_ticket'),
    path('close/<int:ticket_id>/', views.close_ticket, name='close_ticket'),
]
