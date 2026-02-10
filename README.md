# AI Text Humanizer

A web application that transforms AI-generated text to make it sound more natural and human-written.

## Features

- **AI Phrase Detection & Replacement**: Removes or replaces common AI "tells" like "It's important to note", "Furthermore", "In conclusion", etc.
- **Special Character Fixing**: Replaces non-breaking spaces, curly quotes, em-dashes, and other Unicode characters with standard ASCII equivalents
- **Contraction Addition**: Converts formal phrases like "do not" to "don't", "it is" to "it's"
- **Vocabulary Simplification**: Replaces complex words like "utilize" with simpler alternatives like "use"
- **Sentence Structure Variation**: Breaks up long sentences and varies sentence beginnings
- **Human Touches**: Optionally adds casual language and natural filler words
- **AI Score Detection**: Estimates the "AI probability" before and after humanization

## Tech Stack

- **Backend**: Python with Flask
- **Frontend**: HTML/CSS/JavaScript (no frameworks)
- **Processing**: Stateless (no database required)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Inson_Project
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Paste your AI-generated text into the input area

4. Adjust options as needed:
   - **Intensity**: Light / Medium / Heavy - controls how aggressively AI phrases are replaced
   - **Add contractions**: Converts formal phrases to contractions
   - **Add casual language**: Adds informal touches like filler words
   - **Fix special characters**: Normalizes Unicode characters
   - **Simplify vocabulary**: Replaces complex words with simpler alternatives
   - **Break long sentences**: Splits sentences over 30 words

5. Click "Humanize" to transform the text

6. Copy the humanized text using the "Copy" button

## API Endpoints

### POST /humanize

Humanize AI-generated text.

**Request:**
```json
{
  "text": "Your AI-generated text here",
  "intensity": "medium",
  "add_contractions": true,
  "add_casual": false,
  "fix_chars": true,
  "simplify": true,
  "break_sentences": true
}
```

**Response:**
```json
{
  "original": "Original text",
  "humanized": "Humanized text",
  "changes": ["List of changes made"],
  "stats": {
    "original_length": 500,
    "humanized_length": 450,
    "changes_made": 15,
    "ai_score_before": 75,
    "ai_score_after": 32
  }
}
```

### POST /analyze

Analyze text for AI probability without humanizing.

**Request:**
```json
{
  "text": "Text to analyze"
}
```

**Response:**
```json
{
  "score": 65,
  "factors": {
    "ai_phrase_density": 2.5,
    "sentence_uniformity": "high (AI-like)",
    "contractions": "few (AI-like)"
  },
  "verdict": "Possibly AI"
}
```

### GET /sample

Get sample AI text for testing.

### GET /health

Health check endpoint.

## Project Structure

```
Inson_Project/
├── app.py                 # Flask server
├── humanizer.py           # Core text transformation logic
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── templates/
│   └── index.html         # Main page template
└── static/
    ├── css/
    │   └── style.css      # Application styles
    └── js/
        └── app.js         # Frontend JavaScript
```

## Keyboard Shortcuts

- **Ctrl/Cmd + Enter**: Humanize text
- **Ctrl/Cmd + Shift + C**: Copy humanized output

## Sample AI Text

The application includes a sample AI text for testing. Click "Load Sample" to try it out.

## License

MIT License
