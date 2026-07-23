"""
main.py (Persönliches Second Brain)
--------------------------------------
Endpunkte:
  GET  /                    -> Schnellnotiz erfassen
  POST /notes/new            -> Notiz speichern
  POST /agent/run             -> Agent manuell anstossen
  GET  /wiki                   -> Wiki-Seiten Übersicht
  GET  /wiki/{topic}            -> Einzelne Wiki-Seite
  GET  /raw                      -> Rohnotizen Übersicht
  GET  /gaps                      -> Offene Fragen
  GET  /graph                      -> Wissens-Graph (HTML)
  GET  /graph/data                  -> Graph-Daten (JSON)
  GET  /settings                     -> Einstellungen (Provider, Zeitplan)
  POST /settings/provider             -> Provider/Modell umschalten
  POST /settings/schedule/add         -> Neue Uhrzeit hinzufügen
  POST /settings/schedule/remove      -> Uhrzeit entfernen
  POST /settings/schedule/toggle      -> Uhrzeit aktivieren/deaktivieren
  GET  /settings/agent-log            -> Verlauf aller Agenten-Läufe
  GET  /settings/schema               -> Schema anzeigen (gerendert + Edit-Modus)
  POST /settings/schema               -> Schema speichern
  GET  /settings/schema/raw           -> Schema als Rohtext (JSON, für Textarea)
  POST /settings/schema/preview       -> Markdown-Vorschau rendern (JSON)
"""

import sys
import re
from pathlib import Path

import markdown
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

sys.path.append(str(Path(__file__).parent.parent / "agent"))
sys.path.append(str(Path(__file__).parent))
import database  # noqa: E402

BASE_DIR = Path(__file__).parent.parent / "data"
RAW_DIR  = BASE_DIR / "raw"
WIKI_DIR = BASE_DIR / "wiki"
RAW_DIR.mkdir(parents=True, exist_ok=True)
WIKI_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Persönliches Second Brain")


@app.on_event("startup")
def startup():
    database.init_db()
    # Scheduler starten - importiert lazy damit fehlender Key nicht crasht
    from scheduler import start_scheduler
    start_scheduler()


@app.on_event("shutdown")
def shutdown():
    from scheduler import stop_scheduler
    stop_scheduler()
    try:
        import neo4j_client
        neo4j_client.close_driver()
    except ImportError:
        pass  # neo4j-Paket (noch) nicht installiert - kein Grund den Shutdown zu blockieren


# ── Gemeinsame UI-Bausteine ───────────────────────────────────────────────────

STATUS_COLORS = {
    "stabil": "#16a34a", "unklar": "#ea580c",
    "luecke": "#dc2626", "veraltet": "#6b7280",
}

PAGE_STYLE = """
<style>
  body { font-family:system-ui,sans-serif; max-width:860px; margin:24px auto;
         padding:0 16px; line-height:1.6; color:#1f2937; }
  h1   { border-bottom:2px solid #e5e7eb; padding-bottom:8px; }
  .nav { margin-bottom:24px; display:flex; flex-wrap:wrap; gap:4px 16px; }
  .nav a { color:#2563eb; text-decoration:none; }
  .nav a:hover { text-decoration:underline; }
  .card { border:1px solid #e5e7eb; border-radius:8px; padding:16px; margin-bottom:12px; }
  .badge { display:inline-block; padding:2px 10px; border-radius:12px;
           color:#fff; font-size:12px; font-weight:600; }
  .meta  { color:#6b7280; font-size:14px; margin-bottom:16px; }
  img    { max-width:100%; border-radius:6px; }
  code   { background:#f4f4f4; padding:2px 6px; border-radius:4px; }
  .note-box { border:2px solid #cbd5e1; border-radius:8px; padding:24px; margin-bottom:24px; }
  textarea  { width:100%; min-height:140px; font-family:inherit; font-size:16px;
              border:1px solid #cbd5e1; border-radius:6px; padding:10px; box-sizing:border-box; }
  select    { border:1px solid #cbd5e1; border-radius:6px; padding:8px; font-size:14px; }
  button    { background:#2563eb; color:#fff; border:none; border-radius:6px;
              padding:10px 20px; cursor:pointer; font-size:15px; margin-top:10px; }
  button:hover { background:#1d4ed8; }
  button.danger { background:#dc2626; }
  button.success { background:#16a34a; }
  button.muted   { background:#6b7280; }
  .empty { color:#9ca3af; font-style:italic; }
  table  { border-collapse:collapse; width:100%; }
  th,td  { border:1px solid #e5e7eb; padding:8px 12px; text-align:left; }
  th     { background:#f9fafb; font-weight:600; }
  @media(max-width:600px){ body{margin:12px auto;} .nav{font-size:14px;} }
</style>
"""

NAV_ITEMS = [
    ("/",           "Notiz"),
    ("/raw",        "Rohnotizen"),
    ("/wiki",       "Wiki"),
    ("/graph",      "Graph"),
    ("/gaps",       "Offene Fragen"),
    ("/duplicates", "🔍 Duplikate"),
    ("/imports",    "Import"),
    ("/settings",   "⚙ Einstellungen"),
]

def nav_html(active: str = "") -> str:
    links = "".join(
        f'<a href="{href}" style="{"font-weight:700" if href==active else ""}">{label}</a>'
        for href, label in NAV_ITEMS
    )
    return f'<div class="nav">{links}</div>'

def page_wrapper(title: str, body: str, active: str = "") -> str:
    return (
        f'<!DOCTYPE html><html lang="de"><head>'
        f'<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title>{PAGE_STYLE}</head>'
        f'<body>{nav_html(active)}{body}</body></html>'
    )


# ── Notiz erfassen ────────────────────────────────────────────────────────────

class NoteRequest(BaseModel):
    content: str

@app.get("/", response_class=HTMLResponse)
def index():
    last = database.get_last_agent_run()
    last_info = ""
    if last:
        trigger_label = "manuell" if last["trigger"] == "manual" else "automatisch"
        last_info = (
            f'<p class="meta">Letzter Agent-Lauf: {last["created_at"][:16]} '
            f'({trigger_label}, Status: {last["status"]})</p>'
        )

    # Erinnerungshinweis Duplikat-Scanner
    scan_hint = ""
    days = database.days_since_last_scan()
    if days is None:
        scan_hint = (
            '<div class="card" style="border-color:#f59e0b;">'
            '<p>💡 Der <strong>Duplikat-Scanner</strong> wurde noch nie ausgeführt. '
            'Empfehlung: nach dem ersten Befüllen des Wikis einmal durchlaufen lassen.</p>'
            '<a href="/duplicates"><button type="button" style="padding:6px 14px;margin:0;">'
            'Zum Scanner</button></a></div>'
        )
    elif days >= 14:
        scan_hint = (
            f'<div class="card" style="border-color:#f59e0b;">'
            f'<p>💡 Der <strong>Duplikat-Scanner</strong> wurde vor {days} Tagen zuletzt ausgeführt. '
            f'Empfehlung: gelegentlich prüfen ob Duplikate entstanden sind.</p>'
            f'<a href="/duplicates"><button type="button" style="padding:6px 14px;margin:0;">'
            f'Zum Scanner</button></a></div>'
        )

    body = f"""
    <h1>Second Brain</h1>
    {last_info}
    {scan_hint}
    <div class="note-box">
      <form id="note-form">
        <p>Gedanke, Notiz, Idee…</p>
        <textarea id="note-content" placeholder="Was geht dir gerade durch den Kopf?" required></textarea>
        <br><button type="submit">Speichern</button>
      </form>
      <p id="note-status" class="meta"></p>
    </div>
    <div class="note-box" style="border-color:#86efac;">
      <p>Nachdem neue Notizen gespeichert wurden: Agent anstoßen.</p>
      <form action="/agent/run" method="post">
        <button type="submit" class="success">Second-Brain-Agent jetzt ausführen</button>
      </form>
    </div>
    <script>
    document.getElementById('note-form').addEventListener('submit', async (e) => {{
      e.preventDefault();
      const content = document.getElementById('note-content').value;
      const statusEl = document.getElementById('note-status');
      statusEl.textContent = 'Speichere…';
      const res = await fetch('/notes/new', {{
        method:'POST', headers:{{'Content-Type':'application/json'}},
        body: JSON.stringify({{content}})
      }});
      if (res.ok) {{
        document.getElementById('note-content').value = '';
        statusEl.textContent = '✓ Notiz gespeichert.';
      }} else {{ statusEl.textContent = 'Fehler beim Speichern.'; }}
    }});
    </script>
    """
    return HTMLResponse(page_wrapper("Second Brain", body, active="/"))

