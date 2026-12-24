import json, os, subprocess, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

HOME = Path.home(); WORK = (HOME / "workspace").resolve()
TOKEN = (HOME / ".pocket_token").read_text().strip()
RUN = {".py": "python {f}", ".js": "node {f}", ".sh": "bash {f}",
       ".c": "clang {f} -o {o} && {o}", ".cpp": "clang++ {f} -o {o} && {o}"}

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pocket</title><style>
body{margin:0;height:100dvh;display:flex;flex-direction:column;background:#000;color:#cfc;font:14px monospace}
button,input{background:#111;color:#cfc;border:1px solid #363;padding:8px;font:inherit}
iframe{flex:1;border:0}#side{display:none;position:fixed;inset:44px 20% 0 0;background:#050;background:#0a140a;overflow:auto;padding:8px}
#side button{display:block;width:100%;text-align:left;margin:4px 0}pre{white-space:pre-wrap}</style>
<div><button onclick="toggle()">Files</button> <button onclick="key()">Gemini key</button></div>
<div id="side"><div id="list"></div><button id="run" hidden>Run this file</button><pre id="out"></pre></div>
<iframe src="http://127.0.0.1:7681/TOKEN/"></iframe>
<script>
const $=id=>document.getElementById(id)
async function api(p,b){const r=await fetch(p,{method:'POST',headers:{'X-Token':'TOKEN'},body:JSON.stringify(b||{})});return r.json()}
async function toggle(){const s=$('side');if(s.style.display=='block'){s.style.display='none';return}s.style.display='block'
 $('list').textContent='';(await api('/list')).files.forEach(f=>{const b=document.createElement('button');b.textContent=f;b.onclick=()=>view(f);$('list').append(b)})}
async function view(f){$('out').textContent=(await api('/view',{f})).text;$('run').hidden=false
 $('run').onclick=async()=>{if(!confirm('Run '+f+'?'))return;$('out').textContent='Running...';$('out').textContent=(await api('/run',{f})).text}}
async function key(){const k=prompt('Paste your Gemini API key. It will be tested.');if(k)alert((await api('/key',{k:k.trim()})).text)}
</script>"""

def inside(name):
    p = (WORK / name).resolve()
    if WORK not in p.parents: raise ValueError("Outside workspace")
    return p

def set_key(k):
    if not k.replace("-", "").replace("_", "").replace(".", "").isalnum(): return "That does not look like a key"
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",
        json.dumps({"contents": [{"parts": [{"text": "Say OK"}]}]}).encode(),
        {"x-goog-api-key": k, "Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30).read()
    env = HOME / ".hermes/.env"
    old = env.read_text().splitlines() if env.exists() else []
    env.write_text("\n".join([l for l in old if not l.startswith("GEMINI_API_KEY=")] + ["GEMINI_API_KEY=" + k]) + "\n")
    env.chmod(0o600)
    subprocess.run(["tmux", "respawn-pane", "-k", "-t", "hermes", "hermes; exec bash"])
    return "Key works. Saved, and Hermes restarted."

class H(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", code=200):
        self.send_response(code); self.send_header("Content-Type", kind + "; charset=utf-8"); self.end_headers()
        self.wfile.write(body.encode())
    def do_GET(self):
        if parse_qs(urlparse(self.path).query).get("t") != [TOKEN]: return self.send("Open with: pocket", "text/plain", 403)
        self.send(PAGE.replace("TOKEN", TOKEN), "text/html")
    def do_POST(self):
        if self.headers.get("X-Token") != TOKEN: return self.send("{}", code=403)
        d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
        try:
            if self.path == "/list":
                return self.send(json.dumps({"files": sorted(str(p.relative_to(WORK)) for p in WORK.rglob("*") if p.is_file())[:300]}))
            if self.path == "/key": text = set_key(d["k"])
            elif self.path == "/view": text = inside(d["f"]).read_text(errors="replace")[:20000]
            else:
                f = inside(d["f"])
                if f.suffix not in RUN: text = "I can run .py .js .sh .c .cpp"
                else:
                    cmd = RUN[f.suffix].format(f='"$1"', o='"$2"')
                    r = subprocess.run(["bash", "-c", cmd, "run", str(f), str(HOME / ".pocket_bin")],
                                       cwd=f.parent, capture_output=True, text=True, timeout=60)
                    text = (r.stdout + r.stderr)[-8000:] or "Done, no output"
        except Exception as e:
            text = "Failed: " + str(e)
        self.send(json.dumps({"text": text}))
    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
