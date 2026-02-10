"""
Sanitizer module - Remove AI fingerprints from text.

This module cleans text by removing or replacing various Unicode characters
and formatting issues commonly found in AI-generated text.
"""

import re
from typing import Tuple, List


# Zero-width characters to remove
ZERO_WIDTH_CHARS = {
    '\u200b': 'zero-width space',
    '\u200c': 'zero-width non-joiner',
    '\u200d': 'zero-width joiner',
    '\ufeff': 'byte order mark',
    '\u2060': 'word joiner',
}

# Quote replacements (curly to straight)
QUOTE_REPLACEMENTS = {
    '\u201c': '"',  # Left double quote
    '\u201d': '"',  # Right double quote
    '\u2018': "'",  # Left single quote
    '\u2019': "'",  # Right single quote
    '\u00ab': '"',  # Left-pointing double angle quote
    '\u00bb': '"',  # Right-pointing double angle quote
}

# Dash replacements
DASH_REPLACEMENTS = {
    '\u2014': ' - ',  # Em-dash
    '\u2013': '-',    # En-dash
    '\u2012': '-',    # Figure dash
    '\u2015': ' - ',  # Horizontal bar
}

# Other character replacements
OTHER_REPLACEMENTS = {
    '\u00a0': ' ',    # Non-breaking space
    '\u2026': '...',  # Ellipsis character
    '\u00b7': '-',    # Middle dot
    '\u2022': '-',    # Bullet point
    '\u2212': '-',    # Minus sign
}


def sanitize(text: str) -> Tuple[str, List[str]]:
    """
    Remove AI fingerprints and normalize text.

    Args:
        text: The input text to sanitize

    Returns:
        Tuple of (sanitized_text, list_of_changes)
    """
    if not text:
        return text, []

    changes = []
    result = text

    # Remove zero-width characters
    for char, name in ZERO_WIDTH_CHARS.items():
        count = result.count(char)
        if count > 0:
            result = result.replace(char, '')
            changes.append(f"Removed {count} {name}(s)")

    # Replace curly quotes with straight quotes
    for char, replacement in QUOTE_REPLACEMENTS.items():
        count = result.count(char)
        if count > 0:
            result = result.replace(char, replacement)
            char_name = {
                '\u201c': 'left double quote',
                '\u201d': 'right double quote',
                '\u2018': 'left single quote',
                '\u2019': 'right single quote',
                '\u00ab': 'left angle quote',
                '\u00bb': 'right angle quote',
            }.get(char, 'curly quote')
            changes.append(f"Replaced {count} {char_name}(s)")

    # Replace dashes
    for char, replacement in DASH_REPLACEMENTS.items():
        count = result.count(char)
        if count > 0:
            result = result.replace(char, replacement)
            char_name = {
                '\u2014': 'em-dash',
                '\u2013': 'en-dash',
                '\u2012': 'figure dash',
                '\u2015': 'horizontal bar',
            }.get(char, 'special dash')
            changes.append(f"Replaced {count} {char_name}(es)")

    # Replace other special characters
    for char, replacement in OTHER_REPLACEMENTS.items():
        count = result.count(char)
        if count > 0:
            result = result.replace(char, replacement)
            char_name = {
                '\u00a0': 'non-breaking space',
                '\u2026': 'ellipsis character',
                '\u00b7': 'middle dot',
                '\u2022': 'bullet point',
                '\u2212': 'minus sign',
            }.get(char, 'special character')
            changes.append(f"Replaced {count} {char_name}(s)")

    # Fix multiple spaces to single space
    original_len = len(result)
    result = re.sub(r' {2,}', ' ', result)
    if len(result) < original_len:
        changes.append("Normalized multiple spaces")

    # Fix multiple newlines (more than 2 consecutive)
    original_len = len(result)
    result = re.sub(r'\n{3,}', '\n\n', result)
    if len(result) < original_len:
        changes.append("Normalized excessive line breaks")

    # Trim trailing whitespace from lines
    lines = result.split('\n')
    trimmed_lines = [line.rstrip() for line in lines]
    if lines != trimmed_lines:
        result = '\n'.join(trimmed_lines)
        changes.append("Trimmed trailing whitespace")

    return result.strip(), changes


def has_ai_fingerprints(text: str) -> bool:
    """
    Check if text contains common AI fingerprints.

    Args:
        text: The text to check

    Returns:
        True if AI fingerprints are detected
    """
    if not text:
        return False

    # Check for zero-width characters
    for char in ZERO_WIDTH_CHARS:
        if char in text:
            return True

    # Check for curly quotes
    for char in QUOTE_REPLACEMENTS:
        if char in text:
            return True

    # Check for special dashes
    for char in DASH_REPLACEMENTS:
        if char in text:
            return True

    # Check for non-breaking spaces
    if '\u00a0' in text:
        return True

    return False


def get_fingerprint_count(text: str) -> int:
    """
    Count the number of AI fingerprints in text.

    Args:
        text: The text to analyze

    Returns:
        Total count of AI fingerprints
    """
    if not text:
        return 0

    count = 0

    all_chars = (
        list(ZERO_WIDTH_CHARS.keys()) +
        list(QUOTE_REPLACEMENTS.keys()) +
        list(DASH_REPLACEMENTS.keys()) +
        ['\u00a0', '\u2026']
    )

    for char in all_chars:
        count += text.count(char)

    return count
