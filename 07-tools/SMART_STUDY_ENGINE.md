# Smart Study Execution Engine

This public repository contains generic, reusable execution components and public learning resources only. It must not contain learner identity, private notes, conversation-derived memory, personal scores, individualized plans, or private source annotations.

## Components
- Deterministic topic priority calculation.
- Spaced-review interval helper.
- Input validation and automated tests.
- Planned: public-resource indexing, PDF text extraction, question-bank adapters, timed assessment tools, and generic error analytics.

## Privacy boundary
The private control plane owns personal context, decisions, and results. It may pass temporary, non-identifying structured inputs to these functions at runtime. Do not commit those inputs or outputs here.

## Initial priority formula
`0.30*exam_weight + 0.15*prerequisite_value + 0.25*weakness + 0.20*score_gain + 0.10*time_efficiency`

Inputs use a 0–5 scale. This is a configurable starting heuristic, not a validated prediction of exam outcomes.
