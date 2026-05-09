import re
from typing import Dict, Tuple
from django.contrib.auth.models import User
from tickets.models import Ticket

class IntentRecognizer:
    """Natural Language Processing for Intent Recognition"""
    
    INTENT_PATTERNS = {
        'password_reset': [
            r'(?i)(reset|change|new|forgot).*password',
            r'(?i)password.*reset|change|new|forgot',
            r'(?i)can\'?t.*login|access|sign',
            r'(?i)locked.*out.*account'
        ],
        'ticket_status': [
            r'(?i)(status|check|track).*ticket',
            r'(?i)ticket.*status|update|progress',
            r'(?i)what.*happening.*ticket',
            r'(?i)my.*ticket'
        ],
        'create_ticket': [
            r'(?i)(create|open|new|file).*ticket',
            r'(?i)(report|raise|submit).*issue|problem',
            r'(?i)need.*help|support|assistance',
            r'(?i)(software|hardware|system).*not.*working'
        ],
        'software_troubleshooting': [
            r'(?i)(software|app|application).*not.*working',
            r'(?i)(error|crash|freeze|slow)',
            r'(?i)(install|uninstall|update).*software',
            r'(?i)(windows|office|adobe).*issue'
        ],
        'hardware_troubleshooting': [
            r'(?i)(computer|laptop|pc).*not.*working',
            r'(?i)(printer|monitor|keyboard|mouse).*issue',
            r'(?i)(hardware|device).*problem',
            r'(?i)(internet|wifi|network).*not.*working'
        ],
        'account_issue': [
            r'(?i)(account|profile|user).*issue|problem',
            r'(?i)(login|signin|authentication).*problem',
            r'(?i)(access|permission).*denied|issue',
            r'(?i)(username|email).*not.*working'
        ],
        'greeting': [
            r'(?i)(hi|hello|hey|good morning|good afternoon)',
            r'(?i)(how are you|how do you do)',
            r'(?i)(greetings|welcome)'
        ],
        'farewell': [
            r'(?i)(bye|goodbye|see you|farewell)',
            r'(?i)(thank you|thanks|thx)',
            r'(?i)(have a good day|take care)'
        ],
        'it_support': [
            r'(?i)(it|information technology).*support|help',
            r'(?i)(technical|tech).*support|assistance',
            r'(?i)(computer|laptop|pc).*help|issue|problem',
            r'(?i)(software|hardware|system).*help|support',
            r'(?i)(network|internet|wifi).*problem|issue',
            r'(?i)(server|database).*issue|problem',
            r'(?i)(email|outlook|gmail).*not.*working',
            r'(?i)(microsoft|windows|office).*help|support',
            r'(?i)(printer|scanner|monitor).*issue|problem',
            r'(?i)(vpn|remote|desktop).*connection|access',
            r'(?i)(backup|data|storage).*problem|issue',
            r'(?i)(security|virus|malware).*protection|scan',
            r'(?i)(update|upgrade|install).*software|system',
            r'(?i)(slow|performance|speed).*computer|system',
            r'(?i)(crash|freeze|hang).*application|system',
            r'(?i)(error|message|warning).*popup|display',
            r'(?i)(file|document|folder).*not.*opening|found',
            r'(?i)(password|login|account).*reset|change|issue',
            r'(?i)help.*with.*(computer|laptop|pc|software|hardware)',
            r'(?i)problem.*with.*(computer|laptop|pc|software|hardware)',
            r'(?i)issue.*with.*(computer|laptop|pc|software|hardware)',
            r'(?i)need.*help.*with.*(computer|laptop|pc|software|hardware)',
            r'(?i)can.*you.*help.*me.*with.*(computer|laptop|pc|software|hardware)',
            r'(?i)(computer|laptop|pc|software|hardware|system|device).*not.*working|broken|failed',
            r'(?i)(computer|laptop|pc|software|hardware|system|device).*broken|damaged|faulty'
        ]
    }
    
    def __init__(self):
        self.confidence_threshold = 0.25
    
    def extract_intent(self, message: str) -> Tuple[str, float]:
        """Extract intent and confidence score from user message"""
        message = message.strip()
        
        for intent, patterns in self.INTENT_PATTERNS.items():
            matches = 0
            total_patterns = len(patterns)
            
            for pattern in patterns:
                if re.search(pattern, message):
                    matches += 1
            
            confidence = matches / total_patterns if total_patterns > 0 else 0
            if confidence >= self.confidence_threshold:
                return intent, confidence
        
        return 'unknown', 0.0
    
    def extract_entities(self, message: str, intent: str) -> Dict:
        """Extract relevant entities based on intent"""
        entities = {}
        
        if intent == 'password_reset':
            # Extract email patterns
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, message)
            if emails:
                entities['email'] = emails[0]
        
        elif intent == 'ticket_status':
            # Extract ticket numbers
            ticket_pattern = r'\b(TICKET|Ticket|ticket)?\s*#?(\d+)\b'
            tickets = re.findall(ticket_pattern, message)
            if tickets:
                entities['ticket_id'] = tickets[0][1]
        
        elif intent in ['software_troubleshooting', 'hardware_troubleshooting']:
            # Extract software/hardware names
            software_keywords = ['windows', 'office', 'excel', 'word', 'powerpoint', 
                               'adobe', 'photoshop', 'chrome', 'firefox', 'safari']
            hardware_keywords = ['printer', 'monitor', 'keyboard', 'mouse', 'laptop', 
                               'desktop', 'cpu', 'ram', 'hard drive']
            
            message_lower = message.lower()
            entities['software'] = [kw for kw in software_keywords if kw in message_lower]
            entities['hardware'] = [kw for kw in hardware_keywords if kw in message_lower]
        
        return entities
    
    def get_contextual_info(self, user: User, intent: str, entities: Dict) -> Dict:
        """Get contextual information based on user and intent"""
        context = {}
        
        if intent == 'ticket_status':
            if 'ticket_id' in entities:
                try:
                    ticket = Ticket.objects.get(id=entities['ticket_id'], user=user)
                    context['ticket'] = ticket
                except Ticket.DoesNotExist:
                    context['ticket'] = None
            else:
                # Get latest ticket
                latest_ticket = Ticket.objects.filter(user=user).order_by('-created_at').first()
                context['latest_ticket'] = latest_ticket
        
        elif intent == 'create_ticket':
            # Get user's recent tickets to avoid duplicates
            recent_tickets = Ticket.objects.filter(
                user=user, 
                created_at__days=7
            ).order_by('-created_at')[:5]
            context['recent_tickets'] = recent_tickets
        
        return context
