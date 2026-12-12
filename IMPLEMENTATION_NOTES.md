# Implementation notes
## Approach
Input JSON → parse and check → rule classifier or local model → schema and grounding checks → structured result.

## Tools
Python 3, Pydantic, Streamlit, pytest, Ollama (optional), Git.

## Key features
- **Versioned prompt:** `prompts/v2.txt` is active. It adds to the v1 draft: data/instruction separation, no invented fields or facts, uncertainty rules.
- **Separation:** instructions go in the system message, form JSON in the user message. Sample values and unknown keys on fields are dropped first.
- **Output contract:** `status`, `prompt_version`, `engine`, `fields[name, is_personal, category, action, reason, confidence]`, `warnings`, `errors`. Extra keys are rejected.
- **Validation and fallback:** invalid JSON, schema breaks, missing or invented fields, or downgrading a rule-detected personal field cause a visible fallback to rules.
- **Uncertainty:** `uncertain`, `review`, confidence levels and `needs_review` status.

## Model settings
Default model name `llama3.2`; temperature 0, seed 42, JSON-schema constrained output, 120 s timeout.

## Tests and expected outcomes
| Case | Expected |
|---|---|
| Valid delivery form | address kept, birth date generalized, gender removed |
| Valid newsletter form | email kept, Aadhaar removed |
| Incomplete | needs_review, unnamed field reported |
| Malformed | error with line and column, no findings |
| Injection | flagged, fields still personal |

A sixth test covers model-output fallback. Tests use the mock engine and stubbed model replies, not a live model.

## Limitations
- Keyword rules are English-only and can miss or misread names; `confidence` is heuristic, not measured.
- Injection detection is a pattern list and can be bypassed. The reason text of a model reply is not fact-checked.
- A model could still give a poor action that passes validation; a person must review.
- Not a compliance assessment under any law.
