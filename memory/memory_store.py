import os
from memory.memory_encoder import MemoryEncoder
from memory.memory_decoder import MemoryDecoder

class MemoryStore:
    def __init__(self, filepath: str = "data/memory/vault.engram"):
        self.filepath = filepath
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)

    def save(self, encoder: MemoryEncoder) -> int:
        bundle = encoder.serialize_bundle()
        with open(self.filepath, "wb") as f:
            f.write(bundle)
        return len(bundle)

    def load(self) -> tuple[MemoryEncoder, dict]:
        if not os.path.exists(self.filepath):
            return MemoryEncoder(), {"state": {}, "history": [], "links": []}
        
        with open(self.filepath, "rb") as f:
            bundle = f.read()
        
        decoder = MemoryDecoder()
        decoded = decoder.decode_bundle(bundle)
        
        # Reconstrói o encoder com o estado carregado para continuar gravando
        encoder = MemoryEncoder()
        return encoder, decoded
