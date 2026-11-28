import time
from core.configuration import ProtectionLevel, DeltaOp
from memory.memory_encoder import MemoryEncoder
from memory.memory_decoder import MemoryDecoder
from memory.memory_store import MemoryStore
from intelligence.decision_engine import DecisionEngine
from compression.redundancy import TopologicalCheckpointer
from prompts.prompt_compiler import EngramPromptCompiler

def run_cli():
    store = MemoryStore()
    encoder = MemoryEncoder()
    decoder = MemoryDecoder()
    access_counts = {}

    # Carregamento seguro do arquivo .engram em disco
    _, existing = store.load()
    if existing.get("state"):
        for k, info in existing["state"].items():
            encoder.encode_event(info["updated_at"], ProtectionLevel[info["protection"]], DeltaOp.ADD, k, info["value"])
        for l in existing.get("links", []):
            encoder.encode_event(l["t"], ProtectionLevel.HISTORICAL, DeltaOp.LINK, l["source"], l["target"])

    while True:
        bundle = encoder.serialize_bundle()
        decoded = decoder.decode_bundle(bundle)

        print(f"\n=== ENGRAM OS ({len(bundle)} bytes em disco) ===")
        print("1. [Memory Vault] Adicionar / Atualizar Fato")
        print("2. [Knowledge Graph] Criar Relação (LINK)")
        print("3. [Memory Manager] Visualizar Estado e Grafo")
        print("4. [Adaptive Memory] Rodar Checkpoint Topológico")
        print("5. [Prompt Studio] Compilar Prompt Inteligente")
        print("0. Sair")

        op = input("\nEscolha uma opção: ").strip()

        if op == "1":
            key = input("Chave/Conceito (ex: stack, estilo): ").strip()
            val = input("Valor (ex: C++, direto): ").strip()

            # Detector de Contradições em Memórias Essenciais
            if key in decoded["state"]:
                current = decoded["state"][key]
                if current["protection"] == ProtectionLevel.ESSENTIAL.name and current["value"] != val:
                    print(f"\n[ALERTA DE CONTRADIÇÃO] '{key}' é ESSENCIAL com valor '{current['value']}'.")
                    confirm = input("Deseja realmente evoluir esse valor mantendo o histórico? (s/n): ").strip().lower()
                    if confirm != "s":
                        print("Alteração cancelada. Memória essencial preservada.")
                        continue

            prot_in = input("Proteção [1=Essencial, 2=Ativa, 3=Histórica, 4=Volátil]: ").strip()
            prot_map = {"1": ProtectionLevel.ESSENTIAL, "2": ProtectionLevel.ACTIVE, "3": ProtectionLevel.HISTORICAL, "4": ProtectionLevel.VOLATILE}
            prot = prot_map.get(prot_in, ProtectionLevel.ACTIVE)

            delta_op = DeltaOp.UPD if key in decoded["state"] else DeltaOp.ADD
            encoder.encode_event(int(time.time()) % 65000, prot, delta_op, key, val)
            access_counts[key] = access_counts.get(key, 0) + 1
            size = store.save(encoder)
            print(f"Salvo! Tamanho atual: {size} bytes.")

        elif op == "2":
            src = input("Nó de origem (ex: stack): ").strip()
            tgt = input("Nó de destino (ex: baixa_latencia): ").strip()
            encoder.encode_event(int(time.time()) % 65000, ProtectionLevel.ACTIVE, DeltaOp.LINK, src, tgt)
            size = store.save(encoder)
            print(f"Relação '{src} -> {tgt}' gravada! ({size} bytes)")

        elif op == "3":
            print("\n--- ESTADO ATUAL ---")
            for k, v in decoded["state"].items():
                access_counts[k] = access_counts.get(k, 0) + 1
                print(f"• {k}: {v['value']} [{v['protection']}]")
            print("\n--- RELAÇÕES (GRAFO) ---")
            for l in decoded["links"]:
                print(f"• {l['source']} -> {l['target']}")
            if decoded["history"]:
                print("\n--- HISTÓRICO DE EVOLUÇÃO ---")
                for h in decoded["history"]:
                    print(f"• [t={h['t']}] {h['key']}: '{h['from']}' -> '{h['to']}'")

        elif op == "4":
            before = len(bundle)
            cp = TopologicalCheckpointer(DecisionEngine())
            encoder = cp.compact(encoder, decoded, int(time.time()) % 65000, access_counts)
            after = store.save(encoder)
            print(f"Checkpoint concluído: {before} bytes -> {after} bytes.")

        elif op == "5":
            intent = input("O que você quer pedir para a IA?: ").strip()
            model = input("Modelo alvo [general / claude]: ").strip() or "general"
            compiler = EngramPromptCompiler(decoded)
            print("\n--- COPIE E COLE NA SUA IA ---")
            print(compiler.compile(intent, target_model=model))
            print("------------------------------")

        elif op == "0":
            break
