from __future__ import annotations

import argparse
import json
from enum import Enum
from typing import Any

from learning_orchestrator.bootstrap import build_orchestrator
from learning_orchestrator.domain.enums import EvidenceType


def _print(value: Any) -> None:
    def encode(item: Any):
        if isinstance(item, Enum):
            return item.value
        return str(item)

    print(json.dumps(value, default=encode, indent=2))


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="Evidence-driven AI/ML Learning Progress Orchestrator")
    commands = root.add_subparsers(dest="command", required=True)

    add_skill = commands.add_parser("add-skill", help="Add a skill to track")
    add_skill.add_argument("name")
    add_skill.add_argument("--description", default="")

    add_concept = commands.add_parser("add-concept", help="Add a concept under a skill")
    add_concept.add_argument("skill")
    add_concept.add_argument("name")
    add_concept.add_argument("--description", default="")

    add_goal = commands.add_parser("add-goal", help="Add a learning goal")
    add_goal.add_argument("title")
    add_goal.add_argument("--description", default="")

    evidence = commands.add_parser("record-evidence", help="Record demonstrated learning evidence")
    evidence.add_argument("skill")
    evidence.add_argument("evidence_type", choices=[item.value for item in EvidenceType])
    evidence.add_argument("summary")
    evidence.add_argument("--concept")
    evidence.add_argument("--strength", type=float)
    evidence.add_argument("--score", type=float)
    evidence.add_argument("--artifact-uri")

    commands.add_parser("skills", help="Show tracked skills")
    commands.add_parser("dashboard", help="Show roadmap, weak skills, reviews, and recommendations")
    commands.add_parser("agents", help="Show enabled/disabled agent configuration")

    quiz = commands.add_parser("quiz", help="Generate attempt-first retrieval questions")
    quiz.add_argument("skill")
    quiz.add_argument("--concept")

    next_action = commands.add_parser("next-action", help="Assess a skill and recommend the next action")
    next_action.add_argument("skill")

    review = commands.add_parser("review", help="Run the weekly evidence-based review")
    review.add_argument("--skill")

    run = commands.add_parser("run", help="Run a configured workflow")
    run.add_argument("workflow")
    run.add_argument("--skill")
    return root


def main() -> None:
    args = parser().parse_args()
    orchestrator, service = build_orchestrator()

    if args.command == "add-skill":
        _print(service.add_skill(args.name, args.description).model_dump(mode="json"))
    elif args.command == "add-concept":
        _print(service.add_concept(args.skill, args.name, args.description).model_dump(mode="json"))
    elif args.command == "add-goal":
        _print(service.add_goal(args.title, args.description).model_dump(mode="json"))
    elif args.command == "record-evidence":
        evidence = service.record_evidence(
            args.skill,
            EvidenceType(args.evidence_type),
            args.summary,
            concept_ref=args.concept,
            strength=args.strength,
            score=args.score,
            artifact_uri=args.artifact_uri,
        )
        _print(evidence.model_dump(mode="json"))
    elif args.command == "skills":
        _print([skill.model_dump(mode="json") for skill in service.repository.list_skills()])
    elif args.command == "dashboard":
        _print(service.dashboard())
    elif args.command == "agents":
        _print([agent.model_dump(mode="json") for agent in orchestrator.registry.list()])
    elif args.command == "quiz":
        _print(orchestrator.run("retrieval-practice", {"skill": args.skill, "concept": args.concept}))
    elif args.command == "next-action":
        _print(orchestrator.run("recommend-next-action", {"skill": args.skill}))
    elif args.command == "review":
        payload = {"skill": args.skill} if args.skill else {}
        _print(orchestrator.run("weekly-review", payload))
    elif args.command == "run":
        payload = {"skill": args.skill} if args.skill else {}
        _print(orchestrator.run(args.workflow, payload))


if __name__ == "__main__":
    main()
