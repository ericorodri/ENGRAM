class PromptBenchmark:
    @staticmethod
    def estimate_tokens(text: str) -> int:
        # Regra padrão de mercado: ~4 caracteres por token em português/código
        return max(1, round(len(text) / 4))

    def compare(self, verbose_human_prompt: str, engram_prompt: str, required_keywords: list) -> dict:
        orig_tokens = self.estimate_tokens(verbose_human_prompt)
        opt_tokens = self.estimate_tokens(engram_prompt)
        reduction_pct = round(((orig_tokens - opt_tokens) / orig_tokens) * 100, 1) if orig_tokens > 0 else 0.0

        # Verifica retenção determinística de restrições/requisitos
        retained = [kw for kw in required_keywords if kw.lower() in engram_prompt.lower()]
        retention_pct = round((len(retained) / len(required_keywords)) * 100, 1) if required_keywords else 100.0

        return {
            "original_tokens": orig_tokens,
            "engram_tokens": opt_tokens,
            "token_reduction_pct": reduction_pct,
            "constraint_retention_pct": retention_pct,
            "retained_constraints": retained,
        }
