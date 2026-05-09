from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from django.db.models import Avg, Count, Q
from django.utils import timezone
from ..models import ChatMessage
from tickets.models import Ticket


class PerformanceMetrics:
    """Track and analyze chatbot performance metrics"""
    
    def __init__(self):
        self.response_time_threshold = 5.0  # seconds
        self.satisfaction_threshold = 0.8
    
    def get_chatbot_metrics(self, days: int = 30) -> Dict:
        """Get comprehensive chatbot performance metrics"""
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        # Filter messages in date range
        messages = ChatMessage.objects.filter(
            created_at__range=[start_date, end_date]
        )
        
        metrics = {
            'total_conversations': messages.values('user').distinct().count(),
            'total_messages': messages.count(),
            'average_response_time': self._calculate_response_time(messages),
            'intent_distribution': self._get_intent_distribution(messages),
            'user_satisfaction': self._calculate_satisfaction(messages),
            'resolution_rate': self._calculate_resolution_rate(messages),
            'escalation_rate': self._calculate_escalation_rate(messages),
            'daily_usage': self._get_daily_usage(messages),
            'top_issues': self._get_top_issues(messages),
            'performance_score': 0.0
        }
        
        # Calculate overall performance score
        metrics['performance_score'] = self._calculate_performance_score(metrics)
        
        return metrics
    
    def _calculate_response_time(self, messages) -> float:
        """Calculate average response time (simulated - in real implementation, track actual response times)"""
        # For demo purposes, we'll simulate response times
        # In production, you'd track actual response times in the database
        total_messages = messages.count()
        if total_messages == 0:
            return 0.0
        
        # Simulate response times based on message complexity
        simulated_times = []
        for msg in messages:
            # Longer messages take longer to process
            complexity_factor = min(len(msg.message) / 100, 3.0)
            base_time = 1.5  # Base response time
            simulated_time = base_time + (complexity_factor * 0.5)
            simulated_times.append(simulated_time)
        
        return sum(simulated_times) / len(simulated_times)
    
    def _get_intent_distribution(self, messages) -> Dict:
        """Get distribution of different intents"""
        from .intent_recognition import IntentRecognizer
        
        recognizer = IntentRecognizer()
        intent_counts = {}
        total_messages = messages.count()
        
        for msg in messages:
            intent, _ = recognizer.extract_intent(msg.message)
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        # Convert to percentages
        distribution = {}
        for intent, count in intent_counts.items():
            distribution[intent] = (count / total_messages * 100) if total_messages > 0 else 0
        
        return distribution
    
    def _calculate_satisfaction(self, messages) -> float:
        """Calculate user satisfaction (simulated)"""
        # In production, you'd have user feedback/ratings
        # For demo, we'll simulate based on response patterns
        total_messages = messages.count()
        if total_messages == 0:
            return 0.0
        
        # Simulate satisfaction based on message patterns
        satisfied_count = 0
        for msg in messages:
            # Check for positive indicators
            if any(word in msg.message.lower() for word in ['thanks', 'thank you', 'good', 'great', 'helpful']):
                satisfied_count += 1
            # Check for negative indicators
            elif any(word in msg.message.lower() for word in ['not working', 'bad', 'terrible', 'frustrated']):
                satisfied_count -= 0.5
        
        # Normalize to 0-1 scale
        satisfaction = (satisfied_count + total_messages) / (2 * total_messages)
        return max(0, min(1, satisfaction))
    
    def _calculate_resolution_rate(self, messages) -> float:
        """Calculate issue resolution rate"""
        # Check how many conversations led to ticket creation (escalation)
        total_conversations = messages.values('user').distinct().count()
        if total_conversations == 0:
            return 0.0
        
        # Count unique users who created tickets after chat
        users_with_tickets = set()
        for msg in messages:
            # Check if user created ticket after this message
            tickets_after = Ticket.objects.filter(
                user=msg.user,
                created_at__gt=msg.created_at,
                created_at__lte=msg.created_at + timedelta(hours=1)
            )
            if tickets_after.exists():
                users_with_tickets.add(msg.user.id)
        
        escalation_count = len(users_with_tickets)
        resolution_rate = (total_conversations - escalation_count) / total_conversations
        return resolution_rate
    
    def _calculate_escalation_rate(self, messages) -> float:
        """Calculate escalation rate to human agents"""
        total_conversations = messages.values('user').distinct().count()
        if total_conversations == 0:
            return 0.0
        
        # Count escalations (messages that led to ticket creation)
        escalations = 0
        for msg in messages:
            tickets_after = Ticket.objects.filter(
                user=msg.user,
                created_at__gt=msg.created_at,
                created_at__lte=msg.created_at + timedelta(hours=1)
            )
            if tickets_after.exists():
                escalations += 1
                break  # Count one escalation per conversation
        
        return escalations / total_conversations
    
    def _get_daily_usage(self, messages) -> List[Dict]:
        """Get daily usage statistics"""
        daily_stats = {}
        
        for msg in messages:
            date = msg.created_at.date()
            if date not in daily_stats:
                daily_stats[date] = {'messages': 0, 'users': set()}
            daily_stats[date]['messages'] += 1
            daily_stats[date]['users'].add(msg.user.id)
        
        # Convert to list format
        usage_data = []
        for date, stats in sorted(daily_stats.items()):
            usage_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'messages': stats['messages'],
                'unique_users': len(stats['users'])
            })
        
        return usage_data
    
    def _get_top_issues(self, messages) -> List[Dict]:
        """Get most common issues discussed"""
        from .intent_recognition import IntentRecognizer
        
        recognizer = IntentRecognizer()
        issue_counts = {}
        
        for msg in messages:
            intent, _ = recognizer.extract_intent(msg.message)
            if intent not in ['greeting', 'farewell', 'unknown']:
                issue_counts[intent] = issue_counts.get(intent, 0) + 1
        
        # Sort by frequency and return top 5
        top_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return [{'issue': issue, 'count': count} for issue, count in top_issues]
    
    def _calculate_performance_score(self, metrics: Dict) -> float:
        """Calculate overall performance score (0-100)"""
        score = 0.0
        
        # Response time score (30% weight)
        avg_time = metrics['average_response_time']
        time_score = max(0, 100 - (avg_time - 1.0) * 20)  # 1s = 100, 6s = 0
        score += time_score * 0.3
        
        # Satisfaction score (25% weight)
        satisfaction_score = metrics['user_satisfaction'] * 100
        score += satisfaction_score * 0.25
        
        # Resolution rate score (25% weight)
        resolution_score = metrics['resolution_rate'] * 100
        score += resolution_score * 0.25
        
        # Escalation rate score (20% weight) - lower is better
        escalation_penalty = metrics['escalation_rate'] * 100
        escalation_score = max(0, 100 - escalation_penalty)
        score += escalation_score * 0.2
        
        return round(score, 2)
    
    def get_user_metrics(self, user, days: int = 30) -> Dict:
        """Get metrics for a specific user"""
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        messages = ChatMessage.objects.filter(
            user=user,
            created_at__range=[start_date, end_date]
        )
        
        return {
            'total_messages': messages.count(),
            'avg_messages_per_day': messages.count() / days,
            'most_common_intent': self._get_user_main_intent(messages),
            'ticket_conversion': self._get_user_ticket_conversion(messages, user),
            'satisfaction_estimate': self._estimate_user_satisfaction(messages)
        }
    
    def _get_user_main_intent(self, messages) -> str:
        """Get the most common intent for a user"""
        from .intent_recognition import IntentRecognizer
        
        recognizer = IntentRecognizer()
        intent_counts = {}
        
        for msg in messages:
            intent, _ = recognizer.extract_intent(msg.message)
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        return max(intent_counts.items(), key=lambda x: x[1])[0] if intent_counts else 'unknown'
    
    def _get_user_ticket_conversion(self, messages, user) -> float:
        """Get ticket conversion rate for user"""
        user_tickets = Ticket.objects.filter(user=user).count()
        return user_tickets / max(messages.count(), 1)
    
    def _estimate_user_satisfaction(self, messages) -> str:
        """Estimate user satisfaction level"""
        positive_indicators = 0
        negative_indicators = 0
        
        for msg in messages:
            message_lower = msg.message.lower()
            if any(word in message_lower for word in ['thanks', 'good', 'great', 'helpful', 'solved']):
                positive_indicators += 1
            elif any(word in message_lower for word in ['not working', 'bad', 'frustrated', 'issue']):
                negative_indicators += 1
        
        if positive_indicators > negative_indicators * 1.5:
            return 'High'
        elif positive_indicators > negative_indicators:
            return 'Medium'
        else:
            return 'Low'