@app.post("/notes/new")
def save_note(payload: NoteRequest):
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Notiz darf nicht leer sein")
    import tools
    path = tools.save_note(payload.content.strip())
    return {"status": "ok", "path": path}


# ── Agent manuell auslösen ────────────────────────────────────────────────────

@app.post("/agent/run")
def trigger_agent():
    import wiki_agent
    result = wiki_agent.run_agent()
    database.log_agent_run(
        trigger="manual",
        status=result["status"],
        summary=result.get("summary") or result.get("error"),
    )

    if result["status"] == "error":
        body = f"""
        <h1>Agent-Lauf fehlgeschlagen</h1>
        <div class="card" style="border-color:#dc2626;">
          <p><strong>Provider:</strong> {result.get('provider','?')} /
             <strong>Modell:</strong> {result.get('model','?')}</p>
          <p><strong>Fehler:</strong> {result['error']}</p>
          <p>Tipp: Provider/Modell unter <a href="/settings">Einstellungen</a> prüfen.</p>
        </div>
        <p><a href="/">← Zurück</a></p>
        """
        return HTMLResponse(page_wrapper("Agent-Fehler", body))

    actions_html = "".join(
        f'<div class="card"><strong>{a["tool"]}</strong>({a["args"]})<br>'
        f'<span class="meta">{a["result"]}</span></div>'
        for a in result["actions"]
    ) or '<p class="empty">Keine Tool-Aufrufe protokolliert.</p>'

    status_label = {"ok": "Abgeschlossen", "incomplete": "Sicherheitslimit erreicht"}.get(
        result["status"], result["status"]
    )

    body = f"""
    <h1>Agent-Lauf: {status_label}</h1>
    <div class="card">
      <p class="meta">Provider: <strong>{result.get('provider','?')}</strong> /
         Modell: <strong>{result.get('model','?')}</strong></p>
      <h3>Zusammenfassung</h3>
      <p>{result['summary'] or '(keine)'}</p>
    </div>
    <h3>Tool-Aufrufe</h3>
    {actions_html}
    <p style="margin-top:24px;">
      <a href="/wiki">→ Wiki ansehen</a> &nbsp;|&nbsp;
      <a href="/graph">→ Graph ansehen</a> &nbsp;|&nbsp;
      <a href="/">← Zurück</a>
    </p>
    """
    return HTMLResponse(page_wrapper("Agent-Lauf", body))


# ── Rohnotizen ────────────────────────────────────────────────────────────────

@app.get("/raw", response_class=HTMLResponse)
def list_raw():
    files = sorted(RAW_DIR.glob("*.md"), reverse=True)
    if not files:
        body = '<h1>Rohnotizen</h1><p class="empty">Noch keine Notizen erfasst.</p>'
    else:
        items = "".join(
            f'<div class="card"><strong>{f.stem}</strong><br>'
            f'<span class="meta">{f.read_text(encoding="utf-8")[:200]}</span></div>'
            for f in files
        )
        body = f"<h1>Rohnotizen ({len(files)})</h1>{items}"
    return HTMLResponse(page_wrapper("Rohnotizen", body, active="/raw"))


# ── Wiki ──────────────────────────────────────────────────────────────────────

def parse_wiki_meta(path: Path) -> dict:
    md = markdown.Markdown(extensions=["extra", "meta"])
    md.convert(path.read_text(encoding="utf-8"))
    return md.Meta or {}

def parse_links(meta: dict) -> list[str]:
    raw = meta.get("verknuepft_mit", [""])[0].strip("[] ")
    return [s.strip() for s in raw.split(",") if s.strip()] if raw else []

@app.get("/wiki", response_class=HTMLResponse)
def list_wiki():
    pages = sorted(WIKI_DIR.glob("*.md"))
    if not pages:
        body = '<h1>Wiki</h1><p class="empty">Noch keine Seiten vorhanden.</p>'
        return HTMLResponse(page_wrapper("Wiki", body, active="/wiki"))
    items = []
    for p in pages:
        meta = parse_wiki_meta(p)
        status = meta.get("status", ["unbekannt"])[0]
        color  = STATUS_COLORS.get(status, "#6b7280")
        title  = p.stem.replace("-", " ").title()
        items.append(
            f'<div class="card">'
            f'<a href="/wiki/{p.stem}" style="font-weight:600;font-size:16px;">{title}</a> '
            f'<span class="badge" style="background:{color};">{status}</span></div>'
        )
    return HTMLResponse(page_wrapper("Wiki", f"<h1>Wiki ({len(pages)})</h1>{''.join(items)}", active="/wiki"))

@app.get("/wiki/{topic}", response_class=HTMLResponse)
def view_wiki_page(topic: str):
    path = WIKI_DIR / f"{topic}.md"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Seite nicht gefunden")
    md = markdown.Markdown(extensions=["extra", "meta"])
    html_content = md.convert(path.read_text(encoding="utf-8"))
    meta = md.Meta or {}
    status = meta.get("status", ["unbekannt"])[0]
    color  = STATUS_COLORS.get(status, "#6b7280")

    def replace_link(m):
        slug = m.group(1)
        return f'<a href="/wiki/{slug}">{slug.replace("-"," ")}</a>'
    html_content = re.sub(r"\[\[([a-z0-9\-]+)\]\]", replace_link, html_content)

    body = (
        f'<div class="meta">'
        f'<span class="badge" style="background:{color};">{status}</span>'
        f' &nbsp; Quelle: <code>{meta.get("quelle",["—"])[0]}</code>'
        f' &nbsp; Aktualisiert: {meta.get("letzte_aktualisierung",["—"])[0]}</div>'
        f'{html_content}'
    )
    return HTMLResponse(page_wrapper(topic, body, active="/wiki"))


# ── Wissens-Graph ─────────────────────────────────────────────────────────────

