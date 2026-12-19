"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E followed by 3 digits, case-insensitive)
    staff_id_pattern = re.compile(r'\bE\d{3}\b', re.IGNORECASE)
    found_ids = staff_id_pattern.findall(text)
    
    # Check if any found ID differs from the asker's ID (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    return None
