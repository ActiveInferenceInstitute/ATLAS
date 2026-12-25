"""
iQuery class - Itemized query management for ATLAS.

The iQuery class manages and facilitates the resolution of requests
for information and leverages the latent information in such requests.
"""

import logging
from typing import Dict, List, Any, Optional, Set, Iterable, Tuple
from datetime import datetime
import uuid
from enum import Enum

logger = logging.getLogger(__name__)


class QueryStatus(Enum):
    """Status of an iQuery."""
    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class QueryPriority(Enum):
    """Priority levels for query execution."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


class iQuery:
    """
    Itemized query class for managing information requests.

    iQueries manage and facilitate the resolution of requests for
    information and leverage the latent information in such requests
    through dynamic typing and prompt interfaces.
    """

    def __init__(
        self,
        query_id: Optional[str] = None,
        ref_id: Optional[str] = None,
        query_text: Optional[str] = None,
        prompts: Optional[List[str]] = None,
        target_patterns: Optional[List[str]] = None,
        context: Optional[Dict[str, Any]] = None,
        priority: QueryPriority = QueryPriority.NORMAL
    ):
        """
        Initialize an iQuery.

        Args:
            query_id: Unique identifier for the query
            ref_id: Reference ID for cross-system linking
            query_text: The actual query text or description
            prompts: List of prompt interface IDs to use
            target_patterns: Patterns this query is expected to reveal
            context: Additional context for query execution
            priority: Priority level for execution
        """
        self.id = query_id or str(uuid.uuid4())
        self.ref_id = ref_id or str(uuid.uuid4())
        self.query_text = query_text or ""
        self.prompts: List[str] = prompts or []
        self.target_patterns: List[str] = target_patterns or []
        self.context: Dict[str, Any] = context or {}
        self.priority = priority

        # Query execution state
        self.status = QueryStatus.PENDING
        self.created_at = datetime.now()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.error_message: Optional[str] = None

        # Results and responses
        self.results: List[Dict[str, Any]] = []
        self.response_entities: Set[str] = set()
        self.derived_patterns: Set[str] = set()

        # Query metadata
        self.execution_time: Optional[float] = None
        self.quality_score: float = 0.0
        self.confidence_score: float = 0.0

        logger.info(f"Created iQuery: {self.id}")

    def add_prompt(self, prompt_id: str) -> bool:
        """
        Add a prompt interface to this query.

        Args:
            prompt_id: The prompt interface identifier

        Returns:
            True if prompt was added, False if already exists
        """
        try:
            if prompt_id not in self.prompts:
                self.prompts.append(prompt_id)
                logger.debug(f"Added prompt {prompt_id} to iQuery {self.id}")
                return True
            return False
        except (TypeError, AttributeError, ValueError) as e:
            logger.error(f"Failed to add prompt to iQuery {self.id}: {e}")
            return False

    def remove_prompt(self, prompt_id: str) -> bool:
        """Remove a prompt interface from this query."""
        try:
            if prompt_id in self.prompts:
                self.prompts.remove(prompt_id)
                logger.debug(
                    f"Removed prompt {prompt_id} from iQuery {self.id}"
                )
                return True
            return False
        except (TypeError, AttributeError, ValueError) as e:
            logger.error(f"Failed to remove prompt from iQuery {self.id}: {e}")
            return False

    def add_target_pattern(self, pattern_id: str) -> bool:
        """
        Add a target pattern that this query is expected to reveal.

        Args:
            pattern_id: The pattern identifier

        Returns:
            True if pattern was added, False if already exists
        """
        try:
            if pattern_id not in self.target_patterns:
                self.target_patterns.append(pattern_id)
                logger.debug(
                    f"Added target pattern {pattern_id} to iQuery {self.id}"
                )
                return True
            return False
        except (TypeError, AttributeError, ValueError) as e:
            logger.error(
                f"Failed to add target pattern to iQuery {self.id}: {e}"
            )
            return False

    def set_context(self, key: str, value: Any) -> None:
        """Set a context variable for this query."""
        self.context[key] = value
        logger.debug(f"Set context {key} for iQuery {self.id}")

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get a context variable value."""
        return self.context.get(key, default)

    def start_execution(self) -> bool:
        """Mark the query as started."""
        try:
            if self.status == QueryStatus.PENDING:
                started_at = datetime.now()
                state = self._compute_result_state(
                    self.results, self.execution_time
                )
                self.status = QueryStatus.EXECUTING
                self.started_at = started_at
                self._apply_result_state(state)
                logger.info(f"Started execution of iQuery {self.id}")
                return True
            return False
        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(f"Failed to start iQuery {self.id}: {e}")
            return False

    def complete_execution(
        self, results: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """
        Mark the query as completed with optional results.

        Args:
            results: Optional results to add to the query

        Returns:
            True if query was completed successfully
        """
        try:
            if self.status == QueryStatus.EXECUTING:
                completed_at = datetime.now()
                execution_time = self.execution_time
                if self.started_at:
                    execution_time = (
                        completed_at - self.started_at
                    ).total_seconds()
                pending = list(results) if results is not None else []
                combined = [*self.results, *pending]
                state = self._compute_result_state(
                    combined, execution_time
                )

                self.status = QueryStatus.COMPLETED
                self.completed_at = completed_at
                self.execution_time = execution_time
                self.results.extend(pending)
                self._apply_result_state(state)

                logger.info(
                    f"Completed iQuery {self.id} in {self.execution_time}s"
                )
                return True
            return False
        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(f"Failed to complete iQuery {self.id}: {e}")
            return False

    def fail_execution(self, error_message: str) -> bool:
        """
        Mark the query as failed with an error message.

        Args:
            error_message: Description of the failure

        Returns:
            True if query was marked as failed
        """
        try:
            completed_at = datetime.now()
            execution_time = self.execution_time
            if self.started_at:
                execution_time = (
                    completed_at - self.started_at
                ).total_seconds()
            state = self._compute_result_state(self.results, execution_time)

            self.status = QueryStatus.FAILED
            self.error_message = error_message
            self.completed_at = completed_at
            self.execution_time = execution_time
            self._apply_result_state(state)

            logger.error(f"iQuery {self.id} failed: {error_message}")
            return True
        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(f"Failed to mark iQuery {self.id} as failed: {e}")
            return False

    def cancel_execution(self) -> bool:
        """Cancel the query execution."""
        try:
            if self.status in [QueryStatus.PENDING, QueryStatus.EXECUTING]:
                completed_at = datetime.now()
                execution_time = self.execution_time
                if self.started_at:
                    execution_time = (
                        completed_at - self.started_at
                    ).total_seconds()
                state = self._compute_result_state(
                    self.results, execution_time
                )

                self.status = QueryStatus.CANCELLED
                self.completed_at = completed_at
                self.execution_time = execution_time
                self._apply_result_state(state)

                logger.info(f"Cancelled iQuery {self.id}")
                return True
            return False
        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(f"Failed to cancel iQuery {self.id}: {e}")
            return False

    def add_result(self, result: Dict[str, Any]) -> bool:
        """
        Add a result to this query.

        Args:
            result: Result data to add

        Returns:
            True if result was added successfully
        """
        try:
            self._add_results((result,))

            logger.debug(f"Added result to iQuery {self.id}")
            return True
        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(f"Failed to add result to iQuery {self.id}: {e}")
            return False

    def clear_results(self) -> None:
        """Clear all results from this query."""
        self.results.clear()
        self._refresh_result_state()
        logger.debug(f"Cleared results for iQuery {self.id}")

    def _add_results(self, results: Iterable[Dict[str, Any]]) -> None:
        """Validate and ingest results without leaving partial state."""
        pending = list(results)
        combined = [*self.results, *pending]
        state = self._compute_result_state(combined, self.execution_time)
        self.results.extend(pending)
        self._apply_result_state(state)

    def _compute_result_state(
        self,
        results: Iterable[Dict[str, Any]],
        execution_time: Optional[float],
    ) -> Tuple[Set[str], Set[str], float, float]:
        """Compute result indexes and scores without mutating query state."""
        result_list = list(results)
        response_entities: Set[str] = set()
        derived_patterns: Set[str] = set()

        for result in result_list:
            if not isinstance(result, dict):
                raise TypeError(
                    "Query results must be mappings, got "
                    f"{type(result).__name__}"
                )
            if 'entity_id' in result:
                response_entities.add(result['entity_id'])
            if 'derived_patterns' in result:
                derived_patterns.update(result['derived_patterns'])

        if not result_list:
            return response_entities, derived_patterns, 0.0, 0.0

        # Keep the existing quality and confidence formulas.
        result_count_score = min(len(result_list) / 10.0, 0.4)
        entity_diversity_score = min(len(response_entities) / 5.0, 0.3)
        pattern_discovery_score = min(len(derived_patterns) / 3.0, 0.2)
        execution_efficiency_score = (
            0.1 if execution_time and execution_time < 5.0 else 0.0
        )
        quality_score = (
            result_count_score + entity_diversity_score
            + pattern_discovery_score + execution_efficiency_score
        )

        base_confidence = 0.5
        result_consistency = 0.3 if len(result_list) > 1 else 0.1
        pattern_alignment = 0.2 if derived_patterns else 0.0
        confidence_score = min(
            base_confidence + result_consistency + pattern_alignment, 1.0
        )
        return (
            response_entities, derived_patterns,
            quality_score, confidence_score
        )

    def _apply_result_state(
        self,
        state: Tuple[Set[str], Set[str], float, float],
    ) -> None:
        """Commit a previously computed result state atomically."""
        response_entities, derived_patterns, quality, confidence = state
        self.response_entities.clear()
        self.response_entities.update(response_entities)
        self.derived_patterns.clear()
        self.derived_patterns.update(derived_patterns)
        self.quality_score = quality
        self.confidence_score = confidence

    def _refresh_result_state(self) -> None:
        """Reconcile indexes and scores with the mutable result list."""
        state = self._compute_result_state(self.results, self.execution_time)
        self._apply_result_state(state)

    def calculate_quality_score(self) -> float:
        """
        Calculate quality score based on results and execution.

        Returns:
            Quality score between 0.0 and 1.0
        """
        try:
            self._refresh_result_state()
            return self.quality_score

        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(
                f"Failed to calculate quality score for iQuery {self.id}: {e}"
            )
            return 0.0

    def calculate_confidence_score(self) -> float:
        """
        Calculate confidence score based on result consistency.

        Returns:
            Confidence score between 0.0 and 1.0
        """
        try:
            self._refresh_result_state()
            return self.confidence_score

        except (TypeError, ValueError, KeyError, AttributeError) as e:
            logger.error(
                f"Failed to calculate confidence score "
                f"for iQuery {self.id}: {e}"
            )
            return 0.0

    def get_statistics(self) -> Dict[str, Any]:
        """Get execution and performance statistics."""
        self.calculate_quality_score()
        return {
            'status': self.status.value,
            'execution_time': self.execution_time,
            'result_count': len(self.results),
            'response_entity_count': len(self.response_entities),
            'derived_pattern_count': len(self.derived_patterns),
            'quality_score': self.quality_score,
            'confidence_score': self.confidence_score,
            'priority': self.priority.value,
            'created_at': self.created_at.isoformat(),
            'started_at': (
                self.started_at.isoformat() if self.started_at else None
            ),
            'completed_at': (
                self.completed_at.isoformat() if self.completed_at else None
            )
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert iQuery to dictionary representation."""
        statistics = self.get_statistics()
        return {
            'id': self.id,
            'ref_id': self.ref_id,
            'query_text': self.query_text,
            'prompts': self.prompts,
            'target_patterns': self.target_patterns,
            'context': self.context,
            'priority': self.priority.value,
            'status': self.status.value,
            'results': self.results,
            'response_entities': list(self.response_entities),
            'derived_patterns': list(self.derived_patterns),
            'error_message': self.error_message,
            'statistics': statistics
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'iQuery':
        """Create iQuery from dictionary representation."""
        query = cls(
            query_id=data['id'],
            ref_id=data['ref_id'],
            query_text=data['query_text'],
            prompts=data['prompts'],
            target_patterns=data['target_patterns'],
            context=data['context'],
            priority=QueryPriority(data['priority'])
        )

        # Restore execution state
        query.status = QueryStatus(data['status'])
        query.error_message = data.get('error_message')

        # Restore timestamps if present in statistics
        stats = data.get('statistics', {})
        if stats.get('created_at'):
            query.created_at = datetime.fromisoformat(stats['created_at'])
        if stats.get('started_at'):
            query.started_at = datetime.fromisoformat(stats['started_at'])
        if stats.get('completed_at'):
            query.completed_at = datetime.fromisoformat(stats['completed_at'])

        query.execution_time = stats.get('execution_time')
        query._add_results(data.get('results', []))

        return query

    def __str__(self) -> str:
        return (
            f"iQuery(id='{self.id}', status={self.status.value}, "
            f"results={len(self.results)})"
        )

    def __repr__(self) -> str:
        return (f"iQuery(id='{self.id}', query_text='{self.query_text}', "
                f"status={self.status.value}, prompts={len(self.prompts)})")