@app.get("/graph/data")
def graph_data():
    pages = sorted(WIKI_DIR.glob("*.md"))
    nodes, edges, seen = [], [], set()
    for p in pages:
        meta   = parse_wiki_meta(p)
        status = meta.get("status", ["unbekannt"])[0]
        nodes.append({"id": p.stem, "label": p.stem.replace("-", " "),
                      "status": status, "color": STATUS_COLORS.get(status, "#6b7280")})
        for target in parse_links(meta):
            key = tuple(sorted([p.stem, target]))
            if key not in seen:
                seen.add(key)
                edges.append({"source": p.stem, "target": target})
    node_ids = {n["id"] for n in nodes}
    edges = [e for e in edges if e["source"] in node_ids and e["target"] in node_ids]
    return JSONResponse({"nodes": nodes, "edges": edges})

@app.get("/graph", response_class=HTMLResponse)
def graph_view():
    body = """
    <h1>Wissens-Graph</h1>
    <p class="meta">Knoten = Wiki-Seiten · Linien = Verknüpfungen · Klick öffnet die Seite · Ziehen/Zoomen möglich</p>
    <div style="margin-bottom:16px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;">
      <form method="post" action="/graph/neo4j/sync">
        <button type="submit" class="muted" style="padding:8px 16px;margin:0;">
          Nach Neo4j synchronisieren
        </button>
      </form>
      <a href="/graph/neo4j">→ In Neo4j-Graph ansehen</a>
    </div>
    <div id="graph-empty" class="empty" style="display:none;">Noch keine verlinkten Seiten vorhanden.</div>
    <svg id="graph-svg" width="100%" height="600"
         style="border:1px solid #e5e7eb;border-radius:8px;cursor:grab;"></svg>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
    <script>
    (async function(){
      const data = await (await fetch('/graph/data')).json();
      if(!data.nodes.length){ document.getElementById('graph-empty').style.display='block'; return; }
      const svg=d3.select('#graph-svg'), W=svg.node().clientWidth||800, H=600;
      svg.attr('viewBox',`0 0 ${W} ${H}`);
      const g=svg.append('g');
      svg.call(d3.zoom().scaleExtent([0.3,3]).on('zoom',e=>g.attr('transform',e.transform)));
      const sim=d3.forceSimulation(data.nodes)
        .force('link',d3.forceLink(data.edges).id(d=>d.id).distance(130))
        .force('charge',d3.forceManyBody().strength(-320))
        .force('center',d3.forceCenter(W/2,H/2))
        .force('collide',d3.forceCollide(42));
      const link=g.selectAll('line').data(data.edges).join('line')
        .attr('stroke','#cbd5e1').attr('stroke-width',2);
      const node=g.selectAll('g.node').data(data.nodes).join('g')
        .attr('class','node').style('cursor','pointer')
        .call(d3.drag()
          .on('start',(e,d)=>{if(!e.active)sim.alphaTarget(0.3).restart();d.fx=d.x;d.fy=d.y;})
          .on('drag', (e,d)=>{d.fx=e.x;d.fy=e.y;})
          .on('end',  (e,d)=>{if(!e.active)sim.alphaTarget(0);d.fx=null;d.fy=null;}));
      node.append('circle').attr('r',22).attr('fill',d=>d.color)
        .attr('stroke','#fff').attr('stroke-width',2);
      node.append('text').text(d=>d.label)
        .attr('text-anchor','middle').attr('dy',38)
        .attr('font-size','12px').attr('fill','#1f2937');
      node.on('click',(e,d)=>window.location.href=`/wiki/${d.id}`);
      sim.on('tick',()=>{
        link.attr('x1',d=>d.source.x).attr('y1',d=>d.source.y)
            .attr('x2',d=>d.target.x).attr('y2',d=>d.target.y);
        node.attr('transform',d=>`translate(${d.x},${d.y})`);
      });
    })();
    </script>
    """
    return HTMLResponse(page_wrapper("Wissens-Graph", body, active="/graph"))


# ── Wissens-Graph in Neo4j (zusaetzlich zur lokalen D3-Ansicht) ───────────────

@app.post("/graph/neo4j/sync")
def sync_graph_to_neo4j():
    import neo4j_client
    from graph_builder import build_graph

    try:
        data = build_graph()
        result = neo4j_client.sync_graph(data["nodes"], data["edges"])
    except neo4j_client.Neo4jNotConfigured as e:
        body = (
            f'<h1>Neo4j nicht konfiguriert</h1>'
            f'<div class="card" style="border-color:#dc2626;"><p>{e}</p>'
            f'<p class="meta">Bitte NEO4J_URI / NEO4J_USERNAME / NEO4J_PASSWORD als '
            f'Umgebungsvariablen setzen (siehe <code>.env.example</code>).</p></div>'
            f'<p><a href="/graph">← Zurück</a></p>'
        )
        return HTMLResponse(page_wrapper("Neo4j-Fehler", body))
    except Exception as e:
        body = (
            f'<h1>Fehler bei der Neo4j-Synchronisierung</h1>'
            f'<div class="card" style="border-color:#dc2626;"><p>{e}</p></div>'
            f'<p><a href="/graph">← Zurück</a></p>'
        )
        return HTMLResponse(page_wrapper("Neo4j-Fehler", body))

    body = f"""
    <h1>Neo4j-Synchronisierung abgeschlossen</h1>
    <div class="card">
      <p>Knoten geschrieben: <strong>{result['nodes_written']}</strong></p>
      <p>Kanten geschrieben: <strong>{result['edges_written']}</strong></p>
    </div>
    <p><a href="/graph/neo4j">→ In Neo4j-Graph ansehen</a> &nbsp;|&nbsp;
       <a href="/graph">← Zurück</a></p>
    """
    return HTMLResponse(page_wrapper("Neo4j-Sync", body))


@app.get("/graph/neo4j/data")
def graph_neo4j_data():
    import neo4j_client
    try:
        data = neo4j_client.fetch_graph()
    except neo4j_client.Neo4jNotConfigured:
        return JSONResponse({"nodes": [], "edges": [], "error": "not_configured"})
    except Exception as e:
        return JSONResponse({"nodes": [], "edges": [], "error": str(e)}, status_code=502)
    return JSONResponse(data)


