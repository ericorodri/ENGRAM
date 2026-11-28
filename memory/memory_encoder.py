import json
import zlib
from core.configuration import ProtectionLevel, DeltaOp, DELTA_STRUCT

class MemoryEncoder:
    def __init__(self):
        self.symbol_to_id = {}
        self.id_to_symbol = {}
        self.next_id = 1
        self.deltas = bytearray()
        self.last_timestamp = 0

    def get_or_create_id(self, text: str) -> int:
        if text not in self.symbol_to_id:
            self.symbol_to_id[text] = self.next_id
            self.id_to_symbol[self.next_id] = text
            self.next_id += 1
        return self.symbol_to_id[text]

    def encode_event(self, timestamp: int, protection: ProtectionLevel, op: DeltaOp, key: str, value: str) -> bytes:
        rel_time = max(0, timestamp - self.last_timestamp)
        self.last_timestamp = timestamp

        k_id = self.get_or_create_id(key)
        v_id = self.get_or_create_id(value)
        control_byte = ((protection & 0b11) << 2) | (op & 0b11)

        packed = DELTA_STRUCT.pack(min(rel_time, 65535), control_byte, k_id, v_id)
        self.deltas.extend(packed)
        return packed

    def serialize_bundle(self) -> bytes:
        symbols_compressed = zlib.compress(json.dumps(self.id_to_symbol, separators=(',', ':')).encode('utf-8'))
        header = len(symbols_compressed).to_bytes(2, 'big')
        return header + symbols_compressed + bytes(self.deltas)
