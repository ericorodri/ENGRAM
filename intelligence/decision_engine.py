import math
from core.configuration import ProtectionLevel, EPSILON, DEFAULT_WEIGHTS, RETENTION_THRESHOLD

class DecisionEngine:
    def __init__(self, profile: str = "active_project"):
        self.weights = DEFAULT_WEIGHTS.get(profile, DEFAULT_WEIGHTS["active_project"])

    def calculate_relevance(self, frequency: int, delta_t: int, centrality: int) -> float:
        wf = self.weights["wf"]
        wt = self.weights["wt"]
        wc = self.weights["wc"]

        freq_score = wf * math.log(1 + max(0, frequency))
        recency_score = wt / (max(0, delta_t) + EPSILON)
        centrality_score = wc * max(0, centrality)

        return round(freq_score + recency_score + centrality_score, 4)

    def evaluate_action(self, protection: ProtectionLevel, score: float, in_degree: int) -> str:
        if protection == ProtectionLevel.ESSENTIAL:
            return "KEEP_IMMUNE"
        if protection == ProtectionLevel.ACTIVE and score >= RETENTION_THRESHOLD:
            return "KEEP_HOT"
        if protection == ProtectionLevel.VOLATILE and score < RETENTION_THRESHOLD and in_degree == 0:
            return "DISCARD"
        return "COMPACT_CHECKPOINT"
