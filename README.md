# AI Interview Coach

AI Interview Coach is a Streamlit application that runs a structured, three-question mock interview with Gemini. It supports software engineering, product management, data analytics, marketing, and custom roles.

## Features

- Role selection or custom interview topic
- One behavioral question followed by role-specific questions
- Two-stage candidate-answer safety check
- Structured scoring for clarity, correctness, and completeness
- Passing and final interview summaries
- Session progress and token usage
- Automatic retry for temporary Gemini server errors
- Conversation context trimming to keep requests within the configured token limit

## Architecture

- `app.py` provides the Streamlit UI and session-state integration.
- `coach_engine.py` contains the interview state machine, Gemini client calls, safety checks, function-tool scoring, and summary generation.
- `.env` or the sidebar supplies the Gemini API key.

For detailed design information, see:

- [High-Level Design](docs/HLD.md)
- [Low-Level Design](docs/LLD.md)
- [Solution Design](docs/SOLUTION_DESIGN.md)
- [AI Interview Coach Skill](.agents/skills/ai-interview-coach/SKILL.md)

## Requirements

- Python 3.12 or later
- A valid Gemini API key
- Internet access to the Gemini API

Python dependencies are listed in `requirements.txt`:

- `google-genai`
- `pydantic`
- `streamlit`
- `python-dotenv`

## Setup

1. Create or activate a virtual environment.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies.

   ```powershell
   pip install -r requirements.txt
   ```

3. Configure the API key.

   Create a `.env` file in the project root:

   ```dotenv
   GEMINI_API_KEY=your_api_key_here
   ```

   Alternatively, enter the key in the Streamlit sidebar.

4. Start the application.

   ```powershell
   streamlit run app.py
   ```

5. Open the local URL shown by Streamlit, select a role, and start the interview.

## Interview Flow

1. The application creates an `InterviewSession`.
2. Gemini asks Question 1.
3. The candidate submits an answer.
4. The answer passes local and Gemini-based safety checks.
5. Gemini scores the answer using the `score_answer` function tool.
6. The Pydantic arbiter validates the score.
7. The application displays feedback and asks the next question.
8. After Question 3, the interview closes and calculates the overall result.

The overall result is `PASS` when at least two of the three answers meet the pass threshold.

## Security

- Never commit API keys or real credentials.
- Keep the `.env` file excluded from source control.
- Treat the sidebar API-key field as sensitive input.
- Do not send secrets or personal data as interview answers.
- The safety layer is a guardrail, not a complete security boundary.

## Development Checks

Compile the Python sources:

```powershell
python -m compileall app.py coach_engine.py
```

Import the modules:

```powershell
python -c "import app, coach_engine; print('Imports OK')"
```
