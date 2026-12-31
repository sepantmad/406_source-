# Smart Study Execution Engine

## Public execution plane
This repository contains generic algorithms, public educational resources, command-line tools, and tests. It must never contain learner identity, private notes, personal scores, individualized schedules, conversation-derived memory, or private source annotations.

## Offline components
- Priority score: weighted five-signal score from 0 to 5.
- Review interval: deterministic spaced-retrieval helper.
- Planner: time-budget allocation by topic priority.
- Assessment: correct/incorrect/unanswered and net score.
- Analytics: aggregate accuracy, mean duration, and generic error categories.
- Prerequisite graph: deterministic topological ordering and cycle detection; it never invents curriculum edges.\n- CLI: JSON over stdin/stdout; no network access and no persistence.

## Local use
From `07-tools`:
```bash
python -m unittest discover -s tests -v
echo '{"correct":8,"incorrect":2,"unanswered":0,"penalty":0.25}' | python -m smart_study.cli assessment
```

## Privacy boundary
Personal context and records remain in the private control plane. Only transient, non-identifying inputs should be passed to the public functions. The CLI does not log or save input. Do not commit personal inputs or outputs.

## Priority formula
`0.30*exam_weight + 0.15*prerequisite_value + 0.25*weakness + 0.20*score_gain + 0.10*time_efficiency`

All five signals use a 0–5 scale. This is a configurable heuristic, not a validated prediction model.
