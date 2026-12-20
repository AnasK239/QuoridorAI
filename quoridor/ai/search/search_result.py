from dataclasses import dataclass , field

from quoridor.ai.search.search_statistics import SearchStatistics
from quoridor.model.models import Action

@dataclass
class SearchResult:
    action: Action | None
    value: float
    stats: SearchStatistics = field(default_factory=SearchStatistics)