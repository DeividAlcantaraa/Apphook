from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
from urllib.parse import parse_qs, quote_plus, unquote, urlparse
from urllib.request import Request, urlopen
import json
import re
import textwrap


ROOT = Path(__file__).parent
STATIC_FILES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/styles.css": "styles.css",
    "/script.js": "script.js",
}

HOOK_PATTERNS = [
    "Pergunta que expõe uma dor imediata",
    "Afirmação forte que quebra crença comum",
    "Erro ou segredo que desperta curiosidade",
    "Lista curta com promessa de ganho rápido",
    "Contraste entre antes e depois",
]

RESEARCH_SUMMARY = [
    "TikTok for Business destaca que o hook precisa entrar nos primeiros 3 a 6 segundos.",
    "Materiais de performance de short-form reforçam pergunta, bold claim e benefício imediato como aberturas eficazes.",
    "Guias de retenção para vídeo curto sugerem promessa clara, texto na tela cedo e ritmo sem introdução longa.",
]


def fetch_search_results(niche: str, context: str):
    query = f"{niche} {context} hook video reels tiktok youtube shorts instagram"
    url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36"
            )
        },
    )

    try:
      with urlopen(request, timeout=10) as response:
          html = response.read().decode("utf-8", errors="ignore")
    except Exception:
      return []

    pattern = re.compile(
        r'<a[^>]*class="result__a"[^>]*href="(?P<link>[^"]+)"[^>]*>(?P<title>.*?)</a>.*?'
        r'<a[^>]*class="result__snippet"[^>]*>(?P<snippet>.*?)</a>',
        re.S,
    )

    results = []
    for match in pattern.finditer(html):
        title = clean_html(match.group("title"))
        snippet = clean_html(match.group("snippet"))
        link = html_unwrap(match.group("link"))
        if not title or not snippet:
            continue
        results.append(
            {
                "title": title,
                "snippet": snippet,
                "link": normalize_link(link),
            }
        )
        if len(results) == 6:
            break

    return results


def clean_html(raw: str) -> str:
    text = re.sub(r"<.*?>", "", raw)
    text = text.replace("&quot;", '"').replace("&#x27;", "'").replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def html_unwrap(link: str) -> str:
    return link.replace("&amp;", "&")


def normalize_link(link: str) -> str:
    if link.startswith("//"):
        return f"https:{link}"
    if link.startswith("/l/?uddg="):
        parsed = urlparse(link)
        params = parse_qs(parsed.query)
        raw = params.get("uddg", [""])[0]
        return unquote(raw) if raw else link
    return link


def infer_hook_style(research):
    joined = " ".join(item["snippet"].lower() for item in research)
    if any(word in joined for word in ["mistake", "erro", "wrong", "problem"]):
        return "erro"
    if any(word in joined for word in ["secret", "segredo", "revealed"]):
        return "segredo"
    if any(word in joined for word in ["how", "como", "tips", "dicas"]):
        return "beneficio"
    return "curiosidade"


def build_hook(niche: str, context: str, goal: str, style: str):
    base_goal = goal if goal else "gerar retenção e resposta"
    compact_context = shrink_text(context, 82)

    if style == "erro":
        return f"Se você trabalha com {niche}, esse erro em {compact_context.lower()} está matando seu resultado."
    if style == "segredo":
        return f"O detalhe que quase ninguém percebe sobre {compact_context.lower()} no nicho de {niche}."
    if style == "beneficio":
        return f"Como melhorar {compact_context.lower()} e ainda {base_goal.lower()} sem enrolação."
    return f"Pouca gente no nicho de {niche} percebe isso sobre {compact_context.lower()}."


def build_acts(niche: str, context: str, goal: str, hook: str):
    goal_text = goal if goal else "fazer a pessoa salvar ou comentar"
    act_one = {
        "title": "Ato 1 · Hook e promessa (0-12s)",
        "content": f"{hook} Em seguida, deixe clara a promessa do vídeo em uma frase curta."
    }
    act_two = {
        "title": "Ato 2 · Desenvolvimento (12-42s)",
        "content": (
            f"Explique o ponto central de forma prática dentro do contexto: {shrink_text(context, 120)}. "
            "Use 2 ou 3 micro-pontos, sem introdução longa."
        )
    }
    act_three = {
        "title": "Ato 3 · Fechamento (42-60s)",
        "content": (
            f"Feche com conclusão objetiva, mostre o próximo passo e puxe uma ação leve para {goal_text.lower()}."
        )
    }
    return [act_one, act_two, act_three]


def build_script(niche: str, context: str, goal: str, hook: str):
    goal_text = goal if goal else "me conta nos comentários se você quer a parte 2"
    segments = [
        hook,
        f"Vou te mostrar isso usando um caso simples de {niche}.",
        f"O ponto principal é este: {shrink_text(context, 120)}.",
        "Primeiro, identifique a dor ou desejo mais urgente.",
        "Depois, entregue a virada com uma explicação curta e específica.",
        f"Por fim, fecha resumindo o ganho prático e chama a pessoa para {goal_text.lower()}."
    ]
    script = " ".join(segments)
    return shrink_text(script, 420)


def shrink_text(text: str, limit: int):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return textwrap.shorten(text, width=limit, placeholder="...")


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in STATIC_FILES:
            file_path = ROOT / STATIC_FILES[self.path]
            content_type = {
                ".html": "text/html; charset=utf-8",
                ".css": "text/css; charset=utf-8",
                ".js": "application/javascript; charset=utf-8",
            }[file_path.suffix]
            self.respond(200, file_path.read_bytes(), content_type)
            return

        self.respond(404, b"Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path != "/api/generate":
            self.respond(404, b"Not found", "text/plain; charset=utf-8")
            return

        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")

        niche = payload.get("niche", "").strip()
        context = payload.get("context", "").strip()
        goal = payload.get("goal", "").strip()

        research = fetch_search_results(niche, context)
        if not research:
            research = [
                {
                    "title": "Resumo estratégico",
                    "snippet": item,
                    "link": "https://ads.tiktok.com/business/creativecenter/quicktok/online/tiktok_creative_accelerator//",
                }
                for item in RESEARCH_SUMMARY
            ]

        style = infer_hook_style(research)
        hook = build_hook(niche, context, goal, style)
        acts = build_acts(niche, context, goal, hook)
        script = build_script(niche, context, goal, hook)

        response = {
            "selected_hook": hook,
            "acts": acts,
            "full_script": script,
            "research": research,
            "patterns": HOOK_PATTERNS,
        }
        self.respond_json(response)

    def log_message(self, *_args):
        return

    def respond(self, code, body, content_type):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def respond_json(self, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.respond(200, body, "application/json; charset=utf-8")


def main():
    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "8000"))
    server = HTTPServer((host, port), AppHandler)
    print(f"Servidor rodando em http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
