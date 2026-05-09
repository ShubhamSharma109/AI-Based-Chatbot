import os
import requests
from django.conf import settings


def ask_openrouter(prompt: str) -> str:
    api_key = settings.OPENROUTER_API_KEY
    if not api_key:
        return "Error: API key not configured."

    # use root domain path since api.openrouter.ai DNS isn't resolving
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    data = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
    }

    try:
        response = requests.post(url, json=data, headers=headers, timeout=10)
        # record status/text on non-200 to aid debugging
        if response.status_code != 200:
            return f"AI service returned {response.status_code}: {response.text[:200]}"
        if not response.text:
            return "Error contacting AI service: empty response"
        try:
            result = response.json()
        except ValueError as e:
            return f"Error parsing AI response (non-json): {response.text[:200]}"
        # typical response parsing based on OpenAI style
        return result.get('choices', [])[0].get('message', {}).get('content', '')
    except requests.exceptions.RequestException as e:
        # network/HTTP errors
        return f"Error contacting AI service: {e}"