@app.get("/graph/neo4j", response_class=HTMLResponse)
def graph_neo4j_view():
    body = """
    <h1>Wissens-Graph (Neo4j)</h1>
    <p class="meta">Wird direkt aus der Neo4j-Aura-Instanz gelesen (Wiki-Seiten,
       Rohnotizen und offene Fragen als Knoten) ·
       <a href="/graph">← Lokale Graph-Ansicht</a></p>
    <div id="graph-empty" class="empty" style="display:none;"></div>
    <svg id="graph-svg" width="100%" height="600"
         style="border:1px solid #e5e7eb;border-radius:8px;cursor:grab;"></svg>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
    <script>
    (async function(){
      const res = await fetch('/graph/neo4j/data');
      const data = await res.json();
      const emptyEl = document.getElementById('graph-empty');
      const svgEl = document.getElementById('graph-svg');

      if (data.error) {
        emptyEl.textContent = data.error === 'not_configured'
          ? 'Neo4j ist nicht konfiguriert (NEO4J_URI/NEO4J_USERNAME/NEO4J_PASSWORD fehlen).'
          : ('Fehler beim Laden aus Neo4j: ' + data.error);
        emptyEl.style.display = 'block';
        svgEl.style.display = 'none';
        return;
      }
      if (!data.nodes.length) {
        emptyEl.textContent = 'Noch keine Daten in Neo4j - erst oben auf /graph synchronisieren.';
        emptyEl.style.display = 'block';
        svgEl.style.display = 'none';
        return;
      }

      const svg=d3.select('#graph-svg'), W=svg.node().clientWidth||800, H=600;
      svg.attr('viewBox',`0 0 ${W} ${H}`);
      const g=svg.append('g');
      svg.call(d3.zoom().scaleExtent([0.3,3]).on('zoom',e=>g.attr('transform',e.transform)));

      const COLORS = {wiki:'#2563eb', raw:'#16a34a', question:'#dc2626'};
      data.nodes.forEach(n => { n.color = COLORS[n.type] || '#6b7280'; });

      const sim=d3.forceSimulation(data.nodes)
        .force('link',d3.forceLink(data.edges).id(d=>d.id).distance(120))
        .force('charge',d3.forceManyBody().strength(-300))
        .force('center',d3.forceCenter(W/2,H/2))
        .force('collide',d3.forceCollide(36));
      const link=g.selectAll('line').data(data.edges).join('line')
        .attr('stroke','#cbd5e1').attr('stroke-width',2);
      const node=g.selectAll('g.node').data(data.nodes).join('g')
        .attr('class','node').style('cursor',d=>d.url?'pointer':'default')
        .call(d3.drag()
          .on('start',(e,d)=>{if(!e.active)sim.alphaTarget(0.3).restart();d.fx=d.x;d.fy=d.y;})
          .on('drag', (e,d)=>{d.fx=e.x;d.fy=e.y;})
          .on('end',  (e,d)=>{if(!e.active)sim.alphaTarget(0);d.fx=null;d.fy=null;}));
      node.append('circle').attr('r',18).attr('fill',d=>d.color)
        .attr('stroke','#fff').attr('stroke-width',2);
      node.append('text')
        .text(d=>{ const l=d.label||d.id; return l.length>18 ? l.slice(0,16)+'…' : l; })
        .attr('text-anchor','middle').attr('dy',32)
        .attr('font-size','11px').attr('fill','#1f2937');
      node.on('click',(e,d)=>{ if(d.url) window.location.href=d.url; });
      sim.on('tick',()=>{
        link.attr('x1',d=>d.source.x).attr('y1',d=>d.source.y)
            .attr('x2',d=>d.target.x).attr('y2',d=>d.target.y);
        node.attr('transform',d=>`translate(${d.x},${d.y})`);
      });
    })();
    </script>
    """
    return HTMLResponse(page_wrapper("Neo4j-Graph", body, active="/graph"))


# ── Offene Fragen ─────────────────────────────────────────────────────────────

@app.get("/gaps", response_class=HTMLResponse)
def list_gaps():
    grouped = database.get_all_questions_by_status()
    gaps = grouped.get("pending", [])
    resolved = grouped.get("resolved", [])

    action_html = """
    <div style="margin-bottom:20px;">
      <form method="post" action="/gaps/agent/run">
        <button type="submit" style="padding:10px 20px;margin:0;">
          Fragen-Agent jetzt ausführen
        </button>
      </form>
      <p class="meta" style="margin-top:8px;">
        Prüft alle offenen Fragen gegen bestehende Wiki-Seiten und markiert sie
        als beantwortet, wenn eine Seite das Thema bereits eindeutig abdeckt.
        Schreibt selbst keine Wiki-Inhalte.
      </p>
    </div>
    """

    if not gaps:
        pending_html = '<p class="empty">Keine offenen Fragen.</p>'
    else:
        pending_html = "".join(
            f'<div class="card"><strong>{g["topic"] or "(ohne Thema)"}</strong><br>'
            f'<span class="meta">{g["description"]}</span></div>'
            for g in gaps
        )

    resolved_html = ""
    if resolved:
        rows = []
        for r in resolved:
            source = r.get("answer_source")
            if source and (WIKI_DIR / f"{source}.md").exists():
                source_html = f'<a href="/wiki/{source}">{source.replace("-", " ")}</a>'
            elif source:
                source_html = f'<span class="meta">{source} (nicht mehr vorhanden)</span>'
            else:
                source_html = '<span class="meta">—</span>'
            rows.append(
                f'<tr><td>{r["topic"] or "(ohne Thema)"}</td>'
                f'<td>{r["description"]}</td>'
                f'<td>{source_html}</td></tr>'
            )
        resolved_html = (
            f'<h2>Beantwortete Fragen ({len(resolved)})</h2>'
            f'<table><tr><th>Thema</th><th>Beschreibung</th><th>Beantwortet durch</th></tr>'
            f'{"".join(rows)}</table>'
        )

    body = (
        f"<h1>Offene Fragen ({len(gaps)})</h1>{action_html}{pending_html}{resolved_html}"
    )
    return HTMLResponse(page_wrapper("Offene Fragen", body, active="/gaps"))


@app.post("/gaps/agent/run")
def trigger_question_agent():
    import question_agent
    result = question_agent.run_question_agent()
    database.log_agent_run(
        trigger="manual",
        status=result["status"],
        summary="[Fragen-Agent] " + (result.get("summary") or result.get("error") or ""),
    )

    if result["status"] == "error":
        body = f"""
        <h1>Fragen-Agent fehlgeschlagen</h1>
        <div class="card" style="border-color:#dc2626;">
          <p><strong>Provider:</strong> {result.get('provider','?')} /
             <strong>Modell:</strong> {result.get('model','?')}</p>
          <p><strong>Fehler:</strong> {result['error']}</p>
          <p>Tipp: Provider/Modell unter <a href="/settings">Einstellungen</a> prüfen.</p>
        </div>
        <p><a href="/gaps">← Zurück</a></p>
        """
        return HTMLResponse(page_wrapper("Fragen-Agent-Fehler", body))

    actions_html = "".join(
        f'<div class="card"><strong>{a["tool"]}</strong>({a["args"]})<br>'
        f'<span class="meta">{a["result"]}</span></div>'
        for a in result["actions"]
    ) or '<p class="empty">Keine Tool-Aufrufe protokolliert.</p>'

    status_label = {"ok": "Abgeschlossen", "incomplete": "Sicherheitslimit erreicht"}.get(
        result["status"], result["status"]
    )

    body = f"""
    <h1>Fragen-Agent: {status_label}</h1>
    <div class="card">
      <p class="meta">Provider: <strong>{result.get('provider','?')}</strong> /
         Modell: <strong>{result.get('model','?')}</strong></p>
      <h3>Zusammenfassung</h3>
      <p>{result['summary'] or '(keine)'}</p>
    </div>
    <h3>Tool-Aufrufe</h3>
    {actions_html}
    <p style="margin-top:24px;">
      <a href="/gaps">→ Offene Fragen ansehen</a> &nbsp;|&nbsp;
      <a href="/graph">→ Graph ansehen</a>
    </p>
    """
    return HTMLResponse(page_wrapper("Fragen-Agent-Lauf", body))


