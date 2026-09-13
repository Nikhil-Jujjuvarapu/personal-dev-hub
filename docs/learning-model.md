# Learning and evidence model

## Evidence ladder

The system models learning as a progression:

```text
Activity → Exposure → Practice → Demonstration → Retention → Transfer → Mastery
```

Watching, reading, and notes are useful context, but weak evidence. A quiz, explanation from memory, implementation, debugging task, architecture design, transfer problem, or real-world result is stronger evidence.

## Skill state

Skills use `UNKNOWN`, `EXPOSED`, `LEARNING`, `PRACTICING`, `DEMONSTRATED`, `STRONG`, `MASTERED`, and `STALE`. States are produced from evidence dimensions, not self-declared proficiency.

## Assessment dimensions

The MVP stores independent values for:

- Knowledge
- Application
- Retention
- Transfer
- Independence

They are transparent internal decision aids, not scientifically calibrated scores. For example, strong application but weak transfer should lead to an unfamiliar problem, not another introductory course.

## Revision policy

Retrieval scores schedule a review in 1, 3, 7, or 14 days. The implementation is intentionally isolated in `scheduling/revision.py`, so a more sophisticated policy can replace it later without changing agents or persistence.

## Human control

Roadmap changes are recommendations with a status. A user must accept, reject, or modify major changes; the system does not silently redirect the roadmap.
