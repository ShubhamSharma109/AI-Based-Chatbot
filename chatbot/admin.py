from django.contrib import admin
from .models import ChatMessage, KnowledgeBase

admin.site.register(ChatMessage)
admin.site.register(KnowledgeBase)
