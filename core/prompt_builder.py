from typing import List


def system_template(system_text: str) -> str:
    return f"System: {system_text}\n\n"


def instruction_template(instruction: str) -> str:
    return f"User: {instruction}\n\n"


def context_block(contexts: List[str]) -> str:
    if not contexts:
        return ""
    assembled = "\n--- Retrieved Context ---\n"
    for i, c in enumerate(contexts, 1):
        assembled += f"[{i}] {c}\n"
    assembled += "\n"
    return assembled


def build_prompt(system: str, instruction: str, context: List[str]) -> str:
    """Combine system, retrieved context, and instruction into a single prompt.

    Keep this small and easy to change for experiments.
    """
    parts = [system_template(system), context_block(context), instruction_template(instruction)]
    return "".join(parts)
