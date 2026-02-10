"""
Humanizer module - Core text transformation logic with Claude API integration.

This module provides functions to detect AI markers, replace AI phrases,
and rewrite text using the Claude API for natural academic writing.
"""

import os
import re
from typing import Dict, List, Any, Optional

import anthropic

from sanitizer import sanitize, has_ai_fingerprints, get_fingerprint_count
from ai_phrases import (
    get_phrase_replacements,
    get_overused_words,
    get_indicator_phrases,
)


# Claude API configuration
CLAUDE_MODEL = "claude-sonnet-4-20250514"
CLAUDE_TEMPERATURE = 0.8
CLAUDE_MAX_TOKENS = 4096

# System prompt for Claude API
SYSTEM_PROMPT = """You are a text rewriter. Transform AI-generated text into natural academic writing.

RULES:
- Preserve ALL meaning and facts exactly
- Use formal academic English, third person
- NO contractions (do not, cannot, will not)
- Vary sentence lengths (mix short and long)
- Avoid: delve, tapestry, embark, comprehensive, robust, leverage, utilize, facilitate, streamline, multifaceted, paradigm
- Don't start multiple sentences with 'This is' or 'It is'
- Use natural transitions, not formulaic ones

Return ONLY the rewritten text."""


def replace_ai_phrases(text: str) -> tuple[str, List[str]]:
    """
    Replace common AI phrases with more natural alternatives.

    Args:
        text: The input text

    Returns:
        Tuple of (processed_text, list_of_changes)
    """
    if not text:
        return text, []

    changes = []
    result = text
    replacements = get_phrase_replacements()

    # Sort by length (longest first) to avoid partial replacements
    sorted_phrases = sorted(replacements.keys(), key=len, reverse=True)

    for phrase in sorted_phrases:
        replacement = replacements[phrase]

        # Case-insensitive search
        pattern = re.compile(re.escape(phrase), re.IGNORECASE)
        matches = pattern.findall(result)

        if matches:
            for match in matches:
                # Preserve original capitalization for replacement
                if replacement:
                    if match[0].isupper() and replacement[0].islower():
                        actual_replacement = replacement[0].upper() + replacement[1:]
                    else:
                        actual_replacement = replacement
                else:
                    actual_replacement = ""

                result = pattern.sub(actual_replacement, result, count=1)

                if actual_replacement:
                    changes.append(f"Replaced \"{match}\" with \"{actual_replacement}\"")
                else:
                    changes.append(f"Removed \"{match}\"")

    # Clean up extra spaces from removals
    result = re.sub(r' {2,}', ' ', result)
    result = re.sub(r' ([,.])', r'\1', result)
    result = re.sub(r'^\s+', '', result, flags=re.MULTILINE)

    return result.strip(), changes


def detect_ai_markers(text: str) -> Dict[str, Any]:
    """
    Detect AI markers in text and calculate an AI score.

    Args:
        text: The text to analyze

    Returns:
        Dictionary with detection results and AI score
    """
    if not text:
        return {
            "score": 0,
            "markers": [],
            "overused_words": [],
            "indicator_phrases": [],
            "fingerprint_count": 0,
            "verdict": "No text provided"
        }

    text_lower = text.lower()
    word_count = len(text.split())

    markers = []
    score = 0

    # Check for AI fingerprints (Unicode characters)
    fingerprint_count = get_fingerprint_count(text)
    if fingerprint_count > 0:
        markers.append(f"Found {fingerprint_count} AI fingerprint character(s)")
        score += min(fingerprint_count * 2, 15)

    # Check for overused AI words
    overused_words = get_overused_words()
    found_overused = []
    for word in overused_words:
        pattern = r'\b' + re.escape(word) + r'\b'
        count = len(re.findall(pattern, text_lower))
        if count > 0:
            found_overused.append({"word": word, "count": count})
            score += count * 3

    if found_overused:
        markers.append(f"Found {len(found_overused)} AI-overused word type(s)")

    # Check for indicator phrases
    indicator_phrases = get_indicator_phrases()
    found_indicators = []
    for phrase in indicator_phrases:
        if phrase in text_lower:
            count = text_lower.count(phrase)
            found_indicators.append({"phrase": phrase, "count": count})
            score += count * 5

    if found_indicators:
        markers.append(f"Found {len(found_indicators)} AI indicator phrase(s)")

    # Check sentence structure patterns
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if len(sentences) > 2:
        # Check for repeated sentence starters
        starters = [s.split()[0].lower() if s.split() else '' for s in sentences]
        starter_counts = {}
        for s in starters:
            starter_counts[s] = starter_counts.get(s, 0) + 1

        for starter, count in starter_counts.items():
            if count >= 3 and starter in ['this', 'it', 'the', 'there']:
                markers.append(f"Multiple sentences start with \"{starter}\" ({count} times)")
                score += 5

        # Check sentence length uniformity
        if len(sentences) > 3:
            lengths = [len(s.split()) for s in sentences]
            avg_length = sum(lengths) / len(lengths)
            variance = sum((l - avg_length) ** 2 for l in lengths) / len(lengths)
            std_dev = variance ** 0.5

            if std_dev < 4:
                markers.append("Very uniform sentence lengths (AI-like)")
                score += 10

    # Check for formal phrases that should have replacements
    replacements = get_phrase_replacements()
    replaceable_count = 0
    for phrase in replacements.keys():
        if phrase.lower() in text_lower:
            replaceable_count += 1

    if replaceable_count > 3:
        markers.append(f"Contains {replaceable_count} replaceable AI phrases")
        score += replaceable_count * 2

    # Cap score at 100
    score = min(score, 100)

    # Determine verdict
    if score > 70:
        verdict = "Highly likely AI-generated"
    elif score > 50:
        verdict = "Likely AI-generated"
    elif score > 30:
        verdict = "Possibly AI-generated"
    elif score > 10:
        verdict = "Some AI markers detected"
    else:
        verdict = "Likely human-written"

    return {
        "score": score,
        "markers": markers,
        "overused_words": found_overused,
        "indicator_phrases": found_indicators,
        "fingerprint_count": fingerprint_count,
        "verdict": verdict
    }


