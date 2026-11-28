import json
import zlib
from core.configuration import ProtectionLevel, DeltaOp, DELTA_STRUCT

class MemoryDecoder:
    def decode_bundle(self, bundle: bytes) -> dict:
        sym_len = int.from_bytes(bundle[:2], 'big')
        id_to_symbol = {int(k): v for k, v in json.loads(zlib.decompress(bundle[2:2 + sym_len])).items()}
        delta_stream = bundle[2 + sym_len:]

        state = {}
        history = []
        links = []
        current_time = 0

        for i in range(0, len(delta_stream), DELTA_STRUCT.size):
            rel_time, ctrl, k_id, v_id = DELTA_STRUCT.unpack(delta_stream[i:i + DELTA_STRUCT.size])
            current_time += rel_time
            prot = ProtectionLevel((ctrl >> 2) & 0b11)
            op = DeltaOp(ctrl & 0b11)

            key, val = id_to_symbol[k_id], id_to_symbol[v_id]

            if op in (DeltaOp.ADD, DeltaOp.UPD):
                prev = state.get(key, {}).get("value")
                state[key] = {"value": val, "protection": prot.name, "updated_at": current_time}
                if op == DeltaOp.UPD and prev:
                    history.append({"t": current_time, "key": key, "from": prev, "to": val})
            elif op == DeltaOp.LINK:
                links.append({"source": key, "target": val, "t": current_time})
            elif op == DeltaOp.DEL and key in state:
                if state[key]["protection"] != ProtectionLevel.ESSENTIAL.name:
                    del state[key]

        return {"state": state, "history": history, "links": links}
