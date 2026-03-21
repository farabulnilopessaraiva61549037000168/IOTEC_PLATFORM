import os
import sys
import json
import socket
import shutil
import platform
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

from flask import Flask, render_template_string, jsonify, abort, url_for


# ============================================================
# CONFIGURAÇÃO BASE
# ============================================================

APP_NAME = "IOTEC PORTAL WEBFLASK V1"
BASE_DIR = Path(__file__).resolve().parent
IGNORE_DIRS = {
    "__pycache__", ".git", ".venv", "venv", "node_modules",
    ".idea", ".vscode", "dist", "build"
}
IGNORE_FILES_STARTSWITH = ("._",)
PORT = int(os.environ.get("PORT", "5000"))


# ============================================================
# UTILITÁRIOS
# ============================================================

def now_str() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def safe_run(cmd: List[str], timeout: int = 5) -> Dict[str, Any]:
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False
        )
        return {
            "ok": result.returncode == 0,
            "code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        }
    except FileNotFoundError:
        return {"ok": False, "code": -1, "stdout": "", "stderr": "comando não encontrado"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "code": -2, "stdout": "", "stderr": "tempo excedido"}
    except Exception as e:
        return {"ok": False, "code": -3, "stdout": "", "stderr": str(e)}


def file_size_kb(path: Path) -> int:
    try:
        return int(path.stat().st_size / 1024)
    except Exception:
        return 0


# ============================================================
# SCANNER DO NÚCLEO
# ============================================================

def scan_project(base_dir: Path) -> Dict[str, Any]:
    py_files: List[Dict[str, Any]] = []
    folders: List[str] = []

    for root, dirs, files in os.walk(base_dir):
        root_path = Path(root)

        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        rel_root = root_path.relative_to(base_dir)
        if str(rel_root) != ".":
            folders.append(str(rel_root))

        for fname in files:
            if fname.startswith(IGNORE_FILES_STARTSWITH):
                continue

            fpath = root_path / fname
            rel_path = fpath.relative_to(base_dir)

            if fpath.suffix.lower() == ".py":
                py_files.append({
                    "name": fname,
                    "rel_path": str(rel_path).replace("\\", "/"),
                    "folder": str(rel_root).replace("\\", "/"),
                    "size_kb": file_size_kb(fpath),
                    "modified": datetime.fromtimestamp(fpath.stat().st_mtime).strftime("%d/%m/%Y %H:%M"),
                })

    py_files.sort(key=lambda x: x["rel_path"].lower())
    folders.sort()

    return {
        "base_dir": str(base_dir),
        "folders": folders,
        "python_files": py_files,
        "python_files_count": len(py_files),
        "folders_count": len(folders),
    }


# ============================================================
# DETECÇÃO DE NUVEM / PRONTIDÃO WEB
# ============================================================

def detect_cloud_signals() -> Dict[str, Any]:
    env = os.environ

    providers = {
        "render": any(k in env for k in ["RENDER", "RENDER_SERVICE_ID", "RENDER_EXTERNAL_URL"]),
        "railway": any(k in env for k in ["RAILWAY_ENVIRONMENT", "RAILWAY_PROJECT_ID", "RAILWAY_STATIC_URL"]),
        "heroku": any(k in env for k in ["DYNO", "HEROKU_APP_NAME"]),
        "flyio": any(k in env for k in ["FLY_APP_NAME", "FLY_REGION"]),
        "vercel": any(k in env for k in ["VERCEL", "VERCEL_URL"]),
        "pythonanywhere": any(k in env for k in ["PYTHONANYWHERE_DOMAIN", "PYTHONANYWHERE_SITE"]),
        "aws": any(k in env for k in ["AWS_EXECUTION_ENV", "AWS_REGION", "AWS_DEFAULT_REGION"]),
        "gcp": any(k in env for k in ["GOOGLE_CLOUD_PROJECT", "GCP_PROJECT"]),
        "azure": any(k in env for k in ["WEBSITE_SITE_NAME", "AZURE_HTTP_USER_AGENT"]),
        "docker": Path("/.dockerenv").exists(),
    }

    commands = {
        "git": shutil.which("git"),
        "python": shutil.which("python"),
        "pip": shutil.which("pip"),
        "flask": shutil.which("flask"),
        "gunicorn": shutil.which("gunicorn"),
        "docker": shutil.which("docker"),
        "render_cli": shutil.which("render"),
        "railway_cli": shutil.which("railway"),
        "heroku_cli": shutil.which("heroku"),
        "flyctl": shutil.which("flyctl"),
        "az": shutil.which("az"),
        "gcloud": shutil.which("gcloud"),
        "aws": shutil.which("aws"),
    }

    detected = [name for name, active in providers.items() if active]

    return {
        "providers_detected": detected,
        "providers_map": providers,
        "commands": commands,
        "has_any_cloud_signal": len(detected) > 0,
    }


def build_readiness_report(scan_data: Dict[str, Any], cloud_data: Dict[str, Any]) -> Dict[str, Any]:
    problems = []
    strengths = []
    next_steps = []

    if scan_data["python_files_count"] > 0:
        strengths.append("Projeto Python detectado com módulos disponíveis para vitrine web.")
    else:
        problems.append("Nenhum arquivo Python encontrado no diretório base.")

    if shutil.which("flask"):
        strengths.append("Flask disponível no ambiente.")
    else:
        problems.append("Flask não encontrado no PATH do sistema.")

    if cloud_data["has_any_cloud_signal"]:
        strengths.append("Há sinais de ambiente de nuvem ou plataforma detectáveis.")
    else:
        problems.append("Nenhum sinal claro de nuvem foi detectado automaticamente.")

    if shutil.which("gunicorn"):
        strengths.append("Gunicorn disponível para execução em produção web.")
    else:
        next_steps.append("Instalar gunicorn para publicação mais adequada em nuvem.")

    if not shutil.which("git"):
        next_steps.append("Instalar git para facilitar publicação por repositório.")
    else:
        strengths.append("Git disponível para fluxo de deploy.")

    if not cloud_data["has_any_cloud_signal"]:
        next_steps.append("Definir a plataforma alvo de publicação: Render, Railway, Fly.io, Heroku-like, VPS ou outra.")
        next_steps.append("Preparar credenciais ou processo de deploy da nuvem escolhida.")

    next_steps.append("Publicar este portal como camada web do núcleo.")
    next_steps.append("Escolher quais módulos serão expostos como vitrines externas.")
    next_steps.append("Separar o que é público do que é privado/sensível.")

    score = 100
    score -= 18 * len(problems)
    score -= 6 if not cloud_data["has_any_cloud_signal"] else 0
    score = max(0, score)

    return {
        "score": score,
        "strengths": strengths,
        "problems": problems,
        "next_steps": next_steps,
    }


# ============================================================
# CATÁLOGO DE MÓDULOS
# ============================================================

def infer_category(filename: str) -> str:
    name = filename.lower()
    if "saude" in name or "sus" in name or "laboratorio" in name:
        return "Saúde"
    if "prefeito" in name or "mandato" in name or "govern" in name or "publica" in name:
        return "Gestão Pública"
    if "engenharia" in name or "obra" in name:
        return "Engenharia"
    if "arquitet" in name or "urban" in name:
        return "Arquitetura / Urbanismo"
    if "hub" in name or "enterprise" in name:
        return "Enterprise / Hub"
    if "especialista" in name or "motor_g" in name:
        return "Núcleo de Especialistas"
    return "Outros"


def build_catalog(scan_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    catalog = []
    for item in scan_data["python_files"]:
        catalog.append({
            "title": item["name"].replace(".py", ""),
            "slug": item["rel_path"].replace("/", "__").replace(".py", ""),
            "path": item["rel_path"],
            "category": infer_category(item["name"]),
            "size_kb": item["size_kb"],
            "modified": item["modified"],
            "summary": (
                "Módulo identificado automaticamente no núcleo e preparado para vitrine web."
            ),
        })
    return catalog


# ============================================================
# FLASK APP
# ============================================================

app = Flask(__name__)

SCAN_DATA = scan_project(BASE_DIR)
CLOUD_DATA = detect_cloud_signals()
READINESS = build_readiness_report(SCAN_DATA, CLOUD_DATA)
CATALOG = build_catalog(SCAN_DATA)


# ============================================================
# TEMPLATES
# ============================================================

BASE_HTML = """
<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  <title>{{ title }}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root{
      --bg:#08111f;
      --panel:#0f172a;
      --panel2:#0b1220;
      --line:#1f2937;
      --text:#f8fafc;
      --muted:#94a3b8;
      --accent:#fbbf24;
      --ok:#22c55e;
      --bad:#ef4444;
      --info:#38bdf8;
    }
    *{box-sizing:border-box}
    body{
      margin:0;
      font-family:Segoe UI, Arial, sans-serif;
      background:var(--bg);
      color:var(--text);
    }
    .header{
      padding:18px 24px;
      border-bottom:1px solid var(--line);
      background:#020617;
      display:flex;
      justify-content:space-between;
      gap:20px;
      align-items:flex-start;
      flex-wrap:wrap;
    }
    .title{font-size:28px;font-weight:700;margin:0 0 6px 0}
    .subtitle{color:var(--muted);font-size:14px}
    .wrap{max-width:1400px;margin:0 auto;padding:18px}
    .grid{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(230px,1fr));
      gap:12px;
      margin-bottom:18px;
    }
    .card{
      background:var(--panel);
      border:1px solid var(--line);
      border-radius:14px;
      padding:14px;
    }
    .card h3{
      margin:0 0 8px 0;
      font-size:12px;
      color:var(--muted);
      text-transform:uppercase;
      letter-spacing:.5px;
    }
    .value{
      font-size:24px;
      font-weight:700;
      margin-bottom:6px;
    }
    .small{color:var(--muted);font-size:13px;line-height:1.45}
    .panel{
      background:var(--panel);
      border:1px solid var(--line);
      border-radius:14px;
      padding:16px;
      margin-bottom:16px;
    }
    .panel h2{
      margin:0 0 6px 0;
      font-size:20px;
    }
    .panel p{
      margin:0;
      color:var(--muted);
      line-height:1.6;
    }
    .two{
      display:grid;
      grid-template-columns:1fr 1fr;
      gap:16px;
    }
    @media(max-width:1000px){ .two{grid-template-columns:1fr;} }
    .list{
      margin:12px 0 0 0;
      padding-left:18px;
      color:var(--text);
      line-height:1.6;
    }
    .tag{
      display:inline-block;
      background:var(--panel2);
      border:1px solid var(--line);
      color:var(--muted);
      padding:4px 8px;
      border-radius:999px;
      font-size:12px;
      margin-right:6px;
      margin-top:6px;
    }
    table{
      width:100%;
      border-collapse:collapse;
      margin-top:10px;
      font-size:14px;
    }
    th,td{
      border-bottom:1px solid var(--line);
      padding:10px 8px;
      text-align:left;
      vertical-align:top;
    }
    th{color:var(--muted);font-weight:600}
    a{color:var(--accent);text-decoration:none}
    .ok{color:var(--ok);font-weight:700}
    .bad{color:var(--bad);font-weight:700}
    .info{color:var(--info);font-weight:700}
    .footer{
      color:var(--muted);
      font-size:12px;
      padding:24px;
      text-align:center;
    }
    .mono{
      font-family:Consolas, monospace;
      white-space:pre-wrap;
      background:var(--panel2);
      border:1px solid var(--line);
      border-radius:10px;
      padding:12px;
      margin-top:10px;
      color:#cbd5e1;
    }
  </style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">{{ header_title }}</div>
      <div class="subtitle">{{ header_subtitle }}</div>
    </div>
    <div class="subtitle">
      {{ now }}<br>
      {{ system_name }}
    </div>
  </div>
  <div class="wrap">
    {{ body|safe }}
  </div>
  <div class="footer">
    Portal web do núcleo | camada inicial de visibilidade externa
  </div>
</body>
</html>
"""


# ============================================================
# ROTAS
# ============================================================

@app.route("/")
def home():
    cards = f"""
    <div class="grid">
      <div class="card"><h3>Módulos Python</h3><div class="value">{SCAN_DATA['python_files_count']}</div><div class="small">Arquivos detectados no núcleo</div></div>
      <div class="card"><h3>Pastas</h3><div class="value">{SCAN_DATA['folders_count']}</div><div class="small">Estrutura encontrada no projeto</div></div>
      <div class="card"><h3>Prontidão Web</h3><div class="value">{READINESS['score']}/100</div><div class="small">Leitura automática do ambiente</div></div>
      <div class="card"><h3>Sinais de Nuvem</h3><div class="value">{len(CLOUD_DATA['providers_detected'])}</div><div class="small">Provedores ou ambientes detectados</div></div>
    </div>
    """

    detected = ", ".join(CLOUD_DATA["providers_detected"]) if CLOUD_DATA["providers_detected"] else "nenhum detectado"

    strengths = "".join(f"<li>{x}</li>" for x in READINESS["strengths"])
    problems = "".join(f"<li>{x}</li>" for x in READINESS["problems"])
    next_steps = "".join(f"<li>{x}</li>" for x in READINESS["next_steps"])

    sample_rows = ""
    for item in CATALOG[:15]:
        sample_rows += f"""
        <tr>
          <td><a href="{url_for('module_page', slug=item['slug'])}">{item['title']}</a></td>
          <td>{item['category']}</td>
          <td>{item['path']}</td>
          <td>{item['size_kb']} KB</td>
        </tr>
        """

    body = f"""
    {cards}

    <div class="two">
      <div class="panel">
        <h2>Camada de visibilidade</h2>
        <p>
          Este portal tira o núcleo do estado retido e cria uma primeira camada web real.
          Ele escaneia o projeto, organiza módulos em catálogo e mostra o nível de prontidão
          para publicação externa.
        </p>
        <div>
          <span class="tag">Flask</span>
          <span class="tag">Portal Web</span>
          <span class="tag">Catálogo Vivo</span>
          <span class="tag">Diagnóstico de Nuvem</span>
        </div>
      </div>

      <div class="panel">
        <h2>Detecção de nuvem</h2>
        <p>
          Sinais detectados: <span class="info">{detected}</span>
        </p>
        <ul class="list">
          {strengths or "<li>Nenhuma força identificada.</li>"}
        </ul>
      </div>
    </div>

    <div class="two">
      <div class="panel">
        <h2>Pontos que ainda travam a subida</h2>
        <ul class="list">
          {problems or "<li>Nenhum bloqueio relevante detectado.</li>"}
        </ul>
      </div>

      <div class="panel">
        <h2>Próximos passos automáticos sugeridos</h2>
        <ul class="list">
          {next_steps}
        </ul>
      </div>
    </div>

    <div class="panel">
      <h2>Catálogo inicial do núcleo</h2>
      <p>
        Abaixo estão os primeiros módulos detectados e já transformados em vitrine navegável.
      </p>
      <table>
        <thead>
          <tr>
            <th>Módulo</th>
            <th>Categoria</th>
            <th>Caminho</th>
            <th>Tamanho</th>
          </tr>
        </thead>
        <tbody>
          {sample_rows}
        </tbody>
      </table>
    </div>

    <div class="panel">
      <h2>APIs e endpoints</h2>
      <p>O portal já nasce com endpoints úteis:</p>
      <ul class="list">
        <li><a href="/api/health">/api/health</a></li>
        <li><a href="/api/catalog">/api/catalog</a></li>
        <li><a href="/api/cloud">/api/cloud</a></li>
        <li><a href="/api/readiness">/api/readiness</a></li>
      </ul>
    </div>
    """

    return render_template_string(
        BASE_HTML,
        title=APP_NAME,
        header_title="IOTEC Portal WebFlask",
        header_subtitle="Portal inicial de exposição externa do núcleo",
        now=now_str(),
        system_name=APP_NAME,
        body=body,
    )


@app.route("/catalog")
def catalog_page():
    rows = ""
    for item in CATALOG:
        rows += f"""
        <tr>
          <td><a href="{url_for('module_page', slug=item['slug'])}">{item['title']}</a></td>
          <td>{item['category']}</td>
          <td>{item['path']}</td>
          <td>{item['modified']}</td>
          <td>{item['size_kb']} KB</td>
        </tr>
        """

    body = f"""
    <div class="panel">
      <h2>Catálogo completo do núcleo</h2>
      <p>
        Todos os módulos Python detectados automaticamente e preparados para vitrine web.
      </p>
      <table>
        <thead>
          <tr>
            <th>Módulo</th>
            <th>Categoria</th>
            <th>Caminho</th>
            <th>Modificado em</th>
            <th>Tamanho</th>
          </tr>
        </thead>
        <tbody>
          {rows}
        </tbody>
      </table>
    </div>
    """

    return render_template_string(
        BASE_HTML,
        title="Catálogo | " + APP_NAME,
        header_title="Catálogo de módulos",
        header_subtitle="Biblioteca viva do núcleo pronta para exposição controlada",
        now=now_str(),
        system_name=APP_NAME,
        body=body,
    )


@app.route("/module/<slug>")
def module_page(slug: str):
    item = next((x for x in CATALOG if x["slug"] == slug), None)
    if not item:
        abort(404)

    body = f"""
    <div class="panel">
      <h2>{item['title']}</h2>
      <p>{item['summary']}</p>
      <div>
        <span class="tag">{item['category']}</span>
        <span class="tag">{item['path']}</span>
        <span class="tag">{item['size_kb']} KB</span>
      </div>
    </div>

    <div class="two">
      <div class="panel">
        <h2>Leitura comercial inicial</h2>
        <p>
          Este módulo já pode ser tratado como ativo do catálogo do núcleo.
          O próximo passo é definir se ele será:
        </p>
        <ul class="list">
          <li>vitrine pública,</li>
          <li>demonstração privada,</li>
          <li>produto licenciado,</li>
          <li>ou módulo interno não exposto.</li>
        </ul>
      </div>

      <div class="panel">
        <h2>Preparação para web</h2>
        <p>
          Esta página é a primeira camada de visibilidade. A transformação total para web
          depende da estratégia de exposição do módulo e da separação entre conteúdo público
          e conteúdo sensível.
        </p>
      </div>
    </div>
    """

    return render_template_string(
        BASE_HTML,
        title=item["title"] + " | " + APP_NAME,
        header_title=item["title"],
        header_subtitle="Página individual gerada automaticamente pelo portal",
        now=now_str(),
        system_name=APP_NAME,
        body=body,
    )


@app.route("/cloud")
def cloud_page():
    provider_rows = ""
    for name, active in CLOUD_DATA["providers_map"].items():
        status = '<span class="ok">detectado</span>' if active else '<span class="bad">não detectado</span>'
        provider_rows += f"<tr><td>{name}</td><td>{status}</td></tr>"

    command_rows = ""
    for name, path in CLOUD_DATA["commands"].items():
        status = path if path else "não encontrado"
        command_rows += f"<tr><td>{name}</td><td>{status}</td></tr>"

    body = f"""
    <div class="two">
      <div class="panel">
        <h2>Provedores / sinais detectados</h2>
        <table>
          <thead><tr><th>Provedor</th><th>Status</th></tr></thead>
          <tbody>{provider_rows}</tbody>
        </table>
      </div>

      <div class="panel">
        <h2>Ferramentas no ambiente</h2>
        <table>
          <thead><tr><th>Ferramenta</th><th>Caminho</th></tr></thead>
          <tbody>{command_rows}</tbody>
        </table>
      </div>
    </div>

    <div class="panel">
      <h2>Leitura honesta</h2>
      <p>
        Este portal consegue diagnosticar sinais e preparar a camada web.
        A subida real para nuvem ainda depende de plataforma definida, credenciais e fluxo de deploy.
      </p>
    </div>
    """

    return render_template_string(
        BASE_HTML,
        title="Nuvem | " + APP_NAME,
        header_title="Diagnóstico de nuvem",
        header_subtitle="Leitura automática do ambiente e da prontidão de publicação",
        now=now_str(),
        system_name=APP_NAME,
        body=body,
    )


@app.route("/api/health")
def api_health():
    return jsonify({
        "ok": True,
        "app": APP_NAME,
        "time": now_str(),
        "host": socket.gethostname(),
        "python": sys.version,
        "platform": platform.platform(),
    })


@app.route("/api/catalog")
def api_catalog():
    return jsonify({
        "count": len(CATALOG),
        "items": CATALOG,
    })


@app.route("/api/cloud")
def api_cloud():
    return jsonify(CLOUD_DATA)


@app.route("/api/readiness")
def api_readiness():
    return jsonify(READINESS)


# ============================================================
# MAIN
# ============================================================

def main() -> None:
    host = os.environ.get("HOST", "0.0.0.0")
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"

    print("=" * 70)
    print(APP_NAME)
    print("=" * 70)
    print(f"Base do projeto : {BASE_DIR}")
    print(f"Arquivos Python : {SCAN_DATA['python_files_count']}")
    print(f"Pastas detectadas: {SCAN_DATA['folders_count']}")
    print(f"Prontidão web    : {READINESS['score']}/100")
    print(f"Nuvem detectada  : {', '.join(CLOUD_DATA['providers_detected']) or 'nenhuma'}")
    print(f"Portal           : http://127.0.0.1:{PORT}")
    print("=" * 70)

    app.run(host=host, port=PORT, debug=debug)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print(traceback.format_exc())
        input("Pressione ENTER para fechar...")