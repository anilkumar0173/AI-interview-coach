# AI Interview Coach - Solution Design

## 1. Executive Summary

AI Interview Coach is a Streamlit application that provides a short, role-based interview practice session. It combines Gemini-generated questions, deterministic safety checks, structured answer scoring, and a local Streamlit state machine.

The MVP supports three questions, one in-memory session per browser, and no database. Gemini remains the intelligence service; Pydantic provides a strict score contract.

## 2. Problem Statement

Candidates need a repeatable interview practice experience that is interactive but predictable. A free-form chatbot can ask extra or incorrect questions, drift into unsafe instructions, or produce inconsistent score formats. The solution enforces a three-question limit, evaluates every answer, and validates scoring output.

## 3. Solution Goals

- Guide the candidate through exactly three questions.
- Ask one behavioral question before role-specific questions.
- Prevent jailbreak phrases and off-topic answers from consuming questions.
- Produce clear scores and actionable feedback.
- Return a pass/fail result based on score thresholds.
- Keep the MVP simple and deployable with Streamlit.

## 4. Solution Principles

1. The UI is presentation-focused.
2. `InterviewSession` owns interview orchestration.
3. Safety checks happen before scoring.
4. Gemini tool arguments are validated before state mutation.
5. Session state is ephemeral and explicit.
6. Gemini server failures are retried and converted into useful UI messages.
7. API credentials are excluded from code and conversation summaries.

## 5. Logical Design

```mermaid
flowchart TB
    subgraph UI[Streamlit UI]
        Setup[Role and API key]
        Chat[Chat Interface]
        Progress[Progress and Scorecards]
        Summary[Final Result]
    end

    subgraph Domain[Interview Domain]
        Session[InterviewSession]
        Safety[Safety Check]
        Tools[Tool Arbiter]
        State[In-Memory Interview State]
    end

    subgraph AI[Gemini]
        Question[Question Generation]
        Classifier[Safety Classification]
        Scorer[Score Answer Tool]
        Feedback[Final Feedback]
    end

    Setup --> Session
    Session --> State
    Session --> Safety
    Safety --> Classifier
    Session --> Question
    Session --> Scorer
    Scorer --> Tools
    Tools --> State
    Session --> Feedback
    Feedback --> Chat
    State --> Progress
    State --> Summary
```

## 6. Data Design

No database or persistent storage is included.

The primary in-memory objects are:

| Object | Location | Fields |
|---|---|---|
| Streamlit session | `st.session_state` | `session`, `chat` |
| InterviewSession | `coach_engine.py` | role, history, question count, scores, active state, token usage |
| AnswerScore | Pydantic model | reasoning, clarity, correctness, completeness, feedback, pass_threshold |

Chat entries use `(sender, text)` tuples. Gemini history uses `types.Content` objects with user or assistant roles.

## 7. Security Design

### Credential Handling

- Environment loading uses `python-dotenv`.
- The Streamlit sidebar password field accepts a runtime key.
- The key is used to construct the Gemini client.
- The key is not stored in `InterviewSession` history or chat.

### Answer Safety

The local safety check blocks explicit known jailbreak phrases and answers shorter than five characters. The Gemini classifier blocks content not marked `SAFE`.

The MVP should not treat classifier output as an authorization mechanism. It is a UX and prompt-injection guardrail.

### Secret Hygiene

- `.env` must remain untracked.
- Sample keys must be placeholders.
- Logs must not print the API key or full candidate answers.

## 8. Reliability Design

Temporary Gemini `ServerError` responses are retried with exponential delay:

| Attempt | Delay Before Next Attempt |
|---|---|
| 1 | 1 second |
| 2 | 2 seconds |
| 3 | No retry |

The UI catches the final server error and presents a recoverable message. Pydantic validation isolates malformed score tool calls.

## 9. Scalability and Performance

The MVP is synchronous and session-local. Each candidate answer triggers:

- one safety classification call
- one scoring call
- one follow-up text call

The system therefore uses three Gemini calls for a normal answer. Context is trimmed using token counts before generation. Current limits keep the context near or below 7,000 history tokens.

For higher scale, add:

- an external API layer
- asynchronous job processing
- request-level caching
- persistent user and interview stores
- centralized observability
- provider quota controls

## 10. Functional Scenarios

### Start Interview

1. Candidate selects a role.
2. Candidate enters an API key.
3. The app creates an `InterviewSession`.
4. Gemini asks Question 1.

### Submit Answer

1. Candidate submits an answer.
2. The local safety check runs.
3. Gemini safety classification runs.
4. Gemini calls `score_answer`.
5. Pydantic validates the score.
6. Gemini provides feedback and the next question or final feedback.

### Unsafe Answer

1. Candidate submits unsafe or short content.
2. The app returns a refusal.
3. `question_count` remains unchanged.
4. No score is added.

### Complete Interview

1. The answer to Question 3 is scored.
2. Gemini returns final feedback without another question.
3. `interview_active` becomes false.
4. The UI shows averages and `PASS` if at least two scores pass.

## 11. Testing Strategy

The focused test matrix should cover:

- missing API key
- valid and invalid Pydantic scores
- unknown tool names
- local jailbreak rejection
- short-answer rejection
- safe Gemini classification
- unsafe Gemini classification
- `ServerError` retry behavior
- final-question closure
- overall pass and fail calculations
- history trimming

Tests should mock Gemini SDK responses rather than depend on live API availability.

## 12. Deployment

Run locally:

```powershell
streamlit run app.py
```

Host the application with:

- Python runtime
- project dependencies
- `GEMINI_API_KEY` configured in deployment secrets
- outbound access to the Gemini API

Use HTTPS and a deployment platform that provides process environment isolation.

## 13. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Invalid Gemini tool arguments | Pydantic arbiter rejects malformed output |
| Provider outage or quota limit | Retry temporary errors and show a clear message |
| Prompt injection | Two-stage safety check and constrained three-question flow |
| Excessive context | Token count and history trimming |
| API key exposure | Password input and environment/secret configuration |
| Inconsistent scoring | Strong Pydantic ranges and mandatory score tool |
| Session loss on rerun | Store session and chat in Streamlit session state |

## 14. Acceptance Criteria

- A candidate can complete three interview questions.
- A blocked answer does not consume a question.
- Every valid answer receives a structured or user-facing score response.
- Invalid score arguments are not stored.
- The application ends after Question 3.
- The summary correctly reports averages and pass/fail outcome.
- Temporary server errors produce a retry-oriented message.
