from typing import Dict, List
from django.contrib.auth.models import User
from tickets.models import Ticket
from .intent_recognition import IntentRecognizer
from .ai_service import ask_openrouter

class ResponseGenerator:
    """Generate contextual responses based on intent and entities"""
    
    def __init__(self):
        self.intent_recognizer = IntentRecognizer()
    
    def generate_response(self, message: str, user: User) -> Dict:
        """Generate appropriate response based on user message"""
        intent, confidence = self.intent_recognizer.extract_intent(message)
        entities = self.intent_recognizer.extract_entities(message, intent)
        context = self.intent_recognizer.get_contextual_info(user, intent, entities)
        
        response_data = {
            'intent': intent,
            'confidence': confidence,
            'entities': entities,
            'response': self._get_intent_response(intent, entities, context, user, message),
            'actions': self._get_suggested_actions(intent, entities, context, user)
        }
        
        return response_data
    
    def _get_intent_response(self, intent: str, entities: Dict, context: Dict, user: User, message: str) -> str:
        """Get response based on detected intent"""
        
        if intent == 'greeting':
            return self._greeting_response(user)
        
        elif intent == 'farewell':
            return self._farewell_response()
        
        elif intent == 'password_reset':
            return self._password_reset_response(entities, user)
        
        elif intent == 'ticket_status':
            return self._ticket_status_response(entities, context, user)
        
        elif intent == 'create_ticket':
            return self._create_ticket_response(entities, context, user)
        
        elif intent == 'software_troubleshooting':
            return self._software_troubleshooting_response(entities, user)
        
        elif intent == 'hardware_troubleshooting':
            return self._hardware_troubleshooting_response(entities, user)
        
        elif intent == 'account_issue':
            return self._account_issue_response(entities, user)
        
        elif intent == 'it_support':
            return self._it_support_response(message, user)
        
        else:
            return self._fallback_response(message, user)
    
    def _greeting_response(self, user: User) -> str:
        """Generate greeting response"""
        greetings = [
            f"Hello {user.username}! I'm here to help with your IT support needs.",
            f"Hi {user.username}! How can I assist you today?",
            f"Welcome {user.username}! What IT issue can I help you with?"
        ]
        
        # Check if user has recent tickets
        recent_tickets = Ticket.objects.filter(user=user).order_by('-created_at')[:3]
        if recent_tickets:
            response = greetings[0] + " I see you have some recent tickets. Would you like to check their status or create a new one?"
        else:
            response = greetings[0] + " I can help you with password resets, software issues, hardware problems, or creating support tickets."
        
        return response
    
    def _farewell_response(self) -> str:
        """Generate farewell response"""
        return "Goodbye! If you need further assistance, feel free to chat again. Have a great day!"
    
    def _password_reset_response(self, entities: Dict, user: User) -> str:
        """Generate password reset response"""
        response = "I can help you reset your password. "
        
        if 'email' in entities:
            response += f"I see you mentioned email: {entities['email']}. "
        
        response += "You can reset your password by clicking the 'Forgot Password?' link on the login page. "
        response += "This will send a secure reset link to your registered email address that's valid for 5 minutes."
        
        return response
    
    def _ticket_status_response(self, entities: Dict, context: Dict, user: User) -> str:
        """Generate ticket status response"""
        if 'ticket' in context and context['ticket']:
            ticket = context['ticket']
            return f"Your ticket #{ticket.id} '{ticket.title}' is currently **{ticket.status}**. "
        elif 'latest_ticket' in context and context['latest_ticket']:
            ticket = context['latest_ticket']
            return f"Your latest ticket #{ticket.id} '{ticket.title}' is currently **{ticket.status}**. "
        else:
            return "You don't have any tickets yet. Would you like to create one?"
    
    def _create_ticket_response(self, entities: Dict, context: Dict, user: User) -> str:
        """Generate create ticket response"""
        if 'recent_tickets' in context and context['recent_tickets']:
            recent = context['recent_tickets'][0]
            return f"I can help you create a new ticket. I notice you recently created a ticket '{recent.title}' on {recent.created_at.strftime('%Y-%m-%d')}. "
        else:
            return "I can help you create a support ticket. Please describe your issue in detail, and I'll guide you through the process."
    
    def _software_troubleshooting_response(self, entities: Dict, user: User) -> str:
        """Generate software troubleshooting response"""
        response = "I can help with software issues. "
        
        if 'software' in entities and entities['software']:
            software_list = ', '.join(entities['software'])
            response += f"I see you're having issues with: {software_list}. "
        
        response += "Common solutions include:\n"
        response += "1. Restart the application\n"
        response += "2. Check for updates\n"
        response += "3. Clear cache and temporary files\n"
        response += "4. Check system requirements\n"
        response += "If the issue persists, I can create a support ticket for you."
        
        return response
    
    def _hardware_troubleshooting_response(self, entities: Dict, user: User) -> str:
        """Generate hardware troubleshooting response"""
        response = "I can help with hardware issues. "
        
        if 'hardware' in entities and entities['hardware']:
            hardware_list = ', '.join(entities['hardware'])
            response += f"I see you're having issues with: {hardware_list}. "
        
        response += "Basic troubleshooting steps:\n"
        response += "1. Check physical connections\n"
        response += "2. Restart the device\n"
        response += "3. Update drivers\n"
        response += "4. Test with another device if possible\n"
        response += "For hardware issues, I recommend creating a support ticket for on-site assistance."
        
        return response
    
    def _account_issue_response(self, entities: Dict, user: User) -> str:
        """Generate account issue response"""
        response = "I can help with account-related issues. "
        
        response += "Common account problems:\n"
        response += "1. Login issues: Try password reset\n"
        response += "2. Access denied: Check with your administrator\n"
        response += "3. Profile updates: Contact IT support\n"
        response += "4. Permission issues: Request access through proper channels"
        
        return response
    
    def _it_support_response(self, message: str, user: User) -> str:
        """Generate response for general IT support questions"""
        try:
            # Use AI service to answer IT-related questions with IT context
            it_prompt = f"As an IT support specialist, please answer this question: {message}. Provide helpful, practical IT advice that would be useful for workplace IT support."
            ai_response = ask_openrouter(it_prompt)
            
            # If AI service returns an error, fall back to a helpful IT support message
            if ai_response.startswith("Error:") or not ai_response.strip():
                return f"I understand you have an IT-related question: '{message}'. I can help you with:\n\n• Password resets and account issues\n• Software and hardware troubleshooting\n• Creating and tracking support tickets\n• Network and connectivity problems\n• General IT support questions\n\nCould you provide more details about your specific issue so I can assist you better?"
            
            # Add IT support context to the AI response
            return f"As your IT support assistant, here's my help: {ai_response}\n\nIf you need specific actions like password resets, creating tickets, or checking ticket status, I can assist with those as well!"
            
        except Exception as e:
            # If anything goes wrong, fall back to a helpful IT support message
            return f"I understand you have an IT-related question: '{message}'. I can help you with:\n\n• Password resets and account issues\n• Software and hardware troubleshooting\n• Creating and tracking support tickets\n• Network and connectivity problems\n• General IT support questions\n\nCould you provide more details about your specific issue so I can assist you better?"
    
    def _fallback_response(self, message: str, user: User) -> str:
        """Generate fallback response for unknown intents using AI service"""
        try:
            # Use AI service to answer general knowledge questions
            ai_response = ask_openrouter(message)
            
            # If AI service returns an error, fall back to the original response
            if ai_response.startswith("Error:") or not ai_response.strip():
                return f"I understand you need help with: '{message}'. I can assist with password resets, ticket status, software/hardware issues, and creating support tickets. Could you please rephrase your request or choose from these options?"
            
            # Add a helpful context prefix to the AI response
            return f"Here's what I can tell you about that: {ai_response}\n\nIf you need IT-specific help like password resets, ticket status, or software/hardware issues, I'm here to assist with those as well!"
            
        except Exception as e:
            # If anything goes wrong, fall back to the original response
            return f"I understand you need help with: '{message}'. I can assist with password resets, ticket status, software/hardware issues, and creating support tickets. Could you please rephrase your request or choose from these options?"
    
    def _get_suggested_actions(self, intent: str, entities: Dict, context: Dict, user: User) -> List[str]:
        """Get suggested actions based on intent"""
        actions = []
        
        if intent == 'password_reset':
            actions = [
                "Go to forgot password page",
                "Check email for reset link",
                "Contact IT support if email not received"
            ]
        
        elif intent == 'ticket_status':
            actions = [
                "View all my tickets",
                "Create new ticket",
                "Contact support agent"
            ]
        
        elif intent == 'create_ticket':
            actions = [
                "Create new ticket now",
                "Browse knowledge base",
                "Check existing tickets"
            ]
        
        elif intent in ['software_troubleshooting', 'hardware_troubleshooting']:
            actions = [
                "Create support ticket",
                "Browse troubleshooting guides",
                "Contact IT support"
            ]
        
        elif intent == 'account_issue':
            actions = [
                "Reset password",
                "Update profile",
                "Contact administrator"
            ]
        
        elif intent == 'greeting':
            actions = [
                "Check ticket status",
                "Create new ticket",
                "Browse knowledge base"
            ]
        
        return actions
