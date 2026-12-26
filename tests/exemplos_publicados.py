"""Compara três cálculos com exemplos resolvidos publicados. Uso: python3 tests/exemplos_publicados.py

Darcy-Weisbach: óleo (nu=1e-5 m²/s), 0,2 m³/s, 500 m, D=200 mm, eps=0,26 mm; publicado hf = 117 m (exemplo atribuído a White).
  https://www.slideshare.net/slideshow/hydraulic-losses-in-pipe/61282066
  O módulo usa a viscosidade da água; aqui são testadas as funções de cálculo, não a tela.
NPSH disponível: água a 80 °C, sucção 2 m abaixo da bomba; publicado 3,324 m (K. Dusling).
  https://kdusling.github.io/teaching/Applied-Fluids/examples/13_55.html
Trocador: Incropera, exemplo 11.1; publicado DTML 43,2 K e área 5,178 m² com U = 38,1.
  https://build.openmodelica.org/Documentation/TRANSFORM.HeatExchangers.Examples.IncroperaAndDeWitt.Example_11_1_Area.html
"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def numero(g, ident):
    return float(g.text_content("#" + ident).split()[0].replace(",", "."))


def campos(g, modulo, valores):
    g.evaluate("""([m, v]) => { document.querySelector(`.tab[data-target="${m}"]`).click();
        for (const [k, x] of Object.entries(v)) { const e = document.getElementById(k); e.value = x;
          e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); } }""",
               [modulo, valores])


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=RAIZ))
threading.Thread(target=srv.serve_forever, daemon=True).start()
falhas = []


def conferir(nome, obtido, publicado, tol):
    ok = abs(obtido - publicado) <= tol
    print("%s %s: obtido %.3f, publicado %s" % ("OK   " if ok else "FALHA", nome, obtido, publicado))
    if not ok:
        falhas.append(nome)


with sync_playwright() as p:
    b = p.chromium.launch()
    g = b.new_page(service_workers="block")
    g.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
    g.goto("http://127.0.0.1:%d/" % srv.server_port)
    g.wait_for_timeout(1500)
    hf = g.evaluate("""() => { const v = velocidade(0.2, 0.2), re = v * 0.2 / 1e-5;
        return perdaDarcy(fatorAtritoColebrook(re, 0.26 / 200), 500, 0.2, v); }""")
    conferir("Darcy-Weisbach hf (m)", hf, 117, 1)
    campos(g, "npsh", {"npsh-patm": "101.8", "npsh-pv": "48.04", "npsh-rho": "971.46", "npsh-hz": "-2", "npsh-hf": "0.317"})
    conferir("NPSHd (m)", numero(g, "npsh-d"), 3.324, 0.01)
    campos(g, "troca", {"troca-th1": "100", "troca-th2": "60", "troca-tc1": "30", "troca-tc2": "40.2",
                        "troca-arranjo": "contracorrente", "troca-q": "8.524", "troca-u": "38.1"})
    conferir("DTML (K)", numero(g, "troca-lmtd"), 43.2, 0.05)
    conferir("Área (m²)", numero(g, "troca-area"), 5.178, 0.01)
    b.close()
srv.shutdown()
sys.exit(1 if falhas else 0)
