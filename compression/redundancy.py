from core.configuration import ProtectionLevel, DeltaOp, DELTA_STRUCT
from memory.memory_encoder import MemoryEncoder
from intelligence.decision_engine import DecisionEngine

class TopologicalCheckpointer:
    def __init__(self, decision_engine: DecisionEngine):
        self.engine = decision_engine

    def compact(self, encoder: MemoryEncoder, decoded: dict, current_time: int, access_counts: dict) -> MemoryEncoder:
        state = decoded["state"]
        links = decoded["links"]

        # Calcula grau de centralidade (quantas conexões cada nó possui)
        centrality = {}
        for link in links:
            centrality[link["source"]] = centrality.get(link["source"], 0) + 1
            centrality[link["target"]] = centrality.get(link["target"], 0) + 1

        new_encoder = MemoryEncoder()
        surviving_keys = set()

        # 1. Avalia cada nó pelo Score R(n) e Bitmask
        for key, info in state.items():
            prot = ProtectionLevel[info["protection"]]
            freq = access_counts.get(key, 1)
            delta_t = max(0, current_time - info["updated_at"])
            cent = centrality.get(key, 0)

            score = self.engine.calculate_relevance(freq, delta_t, cent)
            action = self.engine.evaluate_action(prot, score, cent)

            if action != "DISCARD":
                surviving_keys.add(key)
                # Registra apenas o estado líquido consolidado (Checkpoint)
                new_encoder.encode_event(info["updated_at"], prot, DeltaOp.ADD, key, info["value"])

        # 2. Preserva as relações topológicas (Arestas Invariantes)
        for link in links:
            if link["source"] in surviving_keys or link["target"] in surviving_keys:
                new_encoder.encode_event(link["t"], ProtectionLevel.HISTORICAL, DeltaOp.LINK, link["source"], link["target"])

        return new_encoder
