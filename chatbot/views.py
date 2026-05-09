from django.shortcuts import render, redirect
from django.utils import timezone
from datetime import timedelta

from django.contrib.auth.decorators import login_required, user_passes_test

from django.core.paginator import Paginator

from .services.rag_service import ask_ai
from .services.intent_recognition import IntentRecognizer
from .services.response_generator import ResponseGenerator
from .services.performance_metrics import PerformanceMetrics

from .models import ChatMessage, KnowledgeBase

from tickets.models import Ticket

from django.http import JsonResponse





def is_admin(user):

    return user.is_staff





@login_required
def chat_view(request):
    response_generator = ResponseGenerator()
    performance_metrics = PerformanceMetrics()
    
    if request.method == 'POST':
        message = request.POST.get('message')
        response_text = None
        
        print(f"DEBUG: Received POST request with message: {message}")
        print(f"DEBUG: User: {request.user}")
        
        try:
            # Use enhanced response generation with intent recognition
            response_data = response_generator.generate_response(message, request.user)
            response_text = response_data['response']
            
            # Store additional data for analytics
            ChatMessage.objects.create(
                user=request.user, 
                message=message, 
                response=response_text
            )
            
            print(f"DEBUG: Generated response: {response_text}")
            print(f"DEBUG: Intent detected: {response_data['intent']} (confidence: {response_data['confidence']:.2f})")
            
            # Return enhanced JSON response for AJAX requests
            return JsonResponse({
                'response': response_text,
                'intent': response_data['intent'],
                'confidence': response_data['confidence'],
                'actions': response_data['actions']
            })
            
        except Exception as e:
            # Return error response
            print(f"DEBUG: Error occurred: {e}")
            return JsonResponse({'error': str(e)}, status=500)
    
    # GET request - render the chat page
    chat_history = ChatMessage.objects.filter(user=request.user).order_by('created_at')
    
    # Get user metrics for display
    user_metrics = performance_metrics.get_user_metrics(request.user, days=30)
    
    return render(request, 'chatbot/chatbot.html', {
        'chat_history': chat_history,
        'user_metrics': user_metrics
    })





@login_required

@user_passes_test(is_admin)

def manage_kb(request):

    if request.method == 'POST':

        title = request.POST.get('title')

        content = request.POST.get('content')

        KnowledgeBase.objects.create(title=title, content=content)

        return redirect('chatbot:manage_kb')

    entries = KnowledgeBase.objects.all()

    return render(request, 'chatbot/manage_kb.html', {'entries': entries})





@login_required

@user_passes_test(is_admin)

def chatbot_logs_users(request):
    # Get all users who have chat messages
    users_with_chats = ChatMessage.objects.values_list('user', flat=True).distinct()
    users = []
    
    for user_id in users_with_chats:
        from django.contrib.auth.models import User
        user = User.objects.get(id=user_id)
        chat_count = ChatMessage.objects.filter(user=user).count()
        last_chat = ChatMessage.objects.filter(user=user).order_by('-created_at').first()
        
        users.append({
            'user': user,
            'chat_count': chat_count,
            'last_chat': last_chat
        })
    
    # Sort users by last chat time
    users.sort(key=lambda x: x['last_chat'].created_at if x['last_chat'] else None, reverse=True)
    
    # Pagination
    paginator = Paginator(users, 10)  # Show 10 users per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'chatbot/logs_users.html', {'page_obj': page_obj})


@login_required

@user_passes_test(is_admin)

def chatbot_user_chats(request, user_id):
    from django.contrib.auth.models import User
    user = User.objects.get(id=user_id)
    chats = ChatMessage.objects.filter(user=user).order_by('-created_at')
    
    return render(request, 'chatbot/user_chats.html', {
        'user': user,
        'chats': chats
    })


@login_required

@user_passes_test(is_admin)

def chatbot_logs(request):

    logs = ChatMessage.objects.all().order_by('-created_at')

    return render(request, 'chatbot/logs.html', {'logs': logs})


@login_required

@user_passes_test(is_admin)

def performance_analytics(request):
    """Display comprehensive chatbot performance analytics"""
    performance_metrics = PerformanceMetrics()
    
    # Get metrics for all time periods
    metrics_today = performance_metrics.get_chatbot_metrics(days=1)
    metrics_7_days = performance_metrics.get_chatbot_metrics(days=7)
    metrics_30_days = performance_metrics.get_chatbot_metrics(days=30)
    metrics_365_days = performance_metrics.get_chatbot_metrics(days=365)
    
    # Get data for different time periods
    def get_period_data(days):
        messages = ChatMessage.objects.filter(created_at__gte=timezone.now() - timedelta(days=days))
        return {
            'daily_usage': performance_metrics._get_daily_usage(messages),
            'top_issues': performance_metrics._get_top_issues(messages)
        }
    
    data_today = get_period_data(1)
    data_7_days = get_period_data(7)
    data_30_days = get_period_data(30)
    data_365_days = get_period_data(365)
    
    context = {
        'metrics_today': metrics_today,
        'metrics_7_days': metrics_7_days,
        'metrics_30_days': metrics_30_days,
        'metrics_365_days': metrics_365_days,
        'data_today': data_today,
        'data_7_days': data_7_days,
        'data_30_days': data_30_days,
        'data_365_days': data_365_days,
    }
    
    return render(request, 'chatbot/performance_analytics.html', context)

