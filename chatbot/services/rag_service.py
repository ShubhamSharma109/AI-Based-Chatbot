from .ai_service import ask_openrouter

from ..models import KnowledgeBase





def build_prompt(question: str, user) -> str:

    # retrieve relevant knowledge base entries

    entries = KnowledgeBase.objects.filter(content__icontains=question)[:5]

    context = ""

    if entries.exists():

        context += "Here are some relevant articles from our knowledge base:\n"

        for ent in entries:

            context += f"- {ent.title}: {ent.content}\n"

    context += f"\nUser question: {question}\n"

    context += "You are a helpful assistant for a IT support system. If you cannot solve, suggest creating a ticket or checking ticket status."

    # context += "Please answer as an IT support assistant. If you cannot solve, suggest creating a ticket or checking ticket status."

    return context





def ask_ai(question: str, user):

    prompt = build_prompt(question, user)

    return ask_openrouter(prompt)

