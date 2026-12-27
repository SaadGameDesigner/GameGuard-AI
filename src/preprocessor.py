"""Small, inspectable English gaming-chat normalization rules."""

import re
import unicodedata


# Match complete tokens. Add only expansions suitable for standalone chat.
ABBREVIATIONS = {
    "gg": "good game", "wp": "well played", "glhf": "good luck have fun",
    "afk": "away from keyboard", "brb": "be right back", "nt": "nice try",
    "ggwp": "good game well played",
}
ABBREVIATION = re.compile(r"\b(?:" + "|".join(map(re.escape, ABBREVIATIONS)) + r")\b", re.I)

# Each pattern recognizes one known spelling, including its word boundaries.
WORD_RULES = (
    (r"\bst\*pid\b", "stupid", "symbol substitution"),
    (r"\bst0pid\b", "stupid", "number substitution"),
    (r"\b1diot\b", "idiot", "number substitution"),
    (r"\bstu{3,}pid\b", "stupid", "repeated letter"),
    (r"\bi d i o t\b", "idiot", "spaced word"),
)


def expand_abbreviation(match):
    """Look up the entire matched word, so GG and gg have the same meaning."""
    word = match.group(0).lower()
    return ABBREVIATIONS[word]


def preprocess(message: str) -> tuple[str, list[str]]:
    """Return normalized text and the ordered list of operations that changed it."""
    if not isinstance(message, str):
        raise ValueError("Enter a non-empty text message.")
    operations = []
    text = unicodedata.normalize("NFC", message)
    if text != message:
        operations.append("Unicode NFC")
    # Remove zero-width space, soft hyphen and BOM. Keep emoji joiners.
    visible = text
    for character in ("\u200b", "\u00ad", "\ufeff"):
        visible = visible.replace(character, "")
    if visible != text:
        operations.append("invisible formatting")
    text = " ".join(visible.split())
    if text != visible:
        operations.append("whitespace")
    if not text:
        raise ValueError("Enter a non-empty text message.")
    # subn returns the new text and the number of replacements.
    for pattern, replacement, operation in WORD_RULES:
        text, count = re.subn(pattern, replacement, text, flags=re.I)
        if count and operation not in operations:
            operations.append(operation)
    text, count = ABBREVIATION.subn(expand_abbreviation, text)
    if count:
        operations.append("gaming abbreviation")
    return text, operations
