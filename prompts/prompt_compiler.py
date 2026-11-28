class EngramPromptCompiler:
    def __init__(self, decoded_memory: dict):
        self.state = decoded_memory.get("state", {})
        self.links = decoded_memory.get("links", [])
        self.history = decoded_memory.get("history", [])

    def compile(self, user_intent: str, domain_filter: list = None, target_model: str = "general") -> str:
        # 1. Filtra contexto relevante (evita contaminação entre domínios)
        active_facts = []
        for key, info in self.state.items():
            if domain_filter and key not in domain_filter and info["protection"] != "ESSENTIAL":
                continue
            active_facts.append(f"- {key}: {info['value']}")

        # 2. Extrai dependências topológicas relevantes
        relations = [f"- {l['source']} -> {l['target']}" for l in self.links]

        # 3. Monta estrutura compacta e adaptada ao modelo de destino
        context_block = "\n".join(active_facts) if active_facts else "- Nenhum contexto prévio."
        rel_block = "\n".join(relations) if relations else ""

        if target_model == "claude":
            prompt = (
                f"<context>\n{context_block}\n"
                + (f"<relations>\n{rel_block}\n</relations>\n" if rel_block else "")
                + f"</context>\n<task>\n{user_intent.strip()}\n</task>"
            )
        else:
            prompt = (
                f"CONTEXTO ATIVO:\n{context_block}\n"
                + (f"DEPENDÊNCIAS:\n{rel_block}\n" if rel_block else "")
                + f"\nTAREFA:\n{user_intent.strip()}"
            )

        return prompt