# ── Chat-Import (Claude.ai-Export) ────────────────────────────────────────────
# Bewusst nur manuell ausloesbar (Datei hochladen + Button), kein
# Hintergrund-Watcher - analog zu Duplikat-Scan/Neo4j-Sync/Fragen-Agent soll
# eine potenziell teure/folgenreiche Aktion (hunderte neue Rohnotizen moeglich)
# nie unbeaufsichtigt im Hintergrund laufen.

@app.get("/imports", response_class=HTMLResponse)
def imports_page():
    history = database.get_sync_log(action="import", limit=10)

    if history:
        rows = "".join(
            f'<tr><td>{h["created_at"][:16]}</td>'
            f'<td><code>{h["filename"]}</code></td>'
            f'<td>{h["status"]}</td>'
            f'<td style="font-size:12px;">{h["detail"] or ""}</td></tr>'
            for h in history
        )
        history_html = (
            f'<table><tr><th>Zeit</th><th>Datei</th><th>Status</th><th>Details</th></tr>'
            f'{rows}</table>'
        )
    else:
        history_html = '<p class="empty">Noch keine Importe durchgeführt.</p>'

    body = f"""
    <h1>Chat-Import</h1>
    <p class="meta">
      Importiert einen Claude.ai-Konversations-Export (<code>conversations.json</code>)
      als Rohnotizen — pro Frage/Antwort-Paar eine eigene Datei in <code>data/raw/</code>.
      Export von claude.ai: Einstellungen → Datenschutz → Daten exportieren.
    </p>
    <div class="card">
      <form method="post" action="/imports/upload" enctype="multipart/form-data">
        <input type="file" name="file" accept=".json" required>
        <button type="submit">Importieren</button>
      </form>
      <p class="meta" style="margin-top:12px;margin-bottom:0;">
        Ein großer Export (viele Konversationen) kann mehrere hundert Rohnotizen erzeugen —
        der nächste Wiki-Agent-Lauf liest anschließend alle Rohnotizen auf einmal ein.
        Bei einem sehr großen Verlauf lieber in kleineren Häppchen importieren.
      </p>
    </div>
    <h2>Verlauf</h2>
    {history_html}
    """
    return HTMLResponse(page_wrapper("Chat-Import", body, active="/imports"))


@app.post("/imports/upload")
async def upload_import(file: UploadFile = File(...)):
    import json
    import conversation_importer

    raw = await file.read()
    filename = file.filename or "export.json"

    try:
        data = json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        database.log_sync(filename, "import", "error", f"Ungültiges JSON: {e}")
        body = (
            f'<h1>Import fehlgeschlagen</h1>'
            f'<div class="card" style="border-color:#ef4444;"><p>Ungültiges JSON: {e}</p></div>'
            f'<p><a href="/imports">← Zurück</a></p>'
        )
        return HTMLResponse(page_wrapper("Import-Fehler", body))

    result = conversation_importer.import_export_data(data)
    detail = (
        f"{result['conversations']} Konversation(en), {result['notes_written']} Notiz(en), "
        f"{result['notes_skipped']} bereits importiert"
    )
    database.log_sync(filename, "import", result["status"], detail)

    error_html = f'<p style="color:#ef4444;">{result["error"]}</p>' if result["error"] else ""
    body = f"""
    <h1>Import abgeschlossen</h1>
    <div class="card">
      <p>Konversationen: <strong>{result['conversations']}</strong></p>
      <p>Notizen geschrieben: <strong>{result['notes_written']}</strong></p>
      <p>Bereits importiert (übersprungen): <strong>{result['notes_skipped']}</strong></p>
      {error_html}
    </div>
    <p>
      <a href="/raw">→ Rohnotizen ansehen</a> &nbsp;|&nbsp;
      <a href="/imports">← Zurück</a>
    </p>
    """
    return HTMLResponse(page_wrapper("Import-Ergebnis", body))


# ── Einstellungen: Provider/Modell + Zeitplan ─────────────────────────────────

class ProviderRequest(BaseModel):
    provider: str
    model: str

class ScheduleAddRequest(BaseModel):
    time_hhmm: str   # Format "HH:MM"

class ScheduleToggleRequest(BaseModel):
    entry_id: str
    enabled: bool

class ScheduleRemoveRequest(BaseModel):
    entry_id: str

