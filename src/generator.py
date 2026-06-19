import json
from google import genai
from google.genai import types

from src.config import GEMINI_API_KEY, GEMINI_MODEL
from src.escalator import should_escalate, generate_handoff_json


def filter_relevant_chunks(context_chunks: list) -> list:
    """
    Keeps only chunks from the best matching source.
    Example: if service_status.txt has the best score, final answer uses only service_status.txt.
    """
    if not context_chunks:
        return []

    best_chunk = max(context_chunks, key=lambda chunk: chunk.get("score", 0.0))
    best_source = best_chunk.get("source")

    same_source_chunks = [
        chunk for chunk in context_chunks
        if chunk.get("source") == best_source
    ]

    return same_source_chunks


def build_context_text(context_chunks: list) -> str:
    if not context_chunks:
        return "No knowledge-base context found."

    context_parts = []

    for chunk in context_chunks:
        source = chunk.get("source", "unknown")
        score = chunk.get("score", 0.0)
        text = chunk.get("text", "")

        context_parts.append(
            f"Source: {source} | Score: {score}\n{text}"
        )

    return "\n\n---\n\n".join(context_parts)


def fallback_response(user_query: str, persona: str, context_chunks: list) -> str:
    """
    Backup response generator.
    This works even without a Gemini API key.
    """
    relevant_chunks = filter_relevant_chunks(context_chunks)
    context_text = build_context_text(relevant_chunks)

    if persona == "Technical Expert":
        return f"""
Based on the retrieved support documentation, here is the technical guidance:

Recommended technical next steps:
1. Verify the exact error code and endpoint being used.
2. Confirm the Authorization header, token, payload format, and production environment.
3. If the issue is related to 401 Unauthorized, check whether the API token is missing, expired, or incorrectly formatted.
4. If the issue continues, collect request ID, timestamp, endpoint, and logs before escalation.

Relevant knowledge-base context:
{context_text}
"""

    if persona == "Business Executive":
        return f"""
Summary:
The issue appears to be related to service performance or operational reliability.

Business impact:
This may affect uptime, workflow continuity, and customer-facing operations.

Recommended next action:
1. Check whether there is an active service incident.
2. Share the current known impact with stakeholders.
3. Avoid giving an exact resolution time unless it is confirmed.
4. Collect affected region, timestamp, and error details for the support team.

Relevant knowledge-base context:
{context_text}
"""

    return f"""
I understand how frustrating this must be. Let us work through it step by step.

Please try these actions:
1. Follow the related help steps from the support guide below.
2. Check the most common cause mentioned in the documentation.
3. Try the recommended fix.
4. If the issue still continues, contact support with the exact error message and time of the issue.

Relevant help information:
{context_text}
"""


def generate_adaptive_response(user_query: str, persona: str, context_chunks: list) -> dict:
    escalation_required, escalation_reason = should_escalate(user_query, context_chunks)

    if escalation_required:
        handoff_json = generate_handoff_json(
            user_query=user_query,
            persona=persona,
            context_chunks=context_chunks,
            reason=escalation_reason
        )

        return {
            "escalated": True,
            "response": (
                "I understand this needs careful attention. "
                "I am escalating this to a human support specialist so they can review it safely and accurately."
            ),
            "handoff_json": handoff_json
        }

    relevant_chunks = filter_relevant_chunks(context_chunks)

    if not GEMINI_API_KEY or "paste_your_gemini_api_key_here" in GEMINI_API_KEY:
        return {
            "escalated": False,
            "response": fallback_response(user_query, persona, relevant_chunks),
            "handoff_json": None
        }

    if persona == "Technical Expert":
        persona_instruction = """
You are a Senior Technical Support Engineer.
Give precise technical steps, include configuration details when available, and keep the answer grounded in the provided context.
"""
    elif persona == "Business Executive":
        persona_instruction = """
You are a concise Client Relations Director.
Give a short business-focused response with impact, next action, and timeline only if the timeline exists in the context.
"""
    else:
        persona_instruction = """
You are an empathetic Customer Support Specialist.
Start with a brief reassuring sentence, then provide simple step-by-step instructions without heavy technical jargon.
"""

    context_text = build_context_text(relevant_chunks)

    system_instruction = f"""
{persona_instruction}

Critical rules:
- Use only the provided knowledge-base context.
- Do not invent policies, timelines, prices, or guarantees.
- If the context is insufficient, say that a human support specialist should review it.

Knowledge-base context:
{context_text}
"""

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=user_query,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.2
            )
        )

        return {
            "escalated": False,
            "response": response.text,
            "handoff_json": None
        }

    except Exception as error:
        return {
            "escalated": False,
            "response": fallback_response(user_query, persona, relevant_chunks) + f"\n\nNote: Gemini failed, fallback response used. Error: {str(error)}",
            "handoff_json": None
        }


if __name__ == "__main__":
    sample_query = "Our operational uptime is decreasing."

    sample_chunks = [
        {
            "text": "Service Outage: If customers report downtime or degraded performance, check the service status page first.",
            "source": "service_status.txt",
            "score": 0.75,
            "chunk_index": 0
        },
        {
            "text": "Password reset guide content.",
            "source": "password_reset_guide.pdf",
            "score": 0.25,
            "chunk_index": 1
        }
    ]

    result = generate_adaptive_response(
        user_query=sample_query,
        persona="Business Executive",
        context_chunks=sample_chunks
    )

    print(json.dumps(result, indent=2))
