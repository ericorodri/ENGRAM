import struct
from enum import IntEnum

class ProtectionLevel(IntEnum):
    VOLATILE = 0b00    # 00: Descartável se relevância cair
    HISTORICAL = 0b01  # 01: Compactável em Checkpoint Topológico
    ACTIVE = 0b10      # 10: Preservada na memória rápida
    ESSENTIAL = 0b11   # 11: Imune (nunca descartada automaticamente)

class DeltaOp(IntEnum):
    ADD = 0b00   # Adiciona novo fato
    UPD = 0b01   # Atualiza valor existente (preservando evolução)
    DEL = 0b10   # Remoção lógica
    LINK = 0b11  # Aresta de dependência explícita entre dois nós

# 7 bytes por evento: Tempo relativo (2B) | Controle (1B) | ID Chave (2B) | ID Valor (2B)
DELTA_STRUCT = struct.Struct(">HBHH")

# Parâmetros do Adaptive Memory (Fórmula de Relevância Blindada)
EPSILON = 1.0
DEFAULT_WEIGHTS = {
    "active_project": {"wf": 0.2, "wt": 0.5, "wc": 0.3},
    "knowledge_base": {"wf": 0.3, "wt": 0.2, "wc": 0.5},
}
RETENTION_THRESHOLD = 0.25