@app.get("/settings", response_class=HTMLResponse)
def settings_page():
    from llm_provider import list_available_providers, get_active_provider, get_active_model
    providers     = list_available_providers()
    active_prov   = get_active_provider()
    active_model  = get_active_model()
    schedule      = database.get_schedule_times()
    agent_log     = database.get_agent_run_log(limit=10)

    # Provider-Dropdown-Optionen
    prov_options = "".join(
        f'<option value="{p["name"]}" {"selected" if p["name"]==active_prov else ""}>'
        f'{p["name"]} {"✓ Key konfiguriert" if p["api_key_configured"] else "⚠ kein Key"}'
        f'</option>'
        for p in providers
    )

    # Bekannte Modelle pro Provider für das JS-Update des Modell-Dropdowns
    known_models = {
        "openrouter": ["openrouter/free", "anthropic/claude-sonnet-4-6",
                        "openai/gpt-4o", "google/gemini-flash-1.5"],
        "mistral":    ["mistral-small-latest", "mistral-medium-latest",
                        "mistral-large-latest", "open-mistral-7b"],
    }
    import json as _json
    known_models_js = _json.dumps(known_models)

    # Zeitplan-Tabelle
    if schedule:
        sched_rows = "".join(
            f'<tr>'
            f'<td>{e["time_hhmm"]}</td>'
            f'<td>{"✓ aktiv" if e["enabled"] else "– pausiert"}</td>'
            f'<td>'
            f'<form method="post" action="/settings/schedule/toggle" style="display:inline">'
            f'<input type="hidden" name="entry_id" value="{e["id"]}">'
            f'<input type="hidden" name="enabled" value="{"false" if e["enabled"] else "true"}">'
            f'<button type="submit" class="muted" style="padding:4px 10px;font-size:12px;">'
            f'{"Pausieren" if e["enabled"] else "Aktivieren"}</button></form> '
            f'<form method="post" action="/settings/schedule/remove" style="display:inline">'
            f'<input type="hidden" name="entry_id" value="{e["id"]}">'
            f'<button type="submit" class="danger" style="padding:4px 10px;font-size:12px;">Entfernen</button>'
            f'</form></td></tr>'
            for e in schedule
        )
        sched_html = f'<table><tr><th>Uhrzeit</th><th>Status</th><th>Aktion</th></tr>{sched_rows}</table>'
    else:
        sched_html = '<p class="empty">Noch keine Uhrzeiten konfiguriert.</p>'

    # Agent-Lauf-Protokoll
    if agent_log:
        log_rows = "".join(
            f'<tr><td>{e["created_at"][:16]}</td>'
            f'<td>{"🖐 manuell" if e["trigger"]=="manual" else "⏰ automatisch"}</td>'
            f'<td>{e["status"]}</td>'
            f'<td style="font-size:12px;">{(e["summary"] or "")[:120]}</td></tr>'
            for e in agent_log
        )
        log_html = (
            f'<table><tr><th>Zeit</th><th>Auslöser</th><th>Status</th><th>Zusammenfassung</th></tr>'
            f'{log_rows}</table>'
        )
    else:
        log_html = '<p class="empty">Noch keine Läufe protokolliert.</p>'

    body = f"""
    <h1>⚙ Einstellungen</h1>

    <!-- Schema -->
    <div class="card">
      <h2>Agenten-Schema</h2>
      <p class="meta">Definiert die Regeln, nach denen der Agent das Wiki pflegt
         (Datei: <code>agent/schema.md</code>). Änderungen wirken beim nächsten Agenten-Lauf.</p>
      <a href="/settings/schema">
        <button type="button" style="padding:8px 16px;margin-top:0;">Schema anzeigen / bearbeiten</button>
      </a>
    </div>

    <!-- Provider & Modell -->
    <div class="card">
      <h2>LLM-Provider & Modell</h2>
      <p class="meta">Aktuell: <strong>{active_prov}</strong> / <strong>{active_model}</strong>
         &nbsp;·&nbsp; Änderung wirkt beim nächsten Agenten-Lauf sofort.</p>
      <form action="/settings/provider" method="post">
        <label>Provider:&nbsp;
          <select name="provider" id="prov-select" onchange="updateModels(this.value)">
            {prov_options}
          </select>
        </label>
        &nbsp;&nbsp;
        <label>Modell:&nbsp;
          <select name="model" id="model-select">
            <option value="{active_model}">{active_model}</option>
          </select>
        </label>
        &nbsp;&nbsp;
        <button type="submit" style="padding:8px 16px;margin-top:0;">Speichern</button>
      </form>
      <p class="meta" style="margin-top:12px;">
        API-Keys werden als Umgebungsvariablen gesetzt:<br>
        OpenRouter: <code>OPENROUTER_API_KEY</code> &nbsp;·&nbsp;
        Mistral: <code>MISTRAL_API_KEY</code>
      </p>
    </div>

    <!-- Zeitplan -->
    <div class="card">
      <h2>Automatischer Zeitplan</h2>
      <p class="meta">Agent wird täglich zu den konfigurierten Uhrzeiten automatisch ausgeführt.</p>
      {sched_html}
      <form action="/settings/schedule/add" method="post" style="margin-top:16px;">
        <label>Neue Uhrzeit (HH:MM):&nbsp;
          <input type="time" name="time_hhmm" required style="padding:8px;border:1px solid #cbd5e1;border-radius:6px;">
        </label>
        &nbsp;
        <button type="submit" class="success" style="padding:8px 16px;margin-top:0;">Hinzufügen</button>
      </form>
    </div>

    <!-- Lauf-Protokoll -->
    <div class="card">
      <h2>Letzte Agent-Läufe</h2>
      {log_html}
    </div>

    <script>
    const MODELS = {known_models_js};
    const activeModel = "{active_model}";

    function updateModels(provider) {{
      const sel = document.getElementById('model-select');
      sel.innerHTML = '';
      (MODELS[provider] || [activeModel]).forEach(m => {{
        const opt = document.createElement('option');
        opt.value = m; opt.textContent = m;
        if (m === activeModel) opt.selected = true;
        sel.appendChild(opt);
      }});
    }}
    // Beim Laden einmal aufrufen damit das Dropdown korrekt befüllt ist
    updateModels(document.getElementById('prov-select').value);
    </script>
    """
    return HTMLResponse(page_wrapper("Einstellungen", body, active="/settings"))


@app.post("/settings/provider")
async def update_provider(request: "Request"):
    from llm_provider import set_active_provider_and_model
    form = await request.form()
    provider = form.get("provider", "")
    model    = form.get("model", "")
    try:
        set_active_provider_and_model(provider, model)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return HTMLResponse(
        page_wrapper("Gespeichert",
            f'<h1>Gespeichert</h1><p>Provider: <strong>{provider}</strong> / '
            f'Modell: <strong>{model}</strong></p><p><a href="/settings">← Zurück</a></p>')
    )

@app.post("/settings/schedule/add")
async def schedule_add(request: "Request"):
    form = await request.form()
    t = form.get("time_hhmm", "")
    if not re.match(r"^\d{2}:\d{2}$", t):
        raise HTTPException(status_code=400, detail="Format muss HH:MM sein")
    database.add_schedule_time(t)
    return HTMLResponse(
        page_wrapper("Hinzugefügt",
            f'<h1>Uhrzeit {t} hinzugefügt</h1><p><a href="/settings">← Zurück</a></p>')
    )

@app.post("/settings/schedule/remove")
async def schedule_remove(request: "Request"):
    form = await request.form()
    database.remove_schedule_time(form.get("entry_id", ""))
    return HTMLResponse(
        page_wrapper("Entfernt", '<h1>Uhrzeit entfernt</h1><p><a href="/settings">← Zurück</a></p>')
    )

@app.post("/settings/schedule/toggle")
async def schedule_toggle(request: "Request"):
    form = await request.form()
    database.set_schedule_time_enabled(
        form.get("entry_id", ""),
        form.get("enabled", "true").lower() == "true"
    )
    return HTMLResponse(
        page_wrapper("Aktualisiert", '<h1>Status aktualisiert</h1><p><a href="/settings">← Zurück</a></p>')
    )


# ── Schema anzeigen & bearbeiten ──────────────────────────────────────────────

SCHEMA_PATH = Path(__file__).parent.parent / "agent" / "schema.md"


def _read_schema() -> str:
    if SCHEMA_PATH.exists():
        return SCHEMA_PATH.read_text(encoding="utf-8")
    return "# Schema\n\n(Noch kein Schema vorhanden.)"


def _write_schema(content: str):
    SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    SCHEMA_PATH.write_text(content, encoding="utf-8")


