---
name: ai-interview-coach
description: Implement, review, test, and troubleshoot this AI Interview Coach Streamlit application. Use for changes to its Gemini interview flow, candidate safety checks, structured score-answer tool, three-question state machine, Streamlit session state, or interview summary.
---

# AI Interview Coach Skill

Use this skill only for the AI Interview Coach project.

## Project Summary

AI Interview Coach is a Streamlit application that:

- asks one behavioral question, followed by role-specific questions
- accepts one candidate answer at a time
- checks candidate input for safety
- scores answers with a Gemini function tool
- validates scores with Pydantic
- ends after three questions
- calculates a pass/fail result

The main implementation files are:

- `app.py`
- `coach_engine.py`
- `requirements.txt`

The design documents are:

- `docs/HLD.md`
- `docs/LLD.md`
- `docs/SOLUTION_DESIGN.md`

## Project Rules

- Preserve the maximum of three questions.
- Keep the first question behavioral and the remaining questions role-specific.
- Do not ask a fourth question after Question 3.
- Require every valid candidate answer to use the `score_answer` tool.
- Use Pydantic validation for clarity, correctness, completeness, feedback, reasoning, and pass threshold.
- Keep the safety check before answer scoring.
- Keep unsafe answers out of the score list.
- Preserve candidate and coach chat turns in Streamlit session state.
- Do not expose or log Gemini API keys.
- Keep provider calls in `coach_engine.py`, not in Streamlit widgets.
- Add or update direct documentation for behavior changes.

## Key Contracts

### AnswerScore

Use integer clarity, correctness, and completeness values from 1 to 5.

```python
class AnswerScore(BaseModel):
    reasoning: str
    clarity: int
    completeness: int
    correctness: int
    feedback: str
    pass_threshold: bool
```

When modifying the model, update `score_answer`, `tool_arbiter`, live scorecards, and summary logic.

### InterviewSession

The session is responsible for:

- Gemini API-client creation
- interview history
- question count
- score storage
- safety checks
- context trimming
- retry handling
- final summary generation

Do not move interview state into unrelated Streamlit widgets.

### Safety Check

Run both stages:

1. local jailbreak and short-answer checks
2. Gemini `SAFE`/`UNSAFE` classification

Unsafe input must return a refusal without incrementing `question_count` or appending a score.

### Summary Rule

Calculate the overall result as:

```text
PASS = at least 2 of 3 scores have pass_threshold == True
FAIL = fewer than 2 scores pass
```

## Implementation Workflow

1. Identify whether the change belongs in `app.py`, `coach_engine.py`, or documentation.
2. Read the relevant code and design document before editing.
3. Preserve existing interview-state and score contracts.
4. Patch the smallest coherent set of files.
5. Compile `app.py` and `coach_engine.py`.
6. Import both modules.
7. Run focused mock tests where Gemini behavior is involved.
8. Confirm the three-question flow and summary calculation remain correct.

## Validation Commands

```powershell
python -m compileall app.py coach_engine.py
python -c "import app, coach_engine; print('Imports OK')"
```

For behavior tests, mock `genai.Client`, Gemini responses, usage metadata, function calls, and `ServerError` outcomes. Do not require a live API key for unit tests.

## Testing Priorities

- missing API key
- safe and unsafe answers
- short answers
- malformed `score_answer` arguments
- unknown function tools
- Gemini `ServerError` retries
- first, second, and final question behavior
- no fourth question
- pass and fail summary outcomes
- context trimming
- Streamlit session restart

## Common Change Patterns

### Add a UI metric

Update `app.py` and add a source field to `InterviewSession` or `get_summary()` without duplicating scoring logic.

### Change the model

Confirm the Gemini SDK accepts the model name, update `MODEL_NAME`, and verify start, safety, scoring, and context calls remain compatible.

### Change question count

Update:

- `max_questions`
- interview prompt text
- final-question detection
- follow-up-tool instructions
- progress UI
- summary title or pass logic

This project currently defines a fixed three-question interview, so changing it requires coordinated changes.

### Change score thresholds

Keep the score threshold explicit and update:

- `AnswerScore`
- `pass_threshold`
- summary pass/fail logic
- live scorecard labels
- documentation

## Do Not

- Add unrelated interview products or domains
- Persist API keys in source files
- Commit real `.env` values
- Add a fourth question
- Store invalid Pydantic scores
- Move API-key handling into chat messages
- Replace the arbiter without updating tool validation
