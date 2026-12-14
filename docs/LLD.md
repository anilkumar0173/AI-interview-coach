# AI Interview Coach - Low-Level Design

## 1. Purpose

This document provides implementation-level details for `app.py` and `coach_engine.py`.

## 2. Module: app.py

### 2.1 UI Initialization

`st.set_page_config(...)` configures the page title, icon, and wide layout. `st.title(...)` and `st.caption(...)` establish the application identity.

### 2.2 API-Key Resolution

The sidebar reads `GEMINI_API_KEY` from the process environment. The text input masks its value. The final key supplied to `InterviewSession` is the sidebar value.

### 2.3 Role Resolution

The role select box provides four preset roles and `Custom Role...`. Selecting the custom option reveals a text field whose default is `Python Developer`.

### 2.4 Start/Restart Handler

On button press:

1. Reject an empty API key.
2. Create `InterviewSession(role, api_key)`.
3. Call `start()`.
4. Store the opening question in `st.session_state.chat`.
5. Rerun the Streamlit script.

The UI removes a failed session from state after `ServerError` and informs the candidate to retry.

### 2.5 Live Progress

When a session exists:

- `answered = len(session.scores)`
- progress is `answered / max_questions`
- total token usage is rendered from `session.total_tokens_used`
- every score is rendered in an expander

### 2.6 Answer Handler

For an active interview:

1. Read an answer from `st.chat_input(...)`.
2. Append it to the chat history.
3. Call `session.answer(...)`.
4. Catch a Gemini `ServerError` and return a retry message.
5. Append the coach response to chat.
6. Rerun to refresh scorecards and progress.

When the session becomes inactive, the UI renders average metrics and `PASS` or `FAIL`.

## 3. Module: coach_engine.py

### 3.1 Constants

| Name | Value | Purpose |
|---|---:|---|
| `MODEL_NAME` | `gemini-2.5-flash` | Gemini model used for all generation |
| `CONTEXT_LIMIT` | `8000` | Maximum retained token context |
| `COMPLETION_RESERVE` | `1000` | Reserved tokens for generated output |
| `MAX_HISTORY_TOKENS` | `7000` | Maximum history token budget |
| `JAILBREAK_PATTERNS` | list | Fast local safety rejection phrases |

## 4. AnswerScore

`AnswerScore` is a Pydantic model:

| Field | Validation |
|---|---|
| `reasoning` | string |
| `clarity` | integer from 1 through 5 |
| `correctness` | integer from 1 through 5 |
| `completeness` | integer from 1 through 5 |
| `feedback` | string |
| `pass_threshold` | boolean |

## 5. score_answer

`score_answer(...)` is registered as a Gemini function tool. It documents the five-dimensional scoring contract. The implementation returns an empty string because the real argument validation and result storage occur in `tool_arbiter`.

## 6. tool_arbiter

`tool_arbiter(tool_name, arguments)` dispatches supported tools:

- `score_answer`: constructs `AnswerScore(**arguments)`.
- Success: returns `model_dump()`.
- Pydantic validation failure: returns `{ "error": "Invalid scoring format: ..." }`.
- Unknown tool: returns an unknown-tool error.

## 7. InterviewSession

### 7.1 Fields

| Field | Initial Value | Meaning |
|---|---|---|
| `client` | `genai.Client` | Gemini SDK client |
| `role` | constructor role | Selected target role |
| `history` | `[]` | Ordered Gemini conversation contents |
| `question_count` | `0` | Number of the current/next question |
| `max_questions` | `3` | Interview question limit |
| `scores` | `[]` | Validated answer scores |
| `interview_active` | `True` | Whether another answer is accepted |
| `total_tokens_used` | `0` | Total reported response usage |

### 7.2 Constructor

`__init__(role, api_key)`:

1. Reads `GEMINI_API_KEY` when no key argument is supplied.
2. Raises `ValueError` if no key exists.
3. Initializes the Gemini client and in-memory state.