@app.get("/settings/schema", response_class=HTMLResponse)
def schema_view():
    raw = _read_schema()
    rendered = markdown.markdown(raw, extensions=["extra"])

    body = f"""
    <h1>Agenten-Schema</h1>
    <p class="meta">
      Datei: <code>agent/schema.md</code> &nbsp;·&nbsp;
      Änderungen wirken beim nächsten Agenten-Lauf sofort.
      &nbsp;<a href="/settings">← Einstellungen</a>
    </p>

    <!-- Ansicht-/Edit-Umschalter -->
    <div style="display:flex;gap:8px;margin-bottom:16px;">
      <button id="btn-view" onclick="showView()" class="success"
              style="padding:8px 16px;margin:0;">Anzeigen</button>
      <button id="btn-edit" onclick="showEdit()"
              style="padding:8px 16px;margin:0;background:#6b7280;">Bearbeiten</button>
    </div>

    <!-- Gerenderte Ansicht -->
    <div id="view-panel" class="card" style="min-height:300px;">
      {rendered}
    </div>

    <!-- Editor-Panel (anfangs versteckt) -->
    <div id="edit-panel" style="display:none;">
      <div style="display:flex;gap:8px;margin-bottom:12px;">
        <button onclick="showRaw()"    id="btn-raw"     style="padding:6px 14px;margin:0;background:#6b7280;">Rohtext</button>
        <button onclick="showPreview()" id="btn-preview" style="padding:6px 14px;margin:0;background:#6b7280;">Vorschau</button>
      </div>

      <!-- Textarea -->
      <div id="raw-panel">
        <textarea id="schema-editor" style="width:100%;min-height:420px;font-family:monospace;
                  font-size:13px;border:1px solid #cbd5e1;border-radius:6px;
                  padding:12px;box-sizing:border-box;"></textarea>
      </div>

      <!-- Vorschau -->
      <div id="preview-panel" class="card" style="display:none;min-height:300px;">
        <em class="meta">Lade Vorschau…</em>
      </div>

      <div style="margin-top:12px;display:flex;gap:8px;align-items:center;">
        <button onclick="saveSchema()" class="success" style="padding:10px 20px;margin:0;">
          Speichern
        </button>
        <button onclick="showView()" style="padding:10px 20px;margin:0;background:#6b7280;">
          Abbrechen
        </button>
        <span id="save-status" class="meta" style="margin-left:8px;"></span>
      </div>
    </div>

    <script>
    // Rohtext aus dem Backend laden (einmalig beim ersten Wechsel in Edit-Modus)
    let rawLoaded = false;

    async function loadRaw() {{
      if (rawLoaded) return;
      const res = await fetch('/settings/schema/raw');
      const data = await res.json();
      document.getElementById('schema-editor').value = data.content;
      rawLoaded = true;
    }}

    function showView() {{
      document.getElementById('view-panel').style.display = '';
      document.getElementById('edit-panel').style.display = 'none';
      document.getElementById('btn-view').style.background = '#16a34a';
      document.getElementById('btn-edit').style.background = '#6b7280';
    }}

    async function showEdit() {{
      document.getElementById('view-panel').style.display = 'none';
      document.getElementById('edit-panel').style.display = '';
      document.getElementById('btn-view').style.background = '#6b7280';
      document.getElementById('btn-edit').style.background = '#2563eb';
      await loadRaw();
      showRaw();
    }}

    function showRaw() {{
      document.getElementById('raw-panel').style.display = '';
      document.getElementById('preview-panel').style.display = 'none';
      document.getElementById('btn-raw').style.background = '#2563eb';
      document.getElementById('btn-preview').style.background = '#6b7280';
    }}

    async function showPreview() {{
      document.getElementById('raw-panel').style.display = 'none';
      document.getElementById('preview-panel').style.display = '';
      document.getElementById('btn-raw').style.background = '#6b7280';
      document.getElementById('btn-preview').style.background = '#2563eb';

      const content = document.getElementById('schema-editor').value;
      const res = await fetch('/settings/schema/preview', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{content}})
      }});
      const data = await res.json();
      document.getElementById('preview-panel').innerHTML = data.html;
    }}

    async function saveSchema() {{
      const content = document.getElementById('schema-editor').value;
      const statusEl = document.getElementById('save-status');
      statusEl.textContent = 'Speichere…';

      const res = await fetch('/settings/schema', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{content}})
      }});

      if (res.ok) {{
        statusEl.textContent = '✓ Gespeichert.';
        // Gerenderte Ansicht aktualisieren
        const prev = await fetch('/settings/schema/preview', {{
          method: 'POST',
          headers: {{'Content-Type': 'application/json'}},
          body: JSON.stringify({{content}})
        }});
        const data = await prev.json();
        document.getElementById('view-panel').innerHTML = data.html;
        // Kurz warten, dann zurück zur Ansicht
        setTimeout(() => showView(), 800);
      }} else {{
        statusEl.textContent = '✗ Fehler beim Speichern.';
      }}
    }}
    </script>
    """
    return HTMLResponse(page_wrapper("Agenten-Schema", body, active="/settings"))


@app.get("/settings/schema/raw")
def schema_raw():
    """Liefert den Rohtext des Schemas als JSON (für die Textarea im Edit-Modus)."""
    return JSONResponse({"content": _read_schema()})


class SchemaRequest(BaseModel):
    content: str


@app.post("/settings/schema")
def schema_save(payload: SchemaRequest):
    """Speichert den editierten Schema-Text zurück in agent/schema.md."""
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Schema darf nicht leer sein")
    _write_schema(payload.content)
    return {"status": "ok"}


@app.post("/settings/schema/preview")
def schema_preview(payload: SchemaRequest):
    """Rendert einen Markdown-Text serverseitig zu HTML (für die Vorschau-Funktion)."""
    rendered = markdown.markdown(payload.content, extensions=["extra"])
    return JSONResponse({"html": rendered})


# ── Duplikat-Scanner ──────────────────────────────────────────────────────────

class MergeRequest(BaseModel):
    candidate_id: str
    slug_a: str
    slug_b: str


@app.get("/duplicates", response_class=HTMLResponse)
def duplicates_page():
    candidates = database.get_duplicate_candidates()
    last_scan  = database.get_last_scan()

    # Letzter Scan-Zeitpunkt
    if last_scan:
        scan_info = (
            f'<p class="meta">Letzter Scan: {last_scan["created_at"][:16]} &nbsp;·&nbsp; '
            f'{last_scan["pages_scanned"]} Seiten geprüft &nbsp;·&nbsp; '
            f'{last_scan["candidates_found"]} Kandidaten gefunden</p>'
        )
    else:
        scan_info = '<p class="meta">Noch kein Scan durchgeführt.</p>'

    # Kandidaten-Tabelle
    pending = [c for c in candidates if c["status"] == "pending"]
    others  = [c for c in candidates if c["status"] != "pending"]

    def sim_badge(val: float) -> str:
        """Farbiger Badge je nach Ähnlichkeitswert."""
        if val >= 0.80:
            color = "#dc2626"
            label = "sehr hoch"
        elif val >= 0.60:
            color = "#ea580c"
            label = "hoch"
        else:
            color = "#ca8a04"
            label = "mittel"
        return (
            f'<span class="badge" style="background:{color};">'
            f'{label} ({int(val*100)}%)</span>'
        )

    def candidate_card(c: dict) -> str:
        sim_val = c["similarity_llm"] if c["similarity_llm"] else c["similarity_text"]
        llm_note = (
            f' <span class="meta">(LLM: {int(c["similarity_llm"]*100)}%)</span>'
            if c["similarity_llm"] else
            ' <span class="meta">(nur Textvergleich)</span>'
        )
        return f"""
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px;">
            <div>
              <strong>
                <a href="/wiki/{c['slug_a']}">{c['slug_a'].replace('-',' ')}</a>
              </strong>
              &nbsp;↔&nbsp;
              <strong>
                <a href="/wiki/{c['slug_b']}">{c['slug_b'].replace('-',' ')}</a>
              </strong>
              &nbsp; {sim_badge(sim_val)} {llm_note}
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <form method="post" action="/duplicates/merge">
                <input type="hidden" name="candidate_id" value="{c['id']}">
                <input type="hidden" name="slug_a" value="{c['slug_a']}">
                <input type="hidden" name="slug_b" value="{c['slug_b']}">
                <button type="submit" class="success"
                        style="padding:6px 12px;margin:0;font-size:13px;">
                  Zusammenführen
                </button>
              </form>
              <form method="post" action="/duplicates/reject">
                <input type="hidden" name="candidate_id" value="{c['id']}">
                <button type="submit" class="danger"
                        style="padding:6px 12px;margin:0;font-size:13px;">
                  Kein Duplikat
                </button>
              </form>
              <form method="post" action="/duplicates/ignore">
                <input type="hidden" name="candidate_id" value="{c['id']}">
                <button type="submit" class="muted"
                        style="padding:6px 12px;margin:0;font-size:13px;">
                  Ignorieren
                </button>
              </form>
            </div>
          </div>
        </div>"""

    if pending:
        pending_html = "".join(candidate_card(c) for c in pending)
    else:
        pending_html = '<p class="empty">Keine offenen Duplikat-Kandidaten.</p>'

    # Erledigte Kandidaten (zusammengeführt / abgelehnt / ignoriert)
    if others:
        history_rows = "".join(
            f'<tr><td>{c["slug_a"]}</td><td>{c["slug_b"]}</td>'
            f'<td>{c["status"]}</td>'
            f'<td>{int((c["similarity_llm"] or c["similarity_text"])*100)}%</td></tr>'
            for c in others[:20]
        )
        history_html = (
            f'<h3>Bereits bearbeitet</h3>'
            f'<table><tr><th>Seite A</th><th>Seite B</th>'
            f'<th>Status</th><th>Ähnlichkeit</th></tr>'
            f'{history_rows}</table>'
        )
    else:
        history_html = ""

    body = f"""
    <h1>🔍 Duplikat-Scanner</h1>
    {scan_info}

    <div style="margin-bottom:20px;display:flex;gap:12px;flex-wrap:wrap;">
      <form method="post" action="/duplicates/scan">
        <button type="submit" style="padding:10px 20px;margin:0;">
          Scan jetzt ausführen
        </button>
      </form>
      <form method="post" action="/duplicates/cleanup">
        <button type="submit" class="muted" style="padding:10px 20px;margin:0;">
          Veraltete Seiten aufräumen
        </button>
      </form>
    </div>
    <p class="meta">
      <strong>Scan:</strong> vergleicht alle Wiki-Seiten paarweise auf Ähnlichkeit.
      &nbsp;·&nbsp;
      <strong>Aufräumen:</strong> verschiebt alle Seiten mit Status „veraltet"
      nach <code>data/archive/</code> – nützlich wenn noch alte Seiten
      aus früheren Läufen übrig sind.
    </p>

    <h2>Offene Kandidaten ({len(pending)})</h2>
    {pending_html}
    {history_html}
    """
    return HTMLResponse(page_wrapper("Duplikate", body, active="/duplicates"))


