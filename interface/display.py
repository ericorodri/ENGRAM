import json
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from core.configuration import ProtectionLevel, DeltaOp
from memory.memory_encoder import MemoryEncoder
from memory.memory_decoder import MemoryDecoder
from memory.memory_store import MemoryStore
from intelligence.decision_engine import DecisionEngine
from compression.redundancy import TopologicalCheckpointer
from prompts.prompt_compiler import EngramPromptCompiler

HTML_UI = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>ENGRAM OS — Intelligent Memory Infrastructure</title>
<style>
  :root { --bg: #0f172a; --card: #1e293b; --accent: #38bdf8; --text: #f8fafc; --muted: #94a3b8; }
  body { font-family: system-ui, sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 24px; }
  .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 16px; margin-bottom: 24px; }
  .badge { background: #0284c7; padding: 6px 12px; border-radius: 999px; font-weight: bold; font-size: 14px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .card { background: var(--card); padding: 20px; border-radius: 12px; border: 1px solid #334155; }
  h2 { margin-top: 0; font-size: 18px; color: var(--accent); }
  input, select, textarea, button { width: 100%; box-sizing: border-box; margin-bottom: 10px; padding: 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: var(--text); font-size: 14px; }
  button { background: var(--accent); color: #0f172a; font-weight: bold; border: none; cursor: pointer; }
  button:hover { opacity: 0.9; }
  button.secondary { background: #334155; color: var(--text); }
  .item { padding: 8px; border-bottom: 1px solid #334155; display: flex; justify-content: space-between; font-size: 14px; }
  .tag { font-size: 11px; padding: 2px 6px; border-radius: 4px; background: #334155; color: var(--accent); }
  pre { background: #020617; padding: 12px; border-radius: 8px; white-space: pre-wrap; font-size: 13px; border: 1px solid #334155; }
</style>
</head>
<body>
  <div class="header">
    <div><strong>ENGRAM OS</strong> <span style="color:var(--muted)">| Procedural Memory & Prompt Engine</span></div>
    <div>
      <span class="badge" id="byteSize">0 bytes</span>
      <button class="secondary" style="width:auto; display:inline; margin-left:10px;" onclick="runCheckpoint()">⚡ Checkpoint Topológico</button>
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <h2>1. Prompt Studio (Compilador)</h2>
      <textarea id="intent" rows="3" placeholder="O que você quer pedir para a IA?"></textarea>
      <select id="model">
        <option value="general">Formato Padrão (GPT / Gemini)</option>
        <option value="claude">Formato XML (Claude)</option>
      </select>
      <button onclick="compilePrompt()">Compilar Prompt Enxuto</button>
      <pre id="compiledOutput">O prompt otimizado aparecerá aqui...</pre>
      <button class="secondary" onclick="copyPrompt()">📋 Copiar Prompt</button>
    </div>

    <div class="card">
      <h2>2. Memory Vault & Knowledge Graph</h2>
      <div style="display:flex; gap:8px;">
        <input id="key" placeholder="Chave (ex: stack)">
        <input id="val" placeholder="Valor (ex: C++)">
      </div>
      <select id="prot">
        <option value="ESSENTIAL">11 - Essencial (Imune)</option>
        <option value="ACTIVE" selected>10 - Ativa (Memória Rápida)</option>
        <option value="HISTORICAL">01 - Histórica (Compactável)</option>
        <option value="VOLATILE">00 - Volátil (Descartável)</option>
      </select>
      <button onclick="addFact()">Salvar Fato</button>

      <div style="display:flex; gap:8px; margin-top:10px;">
        <input id="src" placeholder="Origem (ex: stack)">
        <input id="tgt" placeholder="Destino (ex: baixa_latencia)">
      </div>
      <button class="secondary" onclick="addLink()">Conectar Nós (LINK)</button>
    </div>

    <div class="card">
      <h2>3. Estado Reconstruído (Memory Manager)</h2>
      <div id="stateList"></div>
    </div>

    <div class="card">
      <h2>4. Relações Topológicas (Grafo)</h2>
      <div id="linkList"></div>
    </div>
  </div>

<script>
async function refresh() {
  const res = await fetch('/api/state');
  const data = await res.json();
  document.getElementById('byteSize').innerText = data.bytes + ' bytes em disco';
  
  const stateDiv = document.getElementById('stateList');
  stateDiv.innerHTML = '';
  for (const [k, v] of Object.entries(data.memory.state)) {
    stateDiv.innerHTML += `<div class="item"><span><strong>${k}:</strong> ${v.value}</span><span class="tag">${v.protection}</span></div>`;
  }

  const linkDiv = document.getElementById('linkList');
  linkDiv.innerHTML = '';
  for (const l of data.memory.links) {
    linkDiv.innerHTML += `<div class="item"><span>${l.source} &rarr; ${l.target}</span><span class="tag">t=${l.t}</span></div>`;
  }
}

async function addFact() {
  const key = document.getElementById('key').value.trim();
  const value = document.getElementById('val').value.trim();
  const protection = document.getElementById('prot').value;
  if (!key || !value) return;
  await fetch('/api/fact', { method: 'POST', body: JSON.stringify({ key, value, protection }) });
  document.getElementById('key').value = '';
  document.getElementById('val').value = '';
  refresh();
}

async function addLink() {
  const source = document.getElementById('src').value.trim();
  const target = document.getElementById('tgt').value.trim();
  if (!source || !target) return;
  await fetch('/api/link', { method: 'POST', body: JSON.stringify({ source, target }) });
  document.getElementById('src').value = '';
  document.getElementById('tgt').value = '';
  refresh();
}

async function runCheckpoint() {
  await fetch('/api/checkpoint', { method: 'POST' });
  refresh();
}

async function compilePrompt() {
  const intent = document.getElementById('intent').value.trim();
  const model = document.getElementById('model').value;
  if (!intent) return;
  const res = await fetch('/api/compile', { method: 'POST', body: JSON.stringify({ intent, model }) });
  const data = await res.json();
  document.getElementById('compiledOutput').innerText = data.prompt;
}

function copyPrompt() {
  const text = document.getElementById('compiledOutput').innerText;
  navigator.clipboard.writeText(text);
  alert('Prompt copiado para a área de transferência!');
}

refresh();
</script>
</body>
</html>
"""

class EngramWebHandler(BaseHTTPRequestHandler):
    store = MemoryStore()
    decoder = MemoryDecoder()
    encoder = MemoryEncoder()
    access_counts = {}

    @classmethod
    def init_memory(cls):
        _, existing = cls.store.load()
        cls.encoder = MemoryEncoder()
        if existing.get("state"):
            for k, info in existing["state"].items():
                cls.encoder.encode_event(info["updated_at"], ProtectionLevel[info["protection"]], DeltaOp.ADD, k, info["value"])
            for l in existing.get("links", []):
                cls.encoder.encode_event(l["t"], ProtectionLevel.HISTORICAL, DeltaOp.LINK, l["source"], l["target"])

    def _send_json(self, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = HTML_UI.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            bundle = self.encoder.serialize_bundle()
            decoded = self.decoder.decode_bundle(bundle)
            self._send_json({"bytes": len(bundle), "memory": decoded})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        now = int(time.time()) % 65000

        if self.path == "/api/fact":
            bundle = self.encoder.serialize_bundle()
            decoded = self.decoder.decode_bundle(bundle)
            op = DeltaOp.UPD if data["key"] in decoded["state"] else DeltaOp.ADD
            self.encoder.encode_event(now, ProtectionLevel[data["protection"]], op, data["key"], data["value"])
            self.access_counts[data["key"]] = self.access_counts.get(data["key"], 0) + 1
            self.store.save(self.encoder)
            self._send_json({"status": "ok"})

        elif self.path == "/api/link":
            self.encoder.encode_event(now, ProtectionLevel.ACTIVE, DeltaOp.LINK, data["source"], data["target"])
            self.store.save(self.encoder)
            self._send_json({"status": "ok"})

        elif self.path == "/api/checkpoint":
            bundle = self.encoder.serialize_bundle()
            decoded = self.decoder.decode_bundle(bundle)
            cp = TopologicalCheckpointer(DecisionEngine())
            EngramWebHandler.encoder = cp.compact(self.encoder, decoded, now, self.access_counts)
            self.store.save(EngramWebHandler.encoder)
            self._send_json({"status": "ok"})

        elif self.path == "/api/compile":
            bundle = self.encoder.serialize_bundle()
            decoded = self.decoder.decode_bundle(bundle)
            prompt = EngramPromptCompiler(decoded).compile(data["intent"], target_model=data["model"])
            self._send_json({"prompt": prompt})

    def log_message(self, format, *args):
        pass  # Mantém o terminal limpo

def run_web(port: int = 8080):
    EngramWebHandler.init_memory()
    server = HTTPServer(("127.0.0.1", port), EngramWebHandler)
    url = f"http://127.0.0.1:{port}"
    print(f"ENGRAM OS Web Interface rodando em: {url}")
    print("Pressione Ctrl+C no terminal para encerrar.")
    webbrowser.open(url)
    server.serve_forever()
