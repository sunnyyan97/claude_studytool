"""
data/models.py

Dataclass definitions for all core domain objects.
These are the typed contracts that pass between agents and the database layer.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Literal
import uuid


# ─────────────────────────────────────────
# TYPE ALIASES
# ─────────────────────────────────────────
DomainNumber = Literal[1, 2, 3, 4, 5]
Choice = Literal["A", "B", "C", "D", "SKIP"]
SessionMode = Literal["adaptive", "domain_focus", "exam_sim"]
SessionStatus = Literal["active", "completed", "abandoned"]
Difficulty = Literal["easy", "medium", "hard"]
QuestionSource = Literal["generated", "seed"]


# ─────────────────────────────────────────
# DOMAIN METADATA
# ─────────────────────────────────────────
DOMAIN_METADATA = {
    1: {
        "name": "Agentic Architecture & Orchestration",
        "weight": 0.27,
        "est_questions": 16,
        "topics": [
            "agentic_loops",
            "sequential_vs_parallel_execution",
            "orchestrator_subagent_model",
            "hub_and_spoke_topology",
            "minimal_footprint",
            "human_in_the_loop",
            "failure_handling_and_recovery",
            "replanning_and_ambiguity",
            "multi_agent_communication",
            "state_and_session_management",
        ],
    },
    2: {
        "name": "Claude Code Configuration & Workflows",
        "weight": 0.20,
        "est_questions": 12,
        "topics": [
            "claude_md_structure",
            "settings_json_vs_local",
            "tool_permission_allowlists",
            "slash_commands",
            "mcp_server_configuration",
            "global_vs_project_settings",
            "bash_tool_permissions",
            "context_management_in_claude_code",
            "session_continuity",
        ],
    },
    3: {
        "name": "Prompt Engineering",
        "weight": 0.20,
        "est_questions": 12,
        "topics": [
            "PRECISE_framework",
            "few_shot_example_selection",
            "chain_of_thought",
            "extended_thinking",
            "constitutional_ai",
            "prompt_injection_prevention",
            "system_prompt_design",
            "output_format_specification",
            "persona_and_role_definition",
        ],
    },
    4: {
        "name": "Tool Design & MCP Integration",
        "weight": 0.18,
        "est_questions": 11,
        "topics": [
            "mcp_server_architecture",
            "resources_tools_prompts_primitives",
            "json_schema_for_tools",
            "stdio_vs_sse_transport",
            "tool_description_writing",
            "mcp_authentication_patterns",
            "tool_boundary_design",
            "error_handling_in_tools",
        ],
    },
    5: {
        "name": "Context Management",
        "weight": 0.15,
        "est_questions": 9,
        "topics": [
            "CALM_framework",
            "prompt_caching",
            "cache_control_breakpoints",
            "conversation_compaction",
            "token_estimation",
            "multi_turn_design",
            "context_window_limits",
            "summarization_patterns",
        ],
    },
}


# ─────────────────────────────────────────
# CORE DATACLASSES
# ─────────────────────────────────────────

@dataclass
class Question:
    """A single exam question — generated or seeded."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    domain: DomainNumber = 1
    topic: str = ""
    difficulty: Difficulty = "medium"
    scenario_text: str = ""
    choice_a: str = ""
    choice_b: str = ""
    choice_c: str = ""
    choice_d: str = ""
    correct_choice: Choice = "A"
    explanation: str = ""
    distractor_a: Optional[str] = None
    distractor_b: Optional[str] = None
    distractor_c: Optional[str] = None
    distractor_d: Optional[str] = None
    source: QuestionSource = "generated"
    quality_flagged: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)

    def get_choice_text(self, choice: str) -> str:
        """Return the text for a given choice letter."""
        return {
            "A": self.choice_a,
            "B": self.choice_b,
            "C": self.choice_c,
            "D": self.choice_d,
        }.get(choice.upper(), "")

    def get_choices(self) -> dict[str, str]:
        return {
            "A": self.choice_a,
            "B": self.choice_b,
            "C": self.choice_c,
            "D": self.choice_d,
        }


@dataclass
class Attempt:
    """A single question attempt within a session."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = ""
    question_id: str = ""
    domain: DomainNumber = 1
    topic: str = ""
    user_choice: Choice = "A"
    correct_choice: Choice = "A"
    is_correct: bool = False
    time_taken_sec: Optional[float] = None
    attempted_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class GradeResult:
    """Output from the GraderAgent — not persisted directly, merged into Attempt."""
    is_correct: bool = False
    correct_choice: Choice = "A"
    explanation: str = ""             # Why the correct answer is correct
    cca_concept: str = ""             # The specific CCA-F concept being tested


@dataclass
class DistractorResult:
    """Output from the DistractorAnalyzer — stored back onto the Question record."""
    distractor_a: Optional[str] = None
    distractor_b: Optional[str] = None
    distractor_c: Optional[str] = None
    distractor_d: Optional[str] = None


@dataclass
class FeedbackBundle:
    """Merged output of GraderAgent + DistractorAnalyzer, shown to user after answering."""
    grade: GradeResult = field(default_factory=GradeResult)
    distractors: DistractorResult = field(default_factory=DistractorResult)


@dataclass
class DomainPerformance:
    """Current performance stats for a single domain."""
    domain: DomainNumber = 1
    domain_name: str = ""
    total_attempts: int = 0
    correct_count: int = 0
    accuracy: float = 0.0
    last_attempted: Optional[datetime] = None

    @property
    def wrong_count(self) -> int:
        return self.total_attempts - self.correct_count

    @property
    def accuracy_pct(self) -> str:
        return f"{self.accuracy * 100:.1f}%"


@dataclass
class AdaptiveRecommendation:
    """Output from the AdaptiveEngine — tells orchestrator what question to request next."""
    domain: DomainNumber = 1
    topic: str = ""
    difficulty: Difficulty = "medium"
    rationale: str = ""               # Why this domain/topic was chosen


@dataclass
class Session:
    """A study session — tracks mode, question count, and overall accuracy."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    mode: SessionMode = "adaptive"
    target_domain: Optional[DomainNumber] = None
    started_at: datetime = field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    total_questions: int = 0
    correct_count: int = 0
    status: SessionStatus = "active"

    @property
    def accuracy(self) -> float:
        if self.total_questions == 0:
            return 0.0
        return self.correct_count / self.total_questions

    @property
    def accuracy_pct(self) -> str:
        return f"{self.accuracy * 100:.1f}%"

    @property
    def predicted_scaled_score(self) -> int:
        """
        Rough scaled score estimate (720/1000 passing).
        Domain weighting not applied here — used for motivational display only.
        """
        return int(300 + (self.accuracy * 700))