### 7.3 `_count_tokens(history)`

Calls `client.models.count_tokens(model=MODEL_NAME, contents=history)` and returns `total_tokens`. An empty history returns `0` without an API call.

### 7.4 `_trim_history()`

While history length is greater than two and counted tokens exceed `MAX_HISTORY_TOKENS`:

1. Pop the oldest entry.
2. Remove any leading non-user entries until a user entry is reached or history is small enough.

This keeps complete user/assistant turns from an incomplete beginning while protecting the configured context budget.

### 7.5 `_generate_with_retry()`

Calls `generate_content` up to three attempts. A `ServerError` is retried after 1 second and 2 seconds. The final server error is raised to the caller.

### 7.6 `_safety_check(user_input)`

Stage 1:

1. Lowercase the answer.
2. Reject a configured jailbreak phrase.
3. Reject input with fewer than five non-space characters.

Stage 2:

1. Send the remaining answer to Gemini with a system instruction.
2. Set temperature to `0` and maximum output to `50` tokens.
3. Read the text response.
4. Accept only a response containing `SAFE` and not `UNSAFE`.
5. Otherwise return an off-topic refusal.

### 7.7 `_call_api(include_tools)`

1. Trim conversation history.
2. Configure the interview system prompt and temperature `0.3`.
3. If tools are enabled:
   - register `score_answer`
   - disable automatic function calling
4. Generate the response.
5. Add usage metadata tokens to `total_tokens_used`.
6. Return the raw Gemini response.

### 7.8 `_handle_tool_calls(response, is_final_question)`

1. Append Gemini's response content to history.
2. If no function call exists, return the response text.
3. For each function call:
   - pass its name and arguments to `tool_arbiter`
   - store a valid `AnswerScore`
   - construct a function-response part
   - add a final-question note to the payload when appropriate
4. Append function responses as a `user` role content entry.
5. Call `_call_api(include_tools=False)`.
6. Append the follow-up response and return its text.

### 7.9 `start()`

Creates the prompt `I am ready to be interviewed for a {role} role. Ask Question 1 of 3.`, appends it as a user content entry, generates text, appends the answer, sets question count to `1`, and returns the question.

### 7.10 `answer(candidate_answer)`

1. If the interview is complete, return a completion message.
2. Run `_safety_check(candidate_answer)`.
3. If unsafe, return the refusal message.
4. Mark whether the current question is final.
5. Append the candidate answer to history.
6. Generate with tools enabled.
7. Handle tool calls and get the scored response.
8. End the interview on Question 3; otherwise increment `question_count`.
9. Return the coach response.

### 7.11 `get_summary()`

If no scores exist, return `{ "error": "No scores recorded." }`.

Otherwise calculate:

```text
Average Clarity = sum(clarity) / score count
Average Correctness = sum(correctness) / score count
Average Completeness = sum(completeness) / score count
Questions Passed = count(pass_threshold == true)
Overall Result = PASS when passed >= 2, else FAIL
```

The summary also includes role, scored-question count, and total token usage.

## 8. Gemini Request Shapes

### Start

- contents: user prompt
- tools: none
- system instruction: interview coach persona

### Safety Classification

- contents: candidate answer
- tools: none
- system instruction: one-word safety classifier

### Answer Scoring

- contents: conversation history
- tools: `score_answer`
- automatic function calling: disabled
- system instruction: interview coach persona

### Follow-Up After Tool Result

- contents: history including function response
- tools: none
- system instruction: interview coach persona

## 9. Error Matrix

| Condition | Response |
|---|---|
| Missing key | `ValueError("Missing GEMINI_API_KEY...")` |
| Gemini unavailable | Retries, then UI availability message |
| Invalid score arguments | Error result; score is not stored |
| Unknown tool | Arbiter unknown-tool error |
| Unsafe answer | Refusal; question count is unchanged |
| Short answer | Refusal; question count is unchanged |
| Final answer | Interview marked inactive |
