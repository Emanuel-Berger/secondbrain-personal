"""
graph_routes.py
----------------
FastAPI-Routen für den erweiterten Wissensgraphen.
Wird in main.py per include_router eingebunden.

Endpunkte:
  GET /graph       → interaktive D3.js-Visualisierung
  GET /graph/data  → Graph-Daten als JSON (nodes + edges)
"""

import sys
from pathlib import Path
from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse

sys.path.append(str(Path(__file__).parent))
sys.path.append(str(Path(__file__).parent.parent / "agent"))

router = APIRouter()

PAGE_STYLE = """
<style>
  body { font-family:system-ui,sans-serif; max-width:860px; margin:24px auto;
         padding:0 16px; line-height:1.6; color:#1f2937; }
  h1   { border-bottom:2px solid #e5e7eb; padding-bottom:8px; }
  .nav { margin-bottom:24px; display:flex; flex-wrap:wrap; gap:4px 16px; }
  .nav a { color:#2563eb; text-decoration:none; }
  .meta  { color:#6b7280; font-size:14px; }
  .legend { display:flex; gap:16px; flex-wrap:wrap; margin-bottom:12px; }
  .legend-item { display:flex; align-items:center; gap:6px; font-size:13px; }
  .legend-dot  { width:14px; height:14px; border-radius:50%; }
</style>
"""

NAV_ITEMS = [
    ("/",           "Notiz"),
    ("/raw",        "Rohnotizen"),
    ("/wiki",       "Wiki"),
    ("/graph",      "Graph"),
    ("/gaps",       "Offene Fragen"),
    ("/duplicates", "🔍 Duplikate"),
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
        f'<meta charset="UTF-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title>{PAGE_STYLE}</head>'
        f'<body>{nav_html(active)}{body}</body></html>'
    )


@router.get("/graph/data")
def graph_data():
    from graph_builder import build_graph
    data = build_graph()
    return JSONResponse(data)