@app.post("/duplicates/scan")
def run_duplicate_scan():
    import duplicate_scanner
    result = duplicate_scanner.run_scan()

    body = f"""
    <h1>Scan abgeschlossen</h1>
    <div class="card">
      <p>Seiten geprüft: <strong>{result['pages_scanned']}</strong></p>
      <p>Kandidaten gefunden: <strong>{result['candidates_found']}</strong></p>
      <p>LLM-Calls für Grenzfälle: <strong>{result.get('llm_calls', 0)}</strong></p>
    </div>
    """

    if result["details"]:
        rows = "".join(
            f'<tr>'
            f'<td>{c["slug_a"]}</td>'
            f'<td>{c["slug_b"]}</td>'
            f'<td>{int(c["final"]*100)}%</td>'
            f'<td>{"LLM" if c["similarity_llm"] else "Text"}</td>'
            f'</tr>'
            for c in result["details"]
        )
        body += (
            f'<h3>Gefundene Kandidaten</h3>'
            f'<table><tr><th>Seite A</th><th>Seite B</th>'
            f'<th>Ähnlichkeit</th><th>Methode</th></tr>'
            f'{rows}</table>'
        )

    body += '<p style="margin-top:20px;"><a href="/duplicates">← Zur Duplikat-Übersicht</a></p>'
    return HTMLResponse(page_wrapper("Scan-Ergebnis", body))


@app.post("/duplicates/merge")
async def merge_duplicates(request: Request):
    form = await request.form()
    candidate_id = form.get("candidate_id", "")
    slug_a = form.get("slug_a", "")
    slug_b = form.get("slug_b", "")

    import duplicate_scanner
    result = duplicate_scanner.merge_pages(slug_a, slug_b, candidate_id)

    if result["status"] == "error":
        body = (
            f'<h1>Fehler beim Zusammenführen</h1>'
            f'<div class="card" style="border-color:#dc2626;">'
            f'<p>{result["error"]}</p></div>'
            f'<p><a href="/duplicates">← Zurück</a></p>'
        )
    else:
        archived_html = ""
        if result.get("archived"):
            archived_list = "".join(f"<li><code>{f}</code></li>" for f in result["archived"])
            archived_html = (
                f'<p class="meta">Originalseiten ins Archiv verschoben '
                f'(<code>data/archive/</code>):</p><ul>{archived_list}</ul>'
            )
        body = (
            f'<h1>Zusammengeführt</h1>'
            f'<div class="card">'
            f'<p>Neue Seite erstellt: '
            f'<a href="/wiki/{result["new_slug"]}">'
            f'<strong>{result["new_slug"]}</strong></a></p>'
            f'{archived_html}'
            f'</div>'
            f'<p><a href="/duplicates">← Zur Duplikat-Übersicht</a> &nbsp;|&nbsp; '
            f'<a href="/wiki/{result["new_slug"]}">Neue Seite ansehen →</a></p>'
        )
    return HTMLResponse(page_wrapper("Zusammenführen", body))


@app.post("/duplicates/reject")
async def reject_duplicate(request: Request):
    form = await request.form()
    database.update_duplicate_status(form.get("candidate_id", ""), "rejected")
    return HTMLResponse(
        page_wrapper("Abgelehnt",
            '<h1>Als kein Duplikat markiert</h1>'
            '<p><a href="/duplicates">← Zurück</a></p>')
    )


@app.post("/duplicates/ignore")
async def ignore_duplicate(request: Request):
    form = await request.form()
    database.update_duplicate_status(form.get("candidate_id", ""), "ignored")
    return HTMLResponse(
        page_wrapper("Ignoriert",
            '<h1>Kandidat ignoriert</h1>'
            '<p>Wird beim nächsten Scan erneut geprüft.</p>'
            '<p><a href="/duplicates">← Zurück</a></p>')
    )


@app.post("/duplicates/cleanup")
def cleanup_stale_pages():
    import duplicate_scanner
    result = duplicate_scanner.archive_stale_pages()

    if result["count"] == 0:
        body = (
            '<h1>Aufräumen abgeschlossen</h1>'
            '<div class="card">'
            '<p>Keine veralteten Seiten in <code>data/wiki/</code> gefunden.</p>'
            '</div>'
            '<p><a href="/duplicates">← Zurück</a></p>'
        )
    else:
        rows = "".join(
            f'<tr><td><code>{m["original"]}</code></td>'
            f'<td><code>{m["archived"]}</code></td></tr>'
            for m in result["moved"]
        )
        body = (
            f'<h1>Aufräumen abgeschlossen</h1>'
            f'<div class="card">'
            f'<p><strong>{result["count"]}</strong> veraltete Seite(n) '
            f'nach <code>data/archive/</code> verschoben:</p>'
            f'<table><tr><th>Original</th><th>Archiviert als</th></tr>'
            f'{rows}</table>'
            f'</div>'
            f'<p><a href="/duplicates">← Zurück</a> &nbsp;|&nbsp; '
            f'<a href="/wiki">Wiki-Übersicht</a></p>'
        )
    return HTMLResponse(page_wrapper("Aufräumen", body))

