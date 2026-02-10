"""
AI Text Humanizer - Flask Backend Server

This module provides the web API for the text humanizer application.
"""

import os
from flask import Flask, render_template, request, jsonify
from humanizer import humanize, detect_ai_markers, SAMPLE_AI_TEXT
from sanitizer import sanitize

app = Flask(__name__)


@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')


@app.route('/humanize', methods=['POST'])
def humanize_text():
    """
    Humanize AI-generated text.

    Request JSON:
        - text: The text to humanize (required)
        - use_api: Whether to use Claude API (default: True)
        - api_key: Optional API key (uses env var if not provided)

    Returns JSON:
        - original: Original text
        - sanitized: Text after sanitization
        - humanized: Final humanized text
        - changes: List of changes made
        - api_used: Whether Claude API was used
        - analysis_before: AI analysis before humanization
        - analysis_after: AI analysis after humanization
        - stats: Statistics about the transformation
    """
    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({
                "error": "Missing required field: text"
            }), 400

        text = data.get('text', '')

        if not text.strip():
            return jsonify({
                "error": "Text cannot be empty"
            }), 400

        if len(text) > 50000:
            return jsonify({
                "error": "Text exceeds maximum length of 50,000 characters"
            }), 400

        # Get options
        use_api = data.get('use_api', True)
        api_key = data.get('api_key') or os.environ.get('ANTHROPIC_API_KEY')

        # Run humanization pipeline
        result = humanize(text, use_api=use_api, api_key=api_key)

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "error": f"An error occurred: {str(e)}"
        }), 500


@app.route('/analyze', methods=['POST'])
def analyze_text():
    """
    Analyze text for AI markers and calculate AI score.

    Request JSON:
        - text: The text to analyze (required)

    Returns JSON:
        - score: AI probability score (0-100)
        - markers: List of detected AI markers
        - overused_words: AI-overused words found
        - indicator_phrases: AI indicator phrases found
        - fingerprint_count: Number of AI fingerprint characters
        - verdict: Human-readable verdict
    """
    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({
                "error": "Missing required field: text"
            }), 400

        text = data.get('text', '')

        if not text.strip():
            return jsonify({
                "error": "Text cannot be empty"
            }), 400

        result = detect_ai_markers(text)

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "error": f"An error occurred: {str(e)}"
        }), 500


@app.route('/sanitize', methods=['POST'])
def sanitize_text():
    """
    Sanitize text by removing AI fingerprints only.

    Request JSON:
        - text: The text to sanitize (required)

    Returns JSON:
        - original: Original text
        - sanitized: Sanitized text
        - changes: List of changes made
    """
    try:
        data = request.get_json()

        if not data or 'text' not in data:
            return jsonify({
                "error": "Missing required field: text"
            }), 400

        text = data.get('text', '')

        if not text.strip():
            return jsonify({
                "error": "Text cannot be empty"
            }), 400

        sanitized, changes = sanitize(text)

        return jsonify({
            "original": text,
            "sanitized": sanitized,
            "changes": changes
        })

    except Exception as e:
        return jsonify({
            "error": f"An error occurred: {str(e)}"
        }), 500


@app.route('/sample', methods=['GET'])
def get_sample():
    """Get sample AI text for testing."""
    return jsonify({
        "text": SAMPLE_AI_TEXT
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "inson-ai-humanizer"
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
