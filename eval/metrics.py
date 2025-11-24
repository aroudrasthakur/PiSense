from typing import Dict


def coherence_score(response: str) -> float:
    """Placeholder coherence scoring: higher is better (0..1)."""
    # TODO: replace with a learned metric
    if not response:
        return 0.0
    sentences = response.split('.')
    return min(1.0, 0.1 * len([s for s in sentences if s.strip()]))


def factual_consistency(response: str, context: str = "") -> float:
    """Naive factual consistency: penalize numbers if context doesn't match.

    Placeholder implementation.
    """
    return 0.5


def emotional_alignment(response: str, target_emotion: str = "neutral") -> float:
    """Naive emotional alignment metric returning 0..1.

    TODO: call an LLM judge or a small classifier.
    """
    return 0.5


def score_response(response: str, context: str = "") -> Dict[str, float]:
    return {
        "coherence": coherence_score(response),
        "factual": factual_consistency(response, context),
        "emotion_align": emotional_alignment(response),
    }