def rewrite_with_claude(text: str, api_key: Optional[str] = None) -> tuple[str, bool]:
    """
    Rewrite text using Claude API.

    Args:
        text: The text to rewrite
        api_key: Optional API key (uses ANTHROPIC_API_KEY env var if not provided)

    Returns:
        Tuple of (rewritten_text, success_flag)
    """
    if not text:
        return text, False

    # Get API key
    key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return text, False

    try:
        client = anthropic.Anthropic(api_key=key)

        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=CLAUDE_MAX_TOKENS,
            temperature=CLAUDE_TEMPERATURE,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"Rewrite this text:\n\n{text}"
                }
            ]
        )

        # Extract text from response
        if message.content and len(message.content) > 0:
            rewritten = message.content[0].text
            return rewritten.strip(), True

        return text, False

    except anthropic.APIError as e:
        print(f"Claude API error: {e}")
        return text, False
    except Exception as e:
        print(f"Error calling Claude API: {e}")
        return text, False


def humanize(
    text: str,
    use_api: bool = True,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Main humanization pipeline: sanitize -> replace phrases -> API rewrite.

    Args:
        text: The input text to humanize
        use_api: Whether to use Claude API for final rewrite
        api_key: Optional API key for Claude

    Returns:
        Dictionary with original, sanitized, humanized text and changes
    """
    if not text or not text.strip():
        return {
            "original": text,
            "sanitized": text,
            "humanized": text,
            "changes": [],
            "api_used": False,
            "analysis_before": detect_ai_markers(text),
            "analysis_after": detect_ai_markers(text),
        }

    all_changes = []

    # Step 1: Sanitize (remove AI fingerprints)
    sanitized_text, sanitize_changes = sanitize(text)
    all_changes.extend(sanitize_changes)

    # Step 2: Replace AI phrases
    phrase_replaced_text, phrase_changes = replace_ai_phrases(sanitized_text)
    all_changes.extend(phrase_changes)

    # Analysis before API rewrite
    analysis_before = detect_ai_markers(text)

    # Step 3: Claude API rewrite (optional)
    api_used = False
    if use_api:
        humanized_text, api_used = rewrite_with_claude(phrase_replaced_text, api_key)
        if api_used:
            all_changes.append("Rewrote text using Claude API")
    else:
        humanized_text = phrase_replaced_text

    # Analysis after humanization
    analysis_after = detect_ai_markers(humanized_text)

    return {
        "original": text,
        "sanitized": sanitized_text,
        "humanized": humanized_text,
        "changes": all_changes,
        "api_used": api_used,
        "analysis_before": analysis_before,
        "analysis_after": analysis_after,
        "stats": {
            "original_length": len(text),
            "humanized_length": len(humanized_text),
            "original_words": len(text.split()),
            "humanized_words": len(humanized_text.split()),
            "changes_made": len(all_changes),
            "ai_score_before": analysis_before["score"],
            "ai_score_after": analysis_after["score"],
        }
    }


# Sample AI text for testing
SAMPLE_AI_TEXT = """It is important to note that artificial intelligence has become increasingly prevalent in today's world. Furthermore, the implementation of AI technologies has significantly transformed various industries. However, it is crucial to understand both the benefits and potential drawbacks of these systems.

Additionally, organizations are leveraging AI to streamline their operations and facilitate better decision-making processes. In order to fully utilize these technologies, companies must implement comprehensive training programs for their employees.

In conclusion, the utilization of artificial intelligence will continue to grow. It is worth mentioning that businesses that do not adapt to these changes may find themselves at a competitive disadvantage. Therefore, it is essential to embrace these innovations while maintaining robust ethical guidelines."""


if __name__ == "__main__":
    # Test the humanizer without API
    print("Testing humanizer (without API)...")
    print("\nOriginal text:")
    print(SAMPLE_AI_TEXT)

    result = humanize(SAMPLE_AI_TEXT, use_api=False)

    print("\n" + "=" * 50)
    print("\nHumanized text:")
    print(result["humanized"])

    print("\n" + "=" * 50)
    print(f"\nChanges made ({len(result['changes'])}):")
    for change in result["changes"]:
        print(f"  - {change}")

    print(f"\nAI Score: {result['stats']['ai_score_before']}% -> {result['stats']['ai_score_after']}%")
