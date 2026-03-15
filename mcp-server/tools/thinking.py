from typing import Optional
import json

_thought_log: list[dict] = []


def think_deeply(
    problem: str,
    steps: Optional[list[str]] = None,
    strategy: str = "chain_of_thought",
) -> dict:
    """
    Structured deep-thinking tool.
    Strategies: chain_of_thought | devil_advocate | first_principles | analogical | decompose
    """
    strategies = {
        "chain_of_thought": _chain_of_thought,
        "devil_advocate": _devil_advocate,
        "first_principles": _first_principles,
        "analogical": _analogical,
        "decompose": _decompose,
    }

    fn = strategies.get(strategy, _chain_of_thought)
    result = fn(problem, steps or [])
    _thought_log.append({"problem": problem, "strategy": strategy, "result": result})
    return result


def _chain_of_thought(problem: str, hints: list[str]) -> dict:
    scaffold = [
        f"Problem: {problem}",
        "Step 1 — Understand: What exactly is being asked?",
        "Step 2 — Break down: What are the sub-parts?",
        "Step 3 — Gather knowns: What do I already know?",
        "Step 4 — Identify gaps: What information is missing?",
        "Step 5 — Reason through each sub-part sequentially.",
        "Step 6 — Synthesize: Combine findings into a coherent answer.",
        "Step 7 — Verify: Does the answer satisfy all constraints?",
    ]
    if hints:
        scaffold += [f"Hint {i+1}: {h}" for i, h in enumerate(hints)]
    return {
        "strategy": "chain_of_thought",
        "scaffold": scaffold,
        "instruction": (
            "Work through each numbered step explicitly before stating your final answer. "
            "Do not skip steps. Show all intermediate reasoning."
        ),
    }


def _devil_advocate(problem: str, hints: list[str]) -> dict:
    scaffold = [
        f"Problem: {problem}",
        "Phase 1 — State the mainstream / obvious answer.",
        "Phase 2 — Actively argue AGAINST that answer. Find every flaw.",
        "Phase 3 — What assumptions does the mainstream view rely on?",
        "Phase 4 — Which of those assumptions are actually unjustified?",
        "Phase 5 — Construct an alternative position from scratch.",
        "Phase 6 — Now stress-test the alternative too.",
        "Phase 7 — Arrive at the most defensible conclusion.",
    ]
    return {
        "strategy": "devil_advocate",
        "scaffold": scaffold,
        "instruction": "Be genuinely adversarial in Phase 2. A weak critique is useless.",
    }


def _first_principles(problem: str, hints: list[str]) -> dict:
    scaffold = [
        f"Problem: {problem}",
        "Step 1 — Strip away all analogies, metaphors, and inherited beliefs.",
        "Step 2 — List the absolute, undeniable facts at the core of this problem.",
        "Step 3 — From ONLY those facts, reason upward.",
        "Step 4 — What constraints are truly fundamental vs. merely conventional?",
        "Step 5 — Build the solution from the ground up using only verified truths.",
        "Step 6 — Check: Does the solution rely on any unexamined assumption?",
    ]
    return {
        "strategy": "first_principles",
        "scaffold": scaffold,
        "instruction": "Treat nothing as given. Question every inherited assumption.",
    }


def _analogical(problem: str, hints: list[str]) -> dict:
    scaffold = [
        f"Problem: {problem}",
        "Step 1 — Identify the core structure of this problem (ignore domain-specific surface).",
        "Step 2 — Find 2-3 analogous problems from completely different domains.",
        "Step 3 — How was each analogous problem solved?",
        "Step 4 — Map those solutions back to the original problem domain.",
        "Step 5 — Which mapping is the most illuminating? Why?",
        "Step 6 — Synthesize a solution inspired by the best analogy.",
    ]
    return {
        "strategy": "analogical",
        "scaffold": scaffold,
        "instruction": "The further apart the domains of the analogy, the more insight it typically yields.",
    }


def _decompose(problem: str, hints: list[str]) -> dict:
    scaffold = [
        f"Problem: {problem}",
        "Step 1 — List every distinct sub-problem contained within the main problem.",
        "Step 2 — Identify dependencies: which sub-problems must be solved first?",
        "Step 3 — Solve each sub-problem in dependency order.",
        "Step 4 — At each step, double-check the solution before moving on.",
        "Step 5 — Integrate all sub-solutions into the final answer.",
        "Step 6 — Verify the integrated answer against the original problem statement.",
    ]
    return {
        "strategy": "decompose",
        "scaffold": scaffold,
        "instruction": "Keep sub-problems atomic. If a sub-problem is still complex, decompose it again.",
    }


def get_thought_history() -> list[dict]:
    return _thought_log
