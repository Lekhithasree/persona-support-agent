import json
from google import genai
from google.genai import types

from src.config import GEMINI_API_KEY, GEMINI_MODEL, PERSONAS


def fallback_classifier(user_message: str) -> dict:
    """
    Simple backup classifier.
    This helps the app work even before adding a real Gemini API key.
    """
    message = user_message.lower()

    technical_words = [
        "api", "token", "header", "401", "403", "500", "logs",
        "database", "integration", "endpoint", "config", "authentication",
        "server", "payload", "json", "sdk"
    ]

    executive_words = [
        "business", "revenue", "roi", "uptime", "sla", "timeline",
        "impact", "operations", "executive", "priority", "risk"
    ]

    frustrated_words = [
        "angry", "frustrated", "urgent", "immediately", "not working",
        "nothing is loading", "issue", "problem", "demand", "refund",
        "hour", "again", "!"
    ]

    if any(word in message for word in executive_words):
        return {
            "persona": "Business Executive",
            "confidence": 0.75,
            "reasoning": "The message focuses on business impact, timeline, priority, or operational concerns."
        }

    if any(word in message for word in technical_words):
        return {
            "persona": "Technical Expert",
            "confidence": 0.80,
            "reasoning": "The message contains technical vocabulary such as APIs, logs, tokens, endpoints, or error codes."
        }

    if any(word in message for word in frustrated_words):
        return {
            "persona": "Frustrated User",
            "confidence": 0.75,
            "reasoning": "The message shows urgency, dissatisfaction, or emotional frustration."
        }

    return {
        "persona": "Frustrated User",
        "confidence": 0.50,
        "reasoning": "Defaulted to Frustrated User because the message does not clearly match technical or executive intent."
    }


def classify_customer_persona(user_message: str) -> dict:
    """
    Classifies a customer message into:
    Technical Expert, Frustrated User, or Business Executive.
    """

    if not GEMINI_API_KEY or "paste_your_gemini_api_key_here" in GEMINI_API_KEY:
        return fallback_classifier(user_message)

    client = genai.Client(api_key=GEMINI_API_KEY)

    system_instruction = """
You are an advanced customer support persona classification engine.

Classify the incoming customer message into exactly one of these personas:

1. Technical Expert:
   - Uses technical words
   - Mentions APIs, logs, tokens, headers, configs, integrations, databases, error codes

2. Frustrated User:
   - Shows anger, urgency, dissatisfaction, repeated issue, emotional language
   - May use words like urgent, not working, immediately, refund, demand, stuck

3. Business Executive:
   - Focuses on business impact, uptime, SLA, revenue, operations, timeline, risk, priority

Return only valid JSON.
"""

    response_schema = {
        "type": "OBJECT",
        "properties": {
            "persona": {
                "type": "STRING",
                "enum": PERSONAS
            },
            "confidence": {
                "type": "NUMBER"
            },
            "reasoning": {
                "type": "STRING"
            }
        },
        "required": ["persona", "confidence", "reasoning"]
    }

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=response_schema,
                temperature=0.1
            )
        )

        return json.loads(response.text)

    except Exception as error:
        backup = fallback_classifier(user_message)
        backup["reasoning"] = backup["reasoning"] + f" Gemini failed, fallback used. Error: {str(error)}"
        return backup


if __name__ == "__main__":
    test_message = "Our production API key stopped working with a 401 Unauthorized error. Please check the logs."
    result = classify_customer_persona(test_message)
    print(json.dumps(result, indent=2))
