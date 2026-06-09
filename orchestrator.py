"""
agents/orchestrator.py

The orchestrator — hub of the multi-agent system.
Responsibilities:
  - Sequence: generate → present → [human-in-the-loop pause] → parallel grade+analyze → persist → adapt
  - Route subagent calls and merge their outputs
  - Handle subagent failures with graceful degradation
  - Maintain session state via the database layer

Phase 1 stub: structure and docstrings only. Logic implemented in Phase 4.
"""

from __future__ import annotations
import asyncio
from typing import Optional

from data.models import (
    AdaptiveRecommendation,
    Attempt,
    FeedbackBundle,
    Question,
    Session,
    SessionMode,
)
from data import database as db


class Orchestrator:
    """
    Hub agent — coordinates all subagents and manages session flow.

    Usage:
        session = db.create_session(mode="adaptive")
        orchestrator = Orchestrator(session)
        await orchestrator.run()
    """

    def __init__(self, session: Session):
        self.session = session
        self._current_question: Optional[Question] = None

    async def run(self) -> None:
        """
        Main session loop.

        Flow per question:
          1. AdaptiveEngine recommends next domain/topic (or use session config)
          2. QuestionGenAgent generates a question
          3. Present question to user [HUMAN-IN-THE-LOOP PAUSE]
          4. GraderAgent + DistractorAnalyzer run in parallel (asyncio.gather)
          5. Display FeedbackBundle to user
          6. Persist Attempt to DB
          7. Update session state
          8. Repeat or end session
        """
        # TODO: Implement in Phase 4
        raise NotImplementedError("Orchestrator.run() implemented in Phase 4")

    async def _get_next_recommendation(self) -> AdaptiveRecommendation:
        """Ask the AdaptiveEngine what domain/topic to target next."""
        # TODO: Implement in Phase 5
        raise NotImplementedError

    async def _generate_question(self, recommendation: AdaptiveRecommendation) -> Question:
        """Call QuestionGenAgent with domain/topic/difficulty."""
        # TODO: Implement in Phase 2
        raise NotImplementedError

    async def _collect_answer(self, question: Question) -> tuple[str, float]:
        """
        Human-in-the-loop pause.
        Returns (user_choice, time_taken_sec).
        Orchestrator genuinely awaits input — does not proceed until answer received.
        """
        # TODO: Implement in Phase 4 (CLI) / Phase 6 (UI)
        raise NotImplementedError

    async def _grade_and_analyze(self, question: Question, user_choice: str) -> FeedbackBundle:
        """
        Run GraderAgent and DistractorAnalyzer in parallel.
        If either fails, return partial FeedbackBundle — session continues.
        """
        # TODO: Implement in Phase 3
        # Pattern:
        #   grade_task = asyncio.create_task(grader.grade(question, user_choice))
        #   distractor_task = asyncio.create_task(analyzer.analyze(question))
        #   results = await asyncio.gather(grade_task, distractor_task, return_exceptions=True)
        raise NotImplementedError

    def _persist_attempt(self, question: Question, user_choice: str, feedback: FeedbackBundle, time_taken: float) -> Attempt:
        """Write the Attempt record to SQLite and update domain performance."""
        # TODO: Implement in Phase 4
        raise NotImplementedError
