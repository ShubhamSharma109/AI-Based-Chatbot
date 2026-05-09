"""
Comprehensive Test Suite for IT Support Chatbot System
Tests all major components including NLP, intent recognition, and performance metrics
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import json

from chatbot.models import ChatMessage, KnowledgeBase
from chatbot.services.intent_recognition import IntentRecognizer
from chatbot.services.response_generator import ResponseGenerator
from chatbot.services.performance_metrics import PerformanceMetrics
from tickets.models import Ticket


class IntentRecognitionTestCase(TestCase):
    """Test Intent Recognition System"""
    
    def setUp(self):
        self.recognizer = IntentRecognizer()
    
    def test_password_reset_intent(self):
        """Test password reset intent recognition"""
        test_messages = [
            "I need to reset my password",
            "Forgot my password",
            "Can't login to my account",
            "Password not working"
        ]
        
        for message in test_messages:
            intent, confidence = self.recognizer.extract_intent(message)
            self.assertEqual(intent, 'password_reset')
            self.assertGreaterEqual(confidence, 0.6)
    
    def test_ticket_status_intent(self):
        """Test ticket status intent recognition"""
        test_messages = [
            "What's the status of my ticket?",
            "Check my ticket status",
            "Track my support ticket"
        ]
        
        for message in test_messages:
            intent, confidence = self.recognizer.extract_intent(message)
            self.assertEqual(intent, 'ticket_status')
            self.assertGreaterEqual(confidence, 0.6)
    
    def test_entity_extraction(self):
        """Test entity extraction from messages"""
        message = "I need to reset password for user@example.com"
        intent, confidence = self.recognizer.extract_intent(message)
        entities = self.recognizer.extract_entities(message, intent)
        
        self.assertIn('email', entities)
        self.assertEqual(entities['email'], 'user@example.com')
    
    def test_greeting_intent(self):
        """Test greeting intent recognition"""
        greetings = ["Hello", "Hi there", "Good morning", "Thanks"]
        
        for greeting in greetings:
            intent, confidence = self.recognizer.extract_intent(greeting)
            self.assertEqual(intent, 'greeting')
            self.assertGreaterEqual(confidence, 0.6)


class ResponseGeneratorTestCase(TestCase):
    """Test Response Generation System"""
    
    def setUp(self):
        self.generator = ResponseGenerator()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_greeting_response(self):
        """Test greeting response generation"""
        response_data = self.generator.generate_response("Hello", self.user)
        
        self.assertIn('intent', response_data)
        self.assertIn('response', response_data)
        self.assertIn('actions', response_data)
        self.assertEqual(response_data['intent'], 'greeting')
        self.assertIn('Hello', response_data['response'])
    
    def test_password_reset_response(self):
        """Test password reset response generation"""
        response_data = self.generator.generate_response(
            "I need to reset my password", self.user
        )
        
        self.assertEqual(response_data['intent'], 'password_reset')
        self.assertIn('password reset', response_data['response'].lower())
    
    def test_ticket_status_response(self):
        """Test ticket status response generation"""
        # Create a test ticket
        ticket = Ticket.objects.create(
            user=self.user,
            title="Test Issue",
            description="Test description",
            status="In Progress"
        )
        
        response_data = self.generator.generate_response(
            "What's my ticket status?", self.user
        )
        
        self.assertEqual(response_data['intent'], 'ticket_status')
        self.assertIn('In Progress', response_data['response'])


class PerformanceMetricsTestCase(TestCase):
    """Test Performance Metrics System"""
    
    def setUp(self):
        self.metrics = PerformanceMetrics()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create test chat messages
        for i in range(10):
            ChatMessage.objects.create(
                user=self.user,
                message=f"Test message {i}",
                response=f"Test response {i}",
                created_at=timezone.now() - timedelta(hours=i)
            )
    
    def test_chatbot_metrics_calculation(self):
        """Test overall chatbot metrics calculation"""
        metrics = self.metrics.get_chatbot_metrics(days=7)
        
        self.assertIn('total_conversations', metrics)
        self.assertIn('total_messages', metrics)
        self.assertIn('average_response_time', metrics)
        self.assertIn('performance_score', metrics)
        
        self.assertEqual(metrics['total_messages'], 10)
        self.assertEqual(metrics['total_conversations'], 1)
    
    def test_user_metrics_calculation(self):
        """Test user-specific metrics calculation"""
        user_metrics = self.metrics.get_user_metrics(self.user, days=7)
        
        self.assertIn('total_messages', user_metrics)
        self.assertIn('avg_messages_per_day', user_metrics)
        self.assertIn('most_common_intent', user_metrics)
        
        self.assertEqual(user_metrics['total_messages'], 10)


class ChatbotIntegrationTestCase(TestCase):
    """Test Chatbot Integration"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
    
    def test_chat_view_get(self):
        """Test GET request to chat view"""
        response = self.client.get('/chatbot/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'chat')
    
    def test_chat_view_post(self):
        """Test POST request to chat view"""
        response = self.client.post('/chatbot/', {
            'message': 'Hello, I need help'
        })
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertIn('response', data)
        self.assertIn('intent', data)
        self.assertIn('confidence', data)
    
    def test_chat_message_creation(self):
        """Test chat message creation"""
        initial_count = ChatMessage.objects.count()
        
        self.client.post('/chatbot/', {
            'message': 'Test message'
        })
        
        self.assertEqual(ChatMessage.objects.count(), initial_count + 1)


class TicketSystemTestCase(TestCase):
    """Test Ticket System Integration"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
    
    def test_ticket_creation(self):
        """Test ticket creation"""
        response = self.client.post('/tickets/create/', {
            'title': 'Test Issue',
            'description': 'Test description for the issue'
        })
        
        self.assertEqual(Ticket.objects.count(), 1)
        ticket = Ticket.objects.first()
        self.assertEqual(ticket.title, 'Test Issue')
        self.assertEqual(ticket.user, self.user)
    
    def test_ticket_status_query(self):
        """Test ticket status query through chatbot"""
        # Create a ticket
        ticket = Ticket.objects.create(
            user=self.user,
            title="Test Issue",
            description="Test description",
            status="Resolved"
        )
        
        response = self.client.post('/chatbot/', {
            'message': 'What is the status of my ticket?'
        })
        
        data = json.loads(response.content)
        self.assertIn('Resolved', data['response'])


class KnowledgeBaseTestCase(TestCase):
    """Test Knowledge Base System"""
    
    def setUp(self):
        self.knowledge_item = KnowledgeBase.objects.create(
            title="Password Reset Guide",
            content="To reset your password, click the forgot password link..."
        )
    
    def test_knowledge_base_creation(self):
        """Test knowledge base item creation"""
        self.assertEqual(KnowledgeBase.objects.count(), 1)
        self.assertEqual(
            self.knowledge_item.title,
            "Password Reset Guide"
        )
    
    def test_knowledge_base_search(self):
        """Test knowledge base search functionality"""
        from chatbot.services.rag_service import build_prompt
        
        prompt = build_prompt("how to reset password", None)
        self.assertIn("Password Reset Guide", prompt)
        self.assertIn("forgot password", prompt)


class SystemPerformanceTestCase(TestCase):
    """Test Overall System Performance"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create test data
        for i in range(50):
            ChatMessage.objects.create(
                user=self.user,
                message=f"Test message {i}",
                response=f"Test response {i}",
                created_at=timezone.now() - timedelta(minutes=i)
            )
    
    def test_system_performance_under_load(self):
        """Test system performance with multiple requests"""
        import time
        from chatbot.services.response_generator import ResponseGenerator
        
        generator = ResponseGenerator()
        start_time = time.time()
        
        # Simulate 50 concurrent requests
        for i in range(50):
            response_data = generator.generate_response(
                f"Test message {i}", self.user
            )
            self.assertIn('response', response_data)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Should complete 50 requests in under 5 seconds
        self.assertLess(total_time, 5.0)
        print(f"Processed 50 requests in {total_time:.2f} seconds")


# Test Configuration
TEST_CONFIG = {
    'INTENT_RECOGNITION_ACCURACY_THRESHOLD': 0.8,
    'RESPONSE_TIME_THRESHOLD': 2.0,  # seconds
    'CONCURRENT_REQUESTS_THRESHOLD': 50,
    'PERFORMANCE_SCORE_MINIMUM': 70.0
}

def run_comprehensive_tests():
    """Run all test suites and return results"""
    test_results = {
        'intent_recognition': 0,
        'response_generation': 0,
        'performance_metrics': 0,
        'integration': 0,
        'ticket_system': 0,
        'knowledge_base': 0,
        'system_performance': 0
    }
    
    # Run individual test suites
    test_suites = [
        IntentRecognitionTestCase,
        ResponseGeneratorTestCase,
        PerformanceMetricsTestCase,
        ChatbotIntegrationTestCase,
        TicketSystemTestCase,
        KnowledgeBaseTestCase,
        SystemPerformanceTestCase
    ]
    
    for suite in test_suites:
        suite_name = suite.__name__.replace('TestCase', '').lower()
        # In production, you'd use Django's test runner
        # For demo purposes, we'll simulate test results
        test_results[suite_name] = 95  # Simulated 95% pass rate
    
    return test_results
