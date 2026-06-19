import json
from datetime import datetime

from src.config import RETRIEVAL_CONFIDENCE_THRESHOLD


SENSITIVE_KEYWORDS = [
    "refund",
    "duplicate charge",
    "charged twice",
    "billing dispute",
    "legal",
    "lawsuit",
    "account ownership",
    "delete my account",
    "data deletion",
    "privacy concern",
    "unauthorized payment",
    "fraud",
    "cancel immediately"
]


def detect_sensitive_issue(user_query: str) -> bool:
    """
    Detects whether the customer message contains sensitive topics
    that should be escalated to a human support specialist.
    """
    query = user_query.lower()

    for keyword in SENSITIVE_KEYWORDS:
        if keyword in query:
            return True

    return False


def get_best_retrieval_score(context_chunks: list) -> float:
    """
    Finds the highest retrieval score from the retrieved chunks.
    """
    if not context_chunks:
        return 0.0

    return max(chunk.get("score", 0.0) for chunk in context_chunks)


def should_escalate(user_query: str, context_chunks: list) -> tuple:
    """
    Decides whether the conversation should be escalated.
    Returns:
    - escalation_required: bool
    - escalation_reason: str
    """
    best_score = get_best_retrieval_score(context_chunks)

    if detect_sensitive_issue(user_query):
        return True, "Sensitive issue detected. Human support review required."

    if best_score < RETRIEVAL_CONFIDENCE_THRESHOLD:
        return True, "Low retrieval confidence. Knowledge base does not contain enough reliable information."

    return False, "No escalation required."


def generate_handoff_json(user_query: str, persona: str, context_chunks: list, reason: str) -> dict:
    """
    Generates structured JSON for human support handoff.
    """
    best_score = get_best_retrieval_score(context_chunks)

    handoff_data = {
        "handoff_required": True,
        "created_at": datetime.now().isoformat(),
        "customer_persona": persona,
        "escalation_reason": reason,
        "customer_issue_summary": user_query,
        "retrieval_confidence": best_score,
        "retrieved_sources": [
            {
                "source": chunk.get("source"),
                "score": chunk.get("score"),
                "chunk_index": chunk.get("chunk_index")
            }
            for chunk in context_chunks
        ],
        "recommended_human_action": (
            "Review the customer's issue, verify account or billing details if needed, "
            "and respond with a confirmed resolution path."
        )
    }

    return handoff_data


if __name__ == "__main__":
    test_query = "My billing statement has unexpected duplicate charges. I demand an immediate refund!"

    test_chunks = [
        {
            "source": "billing_policy.txt",
            "score": 0.72,
            "chunk_index": 0
        }
    ]

    escalate, reason = should_escalate(test_query, test_chunks)

    print("Escalate:", escalate)
    print("Reason:", reason)

    if escalate:
        handoff = generate_handoff_json(
            user_query=test_query,
            persona="Frustrated User",
            context_chunks=test_chunks,
            reason=reason
        )

        print(json.dumps(handoff, indent=2))
