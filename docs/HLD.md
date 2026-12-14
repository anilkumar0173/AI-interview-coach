# AI Interview Coach - High-Level Design

## 1. Purpose

This document describes the system-level architecture of the AI Interview Coach. The application conducts a controlled, three-question interview, protects the interview flow with safety checks, scores candidate responses, and presents a final pass/fail summary.

## 2. Scope

The system is limited to a single-user Streamlit session. It does not persist users, interviews, answers, or scores to a database. Session state is held in Streamlit memory for the lifetime of the browser session.

## 3. Functional Requirements

- Let the candidate choose or enter a target role.
- Start a maximum of three interview questions.
- Ask one question at a time.
- Validate candidate answers before scoring.
- Score each answer on clarity, correctness, and completeness.
- Provide actionable feedback.
- Stop after Question 3 and show final averages and outcome.
- Surface temporary Gemini availability errors without crashing the UI.

## 4. Non-Functional Requirements

| Area | Requirement |
|---|---|
| Availability | Retry temporary Gemini server errors up to three attempts |
| Security | API key can come from environment or password field |
| Usability | Streamlit chat and sidebar provide an accessible one-page flow |
| Performance | Keep history below a configured 8,000-token context limit |
| Reliability | Validate function-tool arguments before storing scores |
| Maintainability | Separate UI and interview orchestration from one another |

## 5. System Context

```mermaid
flowchart LR
    Candidate[Interview Candidate] --> UI[Streamlit Web UI]
    UI --> Session[InterviewSession]
    Session --> Safety[Two-Stage Safety Check]
    Safety --> Gemini[Gemini API]
    Session --> Score[Score Arbiter]
    Score --> UI
    UI --> State[Streamlit Session State]
```

## 6. Main Components

### 6.1 Streamlit Presentation Layer

`app.py` owns:

- Page configuration and title
- Role and API-key controls
- Start/restart behavior
- Chat rendering
- Live progress and scorecards
- Final interview result

### 6.2 Interview Session Controller

`coach_engine.py::InterviewSession` owns:

- API-client creation
- Conversation history
- Question count
- Interview active state
- Per-question scores
- Token usage
- Start, answer, safety, and summary operations

### 6.3 Safety Layer

The safety layer has two stages:

1. Local checks reject known jailbreak phrases and short answers.
2. Gemini classifies the remaining input as `SAFE` or `UNSAFE`.

Unsafe input is rejected and does not consume a question or create a score.

### 6.4 Scoring Layer

Gemini calls the `score_answer` function tool after candidate responses. Pydantic validates:

- reasoning
- clarity
- correctness
- completeness
- feedback
- pass_threshold

Invalid tool output is not stored as a score.

### 6.5 Context Management

Before each Gemini call, the session removes old history entries until it is under the configured context limit. Trimming preserves at least the latest two entries and avoids starting with a partial response role.

## 7. Runtime Flow

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant Session
    participant Gemini

    User->>Streamlit: Select role and start
    Streamlit->>Session: InterviewSession(role, api_key)
    Session->>Gemini: Request Question 1
    Gemini-->>Session: Interview question
    Session-->>Streamlit: Question 1

    User->>Streamlit: Submit answer
    Streamlit->>Session: answer(candidate_answer)
    Session->>Session: Local safety check
    Session->>Gemini: Safety classification
    Session->>Gemini: Score request with tool
    Gemini-->>Session: score_answer call
    Session->>Session: Validate and store score
    Session->>Gemini: Generate scored feedback and next/final response
    Gemini-->>Session: Response text
    Session-->>Streamlit: Feedback/question or final feedback
```

## 8. External Dependencies

| Dependency | Purpose |
|---|---|
| Streamlit | UI and session state |
| Google Gen AI SDK | Gemini API client |
| Pydantic | Tool-output schemas and validation |
| python-dotenv | Load environment variables |

## 9. State Model

- `session` exists only after a successful start.
- `chat` contains `(sender, text)` messages.
- `interview_active` is true until Question 3 is completed.
- `question_count` ranges from 1 to 3.
- `scores` contains one answer score per successfully scored response.
- `total_tokens_used` is accumulated from usage metadata.

## 10. Failure Handling

- Missing API key: display a user-facing configuration error.
- Gemini `ServerError`: retry three times, then show an availability message.
- Invalid Pydantic tool arguments: return an arbiter error and do not append a score.
- Unsafe response: return a refusal message and keep the interview active.
- Token context overflow: trim earlier history before generation.

## 11. Deployment View

The current design runs locally or on a Streamlit host. Credentials remain in environment variables or in-memory Streamlit input. No separate API, worker, database, or message queue is required in the MVP.

## 12. Future Considerations

- Persist interview history and scorecards
- Add authentication and user profiles
- Support multiple language interviews
- Add configurable question counts
- Introduce role-specific question banks
- Add structured telemetry and evaluation metrics
- Move the API key to server-side deployment secrets
