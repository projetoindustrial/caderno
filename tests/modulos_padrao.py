"""Registra os resultados padrão de cada módulo e compara com a referência.
Uso: python3 tests/modulos_padrao.py            (compara; sai com 1 se algo mudou)
     python3 tests/modulos_padrao.py --gravar   (grava a referência, após conferir a mudança)"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(RAIZ, "tests", "modulos_padrao.json")


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def medir():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=RAIZ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(service_workers="block", locale="pt-BR", timezone_id="America/Sao_Paulo")
        erros = []
        g.on("pageerror", lambda e: erros.append(str(e)[:200]))
        g.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        g.goto("http://127.0.0.1:%d/" % srv.server_port)
        g.wait_for_timeout(1500)
        res = {}
        for m in g.eval_on_selector_all(".tab[data-target]", "l => l.map(e => e.dataset.target)"):
            res[m] = g.evaluate("""m => { document.querySelector(`.tab[data-target="${m}"]`).click();
                const s = document.querySelector(`.module[data-module="${m}"]`);
                return [...s.querySelectorAll('.readout-value, .alert:not([hidden])')]
                    .map(e => e.textContent.replace(/\\s+/g, ' ').trim()); }""", m)
        b.close()
    srv.shutdown()
    return res, erros


res, erros = medir()
if erros:
    sys.exit("erros de script: %s" % erros[:3])
if "--gravar" in sys.argv:
    json.dump(res, open(REF, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    print("gravado: %d módulos, %d valores" % (len(res), sum(map(len, res.values()))))
    sys.exit()
ref = json.load(open(REF, encoding="utf-8"))
mudou = sorted(m for m in set(ref) | set(res) if ref.get(m) != res.get(m))
for m in mudou:
    print("MUDOU", m, "\n  antes:", ref.get(m), "\n  agora:", res.get(m))
print("%d módulos conferidos, %d mudaram" % (len(res), len(mudou)))
sys.exit(1 if mudou else 0)