@router.get("/graph", response_class=HTMLResponse)
def graph_view():
    body = """
    <h1>Wissens-Graph</h1>

    <!-- Legende -->
    <div class="legend">
      <div class="legend-item">
        <div class="legend-dot" style="background:#2563eb;"></div>
        Wiki-Seite
      </div>
      <div class="legend-item">
        <div class="legend-dot" style="background:#16a34a;"></div>
        Rohnotiz
      </div>
      <div class="legend-item">
        <div class="legend-dot" style="background:#dc2626;"></div>
        Offene Frage
      </div>
      <div class="legend-item">
        <div class="legend-dot" style="background:#9ca3af;"></div>
        Beantwortete Frage
      </div>
    </div>

    <!-- Kantentypen -->
    <p class="meta" style="margin-bottom:12px;">
      <strong>―</strong> Wiki↔Wiki &nbsp;
      <span style="color:#16a34a;"><strong>―</strong></span> Notiz→Wiki &nbsp;
      <span style="color:#dc2626;"><strong>―</strong></span> Frage→Wiki
    </p>

    <p class="meta">
      Klick auf Knoten öffnet die Seite · Ziehen verschiebt · Scrollen zoomt
    </p>

    <div id="graph-empty" class="meta" style="display:none;margin:24px 0;">
      Noch keine Daten vorhanden. Notizen erfassen und Agenten ausführen.
    </div>

    <!-- Tooltip -->
    <div id="tooltip" style="
      position:fixed; display:none; background:#1f2937; color:#fff;
      padding:8px 12px; border-radius:6px; font-size:13px;
      max-width:260px; pointer-events:none; z-index:999; line-height:1.5;">
    </div>

    <svg id="graph-svg" width="100%" height="580"
         style="border:1px solid #e5e7eb;border-radius:8px;
                background:#fafafa;cursor:grab;display:block;">
    </svg>

    <!-- Filter-Buttons -->
    <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
      <button onclick="filterNodes('all')"
              style="padding:6px 14px;border:1px solid #cbd5e1;border-radius:6px;
                     background:#fff;cursor:pointer;font-size:13px;">
        Alle anzeigen
      </button>
      <button onclick="filterNodes('wiki')"
              style="padding:6px 14px;border:1px solid #2563eb;border-radius:6px;
                     background:#eff6ff;color:#2563eb;cursor:pointer;font-size:13px;">
        Nur Wiki
      </button>
      <button onclick="filterNodes('raw')"
              style="padding:6px 14px;border:1px solid #16a34a;border-radius:6px;
                     background:#f0fdf4;color:#16a34a;cursor:pointer;font-size:13px;">
        Nur Notizen
      </button>
      <button onclick="filterNodes('question')"
              style="padding:6px 14px;border:1px solid #dc2626;border-radius:6px;
                     background:#fef2f2;color:#dc2626;cursor:pointer;font-size:13px;">
        Nur Fragen
      </button>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
    <script>
    (async function () {
      const data = await (await fetch('/graph/data')).json();

      if (!data.nodes.length) {
        document.getElementById('graph-empty').style.display = 'block';
        document.getElementById('graph-svg').style.display  = 'none';
        return;
      }

      const svg    = d3.select('#graph-svg');
      const W      = svg.node().clientWidth  || 820;
      const H      = 580;
      const tooltip = document.getElementById('tooltip');
      svg.attr('viewBox', `0 0 ${W} ${H}`);

      const container = svg.append('g');

      svg.call(
        d3.zoom().scaleExtent([0.2, 4])
          .on('zoom', e => container.attr('transform', e.transform))
      );

      // Kantenfarbe nach Beziehungstyp
      function edgeColor(rel) {
        if (rel === 'GESCHRIEBEN_ZU') return '#16a34a';
        if (rel === 'BEANTWORTET_IN') return '#dc2626';
        if (rel === 'OFFEN_ZU')       return '#f97316';
        return '#cbd5e1';  // VERKNUEPFT_MIT und Default
      }

      // Radius nach Typ
      function radius(d) {
        if (d.type === 'wiki')     return 22;
        if (d.type === 'raw')      return 14;
        if (d.type === 'question') return 18;
        return 16;
      }

      const sim = d3.forceSimulation(data.nodes)
        .force('link',    d3.forceLink(data.edges).id(d => d.id).distance(d => {
          // Notiz→Wiki enger, Frage→Wiki weiter
          if (d.relation === 'GESCHRIEBEN_ZU') return 90;
          if (d.relation === 'BEANTWORTET_IN') return 140;
          return 120;
        }))
        .force('charge',  d3.forceManyBody().strength(-280))
        .force('center',  d3.forceCenter(W / 2, H / 2))
        .force('collide', d3.forceCollide(d => radius(d) + 8));

      // Pfeilspitzen für gerichtete Kanten
      svg.append('defs').selectAll('marker')
        .data(['GESCHRIEBEN_ZU', 'BEANTWORTET_IN', 'VERKNUEPFT_MIT'])
        .join('marker')
          .attr('id',         d => `arrow-${d}`)
          .attr('viewBox',    '0 -5 10 10')
          .attr('refX',       28)
          .attr('refY',       0)
          .attr('markerWidth', 6)
          .attr('markerHeight', 6)
          .attr('orient',     'auto')
        .append('path')
          .attr('d',    'M0,-5L10,0L0,5')
          .attr('fill', d => edgeColor(d));

      const link = container.selectAll('line')
        .data(data.edges)
        .join('line')
          .attr('stroke',       d => edgeColor(d.relation))
          .attr('stroke-width', d => d.relation === 'VERKNUEPFT_MIT' ? 2 : 1.5)
          .attr('stroke-dasharray', d => d.relation === 'VERKNUEPFT_MIT' ? null : '5,3')
          .attr('marker-end',   d => d.relation !== 'VERKNUEPFT_MIT'
                                     ? `url(#arrow-${d.relation})` : null)
          .attr('opacity', 0.7);

      const node = container.selectAll('g.node')
        .data(data.nodes)
        .join('g')
          .attr('class',  'node')
          .style('cursor', d => d.url ? 'pointer' : 'default')
          .call(
            d3.drag()
              .on('start', (e, d) => { if (!e.active) sim.alphaTarget(0.3).restart(); d.fx=d.x; d.fy=d.y; })
              .on('drag',  (e, d) => { d.fx=e.x; d.fy=e.y; })
              .on('end',   (e, d) => { if (!e.active) sim.alphaTarget(0); d.fx=null; d.fy=null; })
          );

      node.append('circle')
        .attr('r',            d => radius(d))
        .attr('fill',         d => d.color)
        .attr('stroke',       '#fff')
        .attr('stroke-width', 2)
        .attr('opacity',      0.92);

      // Icon im Knoten (Emoji je nach Typ)
      node.append('text')
        .text(d => d.type === 'raw' ? '📝' : d.type === 'question' ? '❓' : '')
        .attr('text-anchor', 'middle')
        .attr('dominant-baseline', 'central')
        .attr('font-size', d => d.type === 'raw' ? '10px' : '13px')
        .style('pointer-events', 'none');

      // Label unterhalb
      node.append('text')
        .text(d => d.label.length > 18 ? d.label.slice(0,16) + '…' : d.label)
        .attr('text-anchor', 'middle')
        .attr('dy',          d => radius(d) + 13)
        .attr('font-size',   '11px')
        .attr('fill',        '#374151')
        .style('pointer-events', 'none');

      // Tooltip + Klick
      node
        .on('mouseover', (e, d) => {
          tooltip.style.display = 'block';
          tooltip.innerHTML = `
            <strong>${d.label}</strong><br>
            <span style="opacity:0.7">${d.type}</span>
            ${d.status ? ` · ${d.status}` : ''}
            ${d.preview ? `<br><em style="opacity:0.85">${d.preview}</em>` : ''}
          `;
        })
        .on('mousemove', e => {
          tooltip.style.left = (e.clientX + 14) + 'px';
          tooltip.style.top  = (e.clientY - 10) + 'px';
        })
        .on('mouseout',  () => { tooltip.style.display = 'none'; })
        .on('click',     (e, d) => { if (d.url) window.location.href = d.url; });

      sim.on('tick', () => {
        link
          .attr('x1', d => d.source.x)
          .attr('y1', d => d.source.y)
          .attr('x2', d => d.target.x)
          .attr('y2', d => d.target.y);
        node.attr('transform', d => `translate(${d.x},${d.y})`);
      });

      // Filter-Funktion
      window.filterNodes = function(type) {
        node.attr('opacity', d => type === 'all' || d.type === type ? 1 : 0.15);
        link.attr('opacity', d => {
          if (type === 'all') return 0.7;
          const srcType = data.nodes.find(n => n.id === (d.source.id||d.source))?.type;
          const tgtType = data.nodes.find(n => n.id === (d.target.id||d.target))?.type;
          return (srcType === type || tgtType === type) ? 0.7 : 0.05;
        });
      };

    })();
    </script>
    """
    return HTMLResponse(page_wrapper("Wissens-Graph", body, active="/graph"))
