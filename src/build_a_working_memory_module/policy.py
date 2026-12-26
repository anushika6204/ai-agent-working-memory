from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AccessContext:
    role: str
    owner_id: str
    case_id: str


@dataclass(frozen=True, slots=True)
class Budget:
    max_turns: int = 5
    max_steps: int = 10
    max_retries: int = 1
    max_plan_revisions: int = 1
    max_tool_calls: int = 2
    max_output_chars: int = 4000
    max_simulated_seconds: float = 30.0


@dataclass(frozen=True, slots=True)
class Policy:
    authorized_role: str = "case_agent"
    max_items: int = 5
    max_item_chars: int = 1000
    allow_private: bool = False

    def authorize(self, access: AccessContext, expected_owner: str, expected_case: str) -> None:
        if access.role != self.authorized_role:
            raise PermissionError("role is not authorized")
        if access.owner_id != expected_owner:
            raise PermissionError("owner mismatch")
        if access.case_id != expected_case:
            raise PermissionError("case scope mismatch")

    def validate_budget(self, budget: Budget) -> None:
        for name in ("max_turns", "max_steps", "max_retries", "max_plan_revisions",
                     "max_tool_calls", "max_output_chars"):
            if getattr(budget, name) < 0:
                raise ValueError(f"{name} cannot be negative")
        if budget.max_simulated_seconds < 0:
            raise ValueError("max_simulated_seconds cannot be negative")


class BudgetLedger:
    """Runtime budget enforcer for one bounded case execution."""

    def __init__(self, budget: Budget):
        self.budget = budget
        self.turns = 0
        self.steps = 0
        self.retries = 0
        self.plan_revisions = 0
        self.tool_calls = 0
        self.output_chars = 0
        self.simulated_seconds = 0.0

    def _consume(self, field: str, amount: int = 1) -> int:
        limit_name = f"max_{field}"
        value = getattr(self, field) + amount
        if value < 0 or value > getattr(self.budget, limit_name):
            raise RuntimeError(f"{field} budget exceeded")
        setattr(self, field, value)
        return value

    def consume_turn(self, amount: int = 1) -> int:
        return self._consume("turns", amount)

    def consume_step(self, amount: int = 1) -> int:
        return self._consume("steps", amount)

    def consume_retry(self, amount: int = 1) -> int:
        return self._consume("retries", amount)

    def consume_plan_revision(self, amount: int = 1) -> int:
        return self._consume("plan_revisions", amount)

    def consume_tool_call(self, amount: int = 1) -> int:
        return self._consume("tool_calls", amount)

    def consume_output(self, text: str) -> int:
        return self._consume("output_chars", len(text))

    def advance_time(self, seconds: float) -> float:
        if seconds < 0 or self.simulated_seconds + seconds > self.budget.max_simulated_seconds:
            raise RuntimeError("simulated_seconds budget exceeded")
        self.simulated_seconds += seconds
        return self.simulated_seconds

    def snapshot(self) -> dict:
        return {
            "turns": self.turns, "steps": self.steps, "retries": self.retries,
            "plan_revisions": self.plan_revisions, "tool_calls": self.tool_calls,
            "output_chars": self.output_chars, "simulated_seconds": self.simulated_seconds,
        }
