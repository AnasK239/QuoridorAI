from dataclasses import dataclass


@dataclass
class SearchStatistics:
    nodes_visited: int = 0
    leaf_evaluations: int = 0
    cutoffs: int = 0
    tt_hits: int = 0
    max_depth_completed: int = 0
    elapsed_sec: float = 0.0
    stopped_reason: str = "completed"