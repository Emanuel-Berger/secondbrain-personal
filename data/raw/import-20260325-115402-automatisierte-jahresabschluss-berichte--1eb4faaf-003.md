# Automatisierte Jahresabschluss-Berichte aus Addison (Teil 3)

Importiert aus Chat-Export · Konversation 1eb4faaf · 2026-03-25 11:54

## Frage

F: Welche IT-Infrastruktur ist in der Kanzlei vorhanden?
A: Ja, Windows-Server vorhanden

F: Was steht technisch in der Kanzlei zur Verfügung? (Wähle alle zutreffenden aus)
A: Word / Office 365, Kein Entwickler intern – muss wartbar bleiben, Bestehende Automatisierungstools (z.B. Power Automate)

## Antwort

Now I have enough info to design a lightweight architecture. Let me summarize:

- Data source: Word export directly from Addison
- Volume: 50-200 clients/reports per year
- Customizable per client: Cover page/logo/letterhead, Chapter structure
- Infrastructure: Windows Server
- Tech available: Office 365, no internal developer (must be maintainable), Power Automate

Let me design a lightweight, maintainable architecture that uses:
1. Power Automate as the orchestrator
2. Word templates with content controls per client
3. A simple config/mapping file (Excel) for client-specific settings
4. Possibly Python script for Word manipulation (python-docx) but since no developer... maybe keep it simpler

Actually, since no developer is available internally, I should lean heavily on Power Automate + Word templates with content controls. Let me think about this:

**Architecture:**

1. **Addison** → exports Word file per client
2. **SharePoint/Network Share** → drop zone for exported files
3. **Power Automate** → detects new file, reads client config from Excel
4. **Word Template per Mandant-Typ** → with content controls mapped to Addison export sections
5. **Power Automate** → assembles final document, triggers print/PDF

For the modular chapter structure, Word templates with building blocks or content controls make sense.

Let me create a nice architecture diagram.Perfekt, jetzt habe ich ein klares Bild. Ich entwerfe eine Architektur, die **ohne internen Entwickler wartbar** bleibt und auf eurer vorhandenen Infrastruktur aufsetzt.
```
This block is not supported on your current device yet.
```

Now I have the design guidelines. Let me create a nice architecture diagram for this Addison Word automation project.

The architecture should be:
1. **Addison** → Word Export (source)
2. **Network Share / SharePoint** → Drop Zone
3. **Mandanten-Konfig** → Excel-Tabelle (client config)
4. **Power Automate** → Orchestrator
5. **Word Template Engine** → Templates per Mandantentyp (with content controls)
6. **Output** → Finales Word-Dokument → Print / PDF

Let me design this as a flowchart/structural diagram.

Key components:
- Addison (source system)
- Word-Export (output from Addison)
- Netzlaufwerk (drop zone on Windows Server)
- Power Automate (trigger + orchestrator)
- Mandanten-Konfig (Excel table on SharePoint/Server)
- Template-Bibliothek (Word templates per client type)
- Zusammenführung (merge engine - Word macro or Python script... but no developer - so Word content controls)
- Finales Dokument
- Druck / PDF-Ausgabe

Since there's no developer, I should use:
- Power Automate for orchestration
- Word templates with Content Controls
- Excel as config store
- Word macros (VBA) or Power Automate's Word connector for assembly

Let me think about the layers:
1. Datenquelle: Addison
2. Ablageort: Netzlaufwerk (Windows Server)
3. Steuerung: Power Automate + Mandanten-Konfig (Excel)
4. Templates: Template-Bibliothek (Word)
5. Ausgabe: Finales Dokument → Druck/PDF

I'll make this a structural/flowchart hybrid with 3 color zones:
- Gray: infrastructure/storage
- Purple: orchestration/logic
- Teal: output

Let me plan the layout carefully.

I'll do a vertical flowchart:
- Row 1 (top): Addison system box
- Row 2: Netzlaufwerk (trigger zone) + Mandanten-Konfig (side)
- Row 3: Power Automate (orchestrator)
- Row 4: Template-Bibliothek
- Row 5: Dokumenten-Zusammenführung  
- Row 6: Druck / Archiv

Actually let me think about a clean structural diagram with 3 horizontal layers:

**Layer 1 - Datenquellen** (gray): Addison export → Netzlaufwerk
**Layer 2 - Steuerung** (purple): Power Automate + Mandanten-Konfig (Excel)
**Layer 3 - Ausgabe** (teal): Template-Assembly → Word-Dokument → Druck/PDF

Width: 680px

Let me plan coordinates:

ViewBox: 0 0 680 520

Layer 1 - Datenquellen: y=40, height=80
- Container rect: x=40, y=40, w=600, h=80
- Addison box: x=60, y=60, w=140, h=44
- Arrow →: x=200→240
- Netzlaufwerk box: x=240, y=60, w=160, h=44
- Arrow →: x=400→450 (to Power Automate below)
- Mandanten-Konfig box (Excel): x=440, y=60, w=160, h=44

Layer 2 - Steuerung: y=160, height=80
- Container: x=40, y=160, w=600, h=80
- Power Automate: x=240, y=178, w=200, h=44

Layer 3 - Template: y=280, height=80
- Container: x=40, y=280, w=600, h=80
- Template-Bibliothek: x=60, y=298, w=180, h=44
- Word-Zusammenführung: x=260, y=298, w=180, h=44

Layer 4 - Output: y=400, height=80
- Finales Dokument: x=180, y=418, w=180, h=44
- Druck/PDF: x=400, y=418, w=140, h=44

Actually this is getting complex. Let me simplify and make it cleaner.

Let me go with a top-down flowchart with 5 stages:

1. **Addison** (source) - coral
2. **Netzlaufwerk** (trigger) - gray  
3. **Power Automate + Mandanten-Konfig** (logic) - purple, side by side
4. **Template-Assembly** (creation) - teal
5. **Druck / PDF** (output) - green

Plus the Mandanten-Konfig Excel as a side input to step 3.

ViewBox: 0 0 680 580

Boxes width: 200, centered at x=340, so x=240..440

Steps:
- Step 1 (Addison): x=240, y=40, w=200, h=52
- Arrow: y=92→120
- Step 2 (Netzlaufwerk): x=240, y=120, w=200, h=52
- Arrow: y=172→200
- Step 3 (Power Automate): x=200, y=200, w=280, h=52
  - Side input arrow from Mandanten-Konfig
  - Mandanten-Konfig: x=530, y=200, w=120, h=52
  - Arrow from x=530→482 (horizontal)
- Arrow: y=252→280
- Step 4 (Template-Bibliothek + Zusammenführung):
  - Two boxes side by side: 
  - Template box: x=160, y=280, w=160, h=52
  - Zusammenführung: x=360, y=280, w=160, h=52
  - Arrow between them: x=320→360
- Arrow: y=332→360
- Step 5 (Finales Dokument): x=240, y=360, w=200, h=52
- Arrow: y=412→440
- Step 6 (Druck / Archiv): x=240, y=440, w=200, h=52

Total height: 440+52+40 = 532

Let me check arrow intersections. The side arrow from Mandanten-Konfig goes from x=530,y=226 to x=482,y=226. This is horizontal and at y=226, which is within step 3's rect (y=200 to y=252). Fine, it won't cross any other boxes.

Template and Zusammenführung arrows: 
- From Power Automate (center x=340, y=252) → goes down to... I need arrows to both Template and Zusammenführung boxes.
- From PA center (340, 252) to Template center (240, 280): diagonal - might look odd
- Better: fork from PA. Arrow to center of Template+Zusammenführung row. Maybe use a single "Dokumenten-Assembly" box instead.

Let me simplify to one box per step:

1. Addison (Quelldaten) - coral
2. Netzlaufwerk (Windows Server) - gray  
3. Power Automate (Orchestrierung) - purple
4. Word-Template (je Mandant) - teal
5. Finales Dokument - teal
6. Druck / PDF-Archiv - green

Side inputs:
- Mandanten-Konfig (Excel) → step 3
- Template-Bibliothek → step 4

Actually let me keep it really clean. I'll have the main flow as a vertical chain, and side nodes for config inputs.

Main flow (centered, x=240..440):
1. Addison Export (y=40)
2. Netzlaufwerk / SharePoint (y=130) 
3. Power Automate (y=220)
4. Word-Zusammenführung (y=310)
5. Finales Dokument (y=400)
6. Druck + Archiv (y=490)

Side nodes (right side, x=490..640):
- Mandanten-Konfig (y=220) → arrows left to step 3
- Template-Bibliothek (y=310) → arrows left to step 4

Let me check box widths:
- "Addison Export" → 13 chars at ~8px = ~104px + 48px padding = ~152px → 160px
- "Netzlaufwerk / SharePoint" → 25 chars = 200px + 48 = ~248px → 200px (might be tight, use shorter label)
- "Power Automate" → 14 chars = ~112px + 48 = ~160px → 180px
- "Word-Zusammenführung" → 20 chars = 160px + 48 = 208px → 220px
- "Finales Dokument" → 16 chars = 128px + 48 = 176px → 200px
- "Druck + Archiv" → 14 chars = 112px + 48 = 160px → 180px

Side nodes:
- "Mandanten-Konfig" → 16 chars = 128+48 = 176px → 160px at x=490
- "Template-Bibliothek" → 19 chars = 152+48 = 200px → but only ~150px space on right

Let me use x=50..440 for main flow (center at 245) and x=480..640 for side nodes.

Actually, let me use the full width. Main flow centered at x=340, boxes 240px wide (x=220..460). Right side nodes at x=490..630 (140px wide).

Steps at y:
1. y=50, h=52 → bottom=102
2. y=160, h=52 → bottom=212
3. y=270, h=52 → bottom=322
4. y=380, h=52 → bottom=432
5. y=450, h=52 → bottom=502

Hmm that's tight. Let me use:
1. y=40
2. y=130
3. y=220
4. y=310
5. y=400
6. y=490

ViewBox height = 490+52+40 = 582 → 582

Arrow y positions (bottom of box to top of next):
1→2: y1=92, y2=130 (gap of 38px, min 20 ok)
2→3: y1=182, y2=220
3→4: y1=272, y2=310
4→5: y1=362, y2=400
5→6: y1=452, y2=490

Side connections:
- Mandanten-Konfig box: x=490, y=220, w=140, h=52 → center at (560, 246)
  - Arrow from x=490,y=246 → x=460,y=246 (horizontal, into step 3's right edge)
- Template-Bibliothek box: x=490, y=310, w=140, h=52
  - Arrow from x=490,y=336 → x=460,y=336

Let me check: step 3 box is x=220..460, y=220..272. Side arrow at y=246 goes from x=490 to x=460. This enters from the right at y=246 which is within y=220..272. Good.
Step 4 box x=220..460, y=310..362. Side arrow at y=336 goes x=490→460. ✓

Box subtitles (≤5 words):
1. Addison: "Jahresabschluss als Word-Export"
2. Netzlaufwerk: "Ablagepfad je Mandant"
3. Power Automate: "Trigger + Steuerlogik"
4. Word-Zusammenführung: "Module nach Mandant-Profil"
5. Finales Dokument: "Reviewed + freigegeben"
6. Druck + Archiv: "PDF + Netzwerkdrucker"

Side nodes subtitles:
- Mandanten-Konfig: "Excel-Tabelle, je Klient"
- Template-Bibliothek: "Bausteine, Logos, Kapitel"

Let me check label widths:
- "Jahresabschluss als Word-Export" → 31 chars * 7px = 217px → needs box width 217+24 = 241px → use 260px, x=210
- Actually let me use shorter subtitles: "Word-Datei aus Addison" → 22 chars = 154+24 = 178 → 180px subtitle fits in 240px box

Let me recalculate. Main boxes: x=220, w=240, center at 340.

Subtitle char widths at 12px (ts): roughly 7px per char.
- "Jahresabschluss als Word-Export" → 31 * 7 = 217px. Box width 240px: 217 < 240. Fine.
- "Ablagepfad, Dateinamen" → 22 * 7 = 154px. Fine.
- "Trigger + Steuerlogik" → 21 * 7 = 147px. Fine.
- "Module nach Mandantenprofil" → 27 * 7 = 189px. Fine.
- "Vor Druck freigeben" → 19 * 7 = 133px. Fine.
- "PDF-Archiv + Drucker" → 20 * 7 = 140px. Fine.

Side boxes: x=490, w=150, center at 565.
- "Mandanten-Konfig" title: 16 * 8 = 128px < 150. Fine.
- "Excel, je Mandant" subtitle: 17 * 7 = 119px < 150. Fine.
- "Template-Bibliothek" title: 19 * 8 = 152px... slightly over 150px. Use "Template-Bibliothek" as title. 152px > 150. Hmm, I'll make it 160px wide, x=485, w=155.

Actually let me just use w=160 for side boxes, x=485. Center at 565.

Let me write the SVG now.

Colors:
- Step 1 (Addison): c-coral (external system)
- Step 2 (Netzlaufwerk): c-gray (infrastructure)
- Step 3 (Power Automate): c-purple (orchestration/logic)
- Step 4 (Word-Zusammenführung): c-teal (processing)
- Step 5 (Finales Dokument): c-teal
- Step 6 (Druck+Archiv): c-green (output)

Side nodes:
- Mandanten-Konfig: c-amber (config)
- Template-Bibliothek: c-amber (config)

Arrows: standard arr class with arrow marker.

Let me also add a section label on the left for the "layers":
- "Daten" label at y=66
- "Transport" label at y=156
- "Logik" label at y=246
- "Erstellung" label at y=336
- "Prüfung" label at y=426
- "Ausgabe" label at y=516

Actually this might clutter. Let me skip section labels and use clickable nodes instead.

Let me compute precise coordinates:

ViewBox: 0 0 680 582

Main boxes (x=210, w=260, center=340):
1. y=40: Addison Export
2. y=140: Netzlaufwerk (Windows Server)
3. y=240: Power Automate
4. y=340: Word-Zusammenführung
5. y=440: Finales Dokument
6. y=520: no, too crowded. Let me use 5 steps instead.

Actually 6 steps feels like a lot. Let me consolidate:

1. Addison Export
2. Ablagepfad (Netzlaufwerk)
3. Power Automate (with side: Mandanten-Konfig)
4. Template Assembly (with side: Template-Bibliothek)  
5. Druck + Archiv

5 steps:
y values: 40, 140, 240, 340, 440
ViewBox height: 440+52+40 = 532

Arrows: 
1→2: y=92→140
2→3: y=192→240
3→4: y=292→340
4→5: y=392→440

Side:
- Mandanten-Konfig: x=485, y=240, w=155, h=52
  - Arrow: from x=485,y=266 to x=470,y=266 (enters step 3's right)
- Template-Bibliothek: x=485, y=340, w=155, h=52
  - Arrow: from x=485,y=366 to x=470,y=366

Step 3 box: x=210,y=240,w=260 → right edge x=470. Side arrow from x=485 to x=470. ✓
Step 4 box: x=210,y=340,w=260 → right edge x=470. Side arrow from x=485 to x=470. ✓

These look good. Let me also think about whether any main flow arrows cross anything. All main flow arrows are at x=340 (center), going straight down. No side boxes are at x=340. The side boxes are at x=485-640. 

The side arrows are horizontal at y=266 and y=366. Do they cross any main flow arrows? Main flow arrows are at x=340 going vertically. The horizontal side arrow at y=266 goes from x=485 to x=470, which is x>470, never reaching x=340. ✓

Let me also add left-side labels (optional). I'll skip them for cleanliness.

Final SVG:

```svg
<svg width="100%" viewBox="0 0 680 540">
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  </marker>
</defs>

<!-- Step 1: Addison Export -->
<g class="node c-coral" onclick="sendPrompt('Wie exportiert Addison die Jahresabschlüsse?')">
  <rect x="210" y="40" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="60" text-anchor="middle" dominant-baseline="central">Addison Export</text>
  <text class="ts" x="340" y="78" text-anchor="middle" dominant-baseline="central">Jahresabschluss als Word-Datei</text>
</g>

<!-- Arrow 1→2 -->
<line x1="340" y1="96" x2="340" y2="130" class="arr" marker-end="url(#arrow)"/>

<!-- Step 2: Netzlaufwerk -->
<g class="node c-gray" onclick="sendPrompt('Wie wird das Netzlaufwerk als Trigger genutzt?')">
  <rect x="210" y="130" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="150" text-anchor="middle" dominant-baseline="central">Ablagepfad (Netzlaufwerk)</text>
  <text class="ts" x="340" y="168" text-anchor="middle" dominant-baseline="central">Dateiablage je Mandant</text>
</g>

<!-- Arrow 2→3 -->
<line x1="340" y1="186" x2="340" y2="220" class="arr" marker-end="url(#arrow)"/>

<!-- Step 3: Power Automate -->
<g class="node c-purple" onclick="sendPrompt('Was steuert Power Automate in diesem Prozess?')">
  <rect x="210" y="220" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="240" text-anchor="middle" dominant-baseline="central">Power Automate</text>
  <text class="ts" x="340" y="258" text-anchor="middle" dominant-baseline="central">Trigger + Steuerlogik</text>
</g>

<!-- Side: Mandanten-Konfig -->
<g class="node c-amber" onclick="sendPrompt('Wie ist die Mandanten-Konfiguration aufgebaut?')">
  <rect x="488" y="220" width="152" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="564" y="240" text-anchor="middle" dominant-baseline="central">Mandanten-Konfig</text>
  <text class="ts" x="564" y="258" text-anchor="middle" dominant-baseline="central">Excel, je Mandant</text>
</g>
<line x1="488" y1="248" x2="471" y2="248" class="arr" marker-end="url(#arrow)"/>

<!-- Arrow 3→4 -->
<line x1="340" y1="276" x2="340" y2="310" class="arr" marker-end="url(#arrow)"/>

<!-- Step 4: Word-Zusammenführung -->
<g class="node c-teal" onclick="sendPrompt('Wie funktioniert die Word-Zusammenführung technisch?')">
  <rect x="210" y="310" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="330" text-anchor="middle" dominant-baseline="central">Word-Zusammenführung</text>
  <text class="ts" x="340" y="348" text-anchor="middle" dominant-baseline="central">Module nach Mandantenprofil</text>
</g>

<!-- Side: Template-Bibliothek -->
<g class="node c-amber" onclick="sendPrompt('Wie ist die Template-Bibliothek strukturiert?')">
  <rect x="488" y="310" width="152" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="564" y="330" text-anchor="middle" dominant-baseline="central">Template-Bibliothek</text>
  <text class="ts" x="564" y="348" text-anchor="middle" dominant-baseline="central">Bausteine, Logos, Kapitel</text>
</g>
<line x1="488" y1="338" x2="471" y2="338" class="arr" marker-end="url(#arrow)"/>

<!-- Arrow 4→5 -->
<line x1="340" y1="366" x2="340" y2="400" class="arr" marker-end="url(#arrow)"/>

<!-- Step 5: Druck + Archiv -->
<g class="node c-green" onclick="sendPrompt('Wie wird der Druck und die Archivierung umgesetzt?')">
  <rect x="210" y="400" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="420" text-anchor="middle" dominant-baseline="central">Druck + Archiv</text>
  <text class="ts" x="340" y="438" text-anchor="middle" dominant-baseline="central">PDF-Archiv + Netzwerkdrucker</text>
</g>

</svg>
```

Wait, let me double-check the subtitle char width for step 4:
"Module nach Mandantenprofil" → 27 chars * 7px = 189px. Box width = 260. 189 < 260. ✓

"Jahresabschluss als Word-Datei" → 30 chars * 7px = 210px. Box width = 260. ✓

"Template-Bibliothek" title → 19 chars * 8px = 152px. Box width = 152. Hmm, 152 exactly. That's tight. Let me check: the font calibration says "Authentication Service" (22 chars) renders at 167px. So roughly 7.6px per char at 14px/500weight. "Template-Bibliothek" = 19 chars → ~144px. 152px box minus 24px padding = 128px. 144 > 128. That's too tight!

Let me widen the side boxes to 170px: x=480, w=170, center=565.
"Template-Bibliothek" = 144px < 170-24=146. Very tight still.

Let me try w=180, x=478:
"Template-Bibliothek" = 144px < 180-24=156. ✓

But then right edge = 478+180 = 658 < 680. ✓

"Mandanten-Konfig" title = 16 chars * 7.6px = 122px < 156. ✓
"Excel, je Mandant" subtitle = 17 chars * 7px = 119px < 180-24=156. ✓
"Bausteine, Logos, Kapitel" subtitle = 25 chars * 7px = 175px... 175 > 156. Too wide!

Use "Bausteine + Kapitelstruktur" → 27... also wide. Use "Deckblatt, Kapitel, Logo" → 24 * 7 = 168px. Still > 156.

Let me shorten: "Deckblatt, Kapitel" → 18 * 7 = 126px. ✓

Or "Logos, Kapitel, Module" → 22 * 7 = 154px. Still marginal.

Let me use: "Logos + Kapitelmodule" → 21 chars = 147px < 156. ✓

Actually I'll use "Logos, Kapitel, Text" → 20 * 7 = 140px < 156. ✓

Or keep it simple: "Word-Bausteine" → 14 * 7 = 98px. Fine.

Let me finalize with:
- Side box: x=480, w=180, center=570
- "Mandanten-Konfig" / "Excel je Mandant" 
- "Template-Bibliothek" / "Word-Bausteine"

Side arrows: from x=480,y=248 to x=471,y=248 (gap of 9px, minimal but ok - arrow will show)
Wait, if main box right edge is 210+260=470, and side box left edge is 480, there's a 10px gap. Arrow from 480 to 470 = 10px arrow. That's too short to see well.

Let me make main box narrower or side box further right. 

Option: Main box x=180, w=240, right edge=420. Side box x=460, left edge=460. Gap = 40px. Arrow from 460 to 421 = 39px. Much better.

Main center = 180+120 = 300. Hmm, that's left of center.

Or: main box x=140, w=300, center=290, right edge=440. Side box x=480, w=160, center=560. Arrow from 480 to 441 = 39px. Better.

Title widths at 300px box:
"Jahresabschluss als Word-Datei" = 210px < 300. ✓
"Module nach Mandantenprofil" = 189px < 300. ✓

Side box at 160px width, center=560:
"Template-Bibliothek" = 144px < 160-24=136. Hmm, 144 > 136. Still too tight!

OK let me just use "Template-Lib." or pick something shorter. 

"Template-Vorlagen" → 17 chars * 7.6 = 129px < 136. ✓
"Mandanten-Konfig" → 16 chars * 7.6 = 122px < 136. ✓
"Excel je Mandant" subtitle → 16 * 7 = 112px < 136. ✓
"Word-Bausteine" subtitle → 14 * 7 = 98px < 136. ✓

OK let me use:
- Main box: x=140, w=300, center=290, right edge=440
- Side box: x=480, w=160, center=560, right edge=640

Side arrows: from x=480,y=Y to x=441,y=Y (39px arrow). ✓

But center at 290 means the main flow is off-center... The total diagram width is 680, and I want the visual balance to work. With main column at x=140..440 and side column at x=480..640:
- Main column center: 290
- Overall space: 640px used (40px left margin)
- Visually it looks like the main flow is left-shifted

Alternatively, I can center the main boxes at ~300, and accept it won't be perfectly centered.

Or I can make the side boxes overlay... or just make a two-column visual layout.

Actually, you know what, let me just go with the original plan but use slightly wider side boxes, pushing them to the right edge of the viewbox:

Main: x=210, w=260, center=340, right edge=470
Side: x=500, w=170, center=585, right edge=670 (670 < 680 ✓)
Gap: 500-470 = 30px. Arrow from 500,y to 471,y = 29px. OK.

"Template-Bibliothek" title: 19 * 7.6px = 144px. Box inner width = 170-24 = 146px. 144 < 146. Just barely fits! ✓

Let me go with this. Let me write the final SVG.

Actually the calibration table says "Authentication Service" (22 chars, weight 500, 14px) = 167px. So per char = 167/22 ≈ 7.6px.

"Template-Bibliothek" = 19 chars → 19 * 7.6 = 144.4px
Inner width with padding: 170 - 24 = 146px
144 < 146. Technically fits. But very snug. Let me add 10px → w=180.

Side: x=495, w=180, center=585, right edge=675 (< 680 ✓)
Gap: 495-470 = 25px. Arrow 25px. Minimal but visible.

"Template-Bibliothek" = 144px, inner width = 180-24 = 156px. ✓

Let me go with this final plan and write the SVG.

Actually wait, I realize I should double check the two-line box heights. With title at y+18 and subtitle at y+38, for a 56px box: title center at y+18, subtitle center at y+38. That means:
- y+18 dominant-baseline="central" → text center at y+18 ✓
- y+38 dominant-baseline="central" → text center at y+38

Actually for my boxes I've been placing the text with specific y values. For a box at y=40, h=56:
- Title should be at approximately y=40+56*0.38 = y=40+21 = 61? Or y+18?
- Subtitle at y+38?

Looking at the module examples, for a 56px tall two-line box:
- Title at y+16 (from top), subtitle at y+38

Let me use: title at y+18, subtitle at y+38.

For box at y=40: title y=58, subtitle y=78.
For box at y=130: title y=148, subtitle y=168.
For box at y=220: title y=238, subtitle y=258.
For box at y=310: title y=328, subtitle y=348.
For box at y=400: title y=418, subtitle y=438.

Side boxes (same y values as corresponding main boxes):
y=220: side title y=238, subtitle y=258.
y=310: side title y=328, subtitle y=348.

Arrows:
Main flow:
- 1→2: from y=40+56=96 to y=130. Arrow at x=340.
- 2→3: from y=186 to y=220.
- 3→4: from y=276 to y=310.
- 4→5: from y=366 to y=400.

Side arrows (horizontal, at midpoint of boxes):
- Mandanten-Konfig (y=220, h=56) → midpoint y=248. Arrow from x=495,y=248 to x=471,y=248.
- Template-Bibliothek (y=310, h=56) → midpoint y=338. Arrow from x=495,y=338 to x=471,y=338.

Check: does side arrow at y=248 cross any main flow vertical arrows?
Main arrows are at x=340 (vertical). Side arrows at x=495→471. Min x of side arrow = 471. This doesn't reach x=340. ✓

ViewBox height: 400+56+40 = 496. Let me use 500.

Let me now write the complete, clean SVG:

```svg
<svg width="100%" viewBox="0 0 680 500">
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  </marker>
</defs>

<!-- Step 1: Addison Export -->
<g class="node c-coral" onclick="sendPrompt('Wie exportiert Addison die Jahresabschlüsse als Word-Datei?')">
  <rect x="210" y="40" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="58" text-anchor="middle" dominant-baseline="central">Addison Export</text>
  <text class="ts" x="340" y="78" text-anchor="middle" dominant-baseline="central">Jahresabschluss als Word-Datei</text>
</g>

<!-- Arrow 1→2 -->
<line x1="340" y1="96" x2="340" y2="130" class="arr" marker-end="url(#arrow)" stroke="var(--t)"/>

<!-- Step 2: Netzlaufwerk -->
<g class="node c-gray" onclick="sendPrompt('Wie funktioniert die Ablage auf dem Netzlaufwerk als Trigger?')">
  <rect x="210" y="130" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="148" text-anchor="middle" dominant-baseline="central">Netzlaufwerk (Windows Server)</text>
  <text class="ts" x="340" y="168" text-anchor="middle" dominant-baseline="central">Ablage je Mandant</text>
</g>

<!-- Arrow 2→3 -->
<line x1="340" y1="186" x2="340" y2="220" class="arr" marker-end="url(#arrow)" stroke="var(--t)"/>

<!-- Step 3: Power Automate -->
<g class="node c-purple" onclick="sendPrompt('Was genau steuert Power Automate in diesem Prozess?')">
  <rect x="210" y="220" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="238" text-anchor="middle" dominant-baseline="central">Power Automate</text>
  <text class="ts" x="340" y="258" text-anchor="middle" dominant-baseline="central">Trigger + Steuerlogik</text>
</g>

<!-- Side: Mandanten-Konfig -->
<g class="node c-amber" onclick="sendPrompt('Wie ist die Mandanten-Konfiguration in Excel aufgebaut?')">
  <rect x="495" y="220" width="180" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="585" y="238" text-anchor="middle" dominant-baseline="central">Mandanten-Konfig</text>
  <text class="ts" x="585" y="258" text-anchor="middle" dominant-baseline="central">Excel je Mandant</text>
</g>
<line x1="495" y1="248" x2="471" y2="248" class="arr" marker-end="url(#arrow)" stroke="var(--t)"/>

<!-- Arrow 3→4 -->
<line x1="340" y1="276" x2="340" y2="310" class="arr" marker-end="url(#arrow)" stroke="var(--t)"/>

<!-- Step 4: Word-Zusammenführung -->
<g class="node c-teal" onclick="sendPrompt('Wie funktioniert die Word-Zusammenführung mit Power Automate?')">
  <rect x="210" y="310" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="328" text-anchor="middle" dominant-baseline="central">Word-Zusammenführung</text>
  <text class="ts" x="340" y="348" text-anchor="middle" dominant-baseline="central">Module nach Mandantenprofil</text>
</g>

<!-- Side: Template-Bibliothek -->
<g class="node c-amber" onclick="sendPrompt('Wie ist die Template-Bibliothek aufgebaut?')">
  <rect x="495" y="310" width="180" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="585" y="328" text-anchor="middle" dominant-baseline="central">Template-Bibliothek</text>
  <text class="ts" x="585" y="348" text-anchor="middle" dominant-baseline="central">Word-Bausteine + Logos</text>
</g>
<line x1="495" y1="338" x2="471" y2="338" class="arr" marker-end="url(#arrow)" stroke="var(--t)"/>

<!-- Arrow 4→5 -->
<line x1="340" y1="366" x2="340" y2="400" class="arr" marker-end="url(#arrow)" stroke="var(--t)"/>

<!-- Step 5: Druck + Archiv -->
<g class="node c-green" onclick="sendPrompt('Wie wird der automatische Druck und die Archivierung umgesetzt?')">
  <rect x="210" y="400" width="260" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="418" text-anchor="middle" dominant-baseline="central">Druck + Archiv</text>
  <text class="ts" x="340" y="438" text-anchor="middle" dominant-baseline="central">PDF-Archiv + Netzwerkdrucker</text>
</g>

</svg>
```

Wait, I need to check "Netzlaufwerk (Windows Server)" title width:
"Netzlaufwerk (Windows Server)" = 29 chars * 7.6px = 220px. Box inner width = 260-24 = 236px. 220 < 236. ✓

"Word-Zusammenführung" title: 20 chars * 7.6 = 152px < 236. ✓

"Module nach Mandantenprofil" subtitle: 27 chars * 7px = 189px < 236. ✓

"Jahresabschluss als Word-Datei" subtitle: 30 chars * 7px = 210px < 236. ✓

"PDF-Archiv + Netzwerkdrucker" subtitle: 28 * 7 = 196px < 236. ✓

All good! 

Now I also need to check that the `arr` class sets stroke properly. Looking at the prebuilt classes: `class="arr"` = arrow line (1.5px, open chevron head). It should use var(--t) for stroke. I shouldn't need to add stroke="var(--t)" explicitly... but let me add it to be safe.

Actually the `arr` class description says it sets color from the design system. Let me not override it.

Let me also remove the `stroke="var(--t)"` from the line elements since the `arr` class handles that.

One more thing: The viewBox says 0 0 680 500. The bottom of the last box is at y=400+56=456. Plus 40px buffer = 496. So viewBox height 500 is fine.

Let me clean up the SVG and write the final version.Hier ist die Architektur, die auf eure bestehende Infrastruktur aufbaut — kein Entwickler nötig, alles mit Office 365 und Power Automate wartbar. Klick auf einen Baustein für mehr Details.
```
This block is not supported on your current device yet.
```

Now let me explain the architecture in prose.Die Kernidee: **Power Automate** ist der Dirigent — kein Code, alles per Klick konfigurierbar.

**Wie es funktioniert:** Sobald eine neue Word-Datei aus Addison auf dem Netzlaufwerk landet (im richtigen Mandanten-Ordner), schlägt Power Automate an. Es liest aus der Excel-Konfig-Tabelle, welche Kapitel, welches Logo und welchen Briefkopf dieser Mandant bekommt. Dann zieht es die passenden Bausteine aus der Template-Bibliothek, fügt alles zusammen und schickt das fertige Dokument zum Drucker und ins Archiv.

**Die zwei Amber-Bausteine** (Mandanten-Konfig + Template-Bibliothek) sind der Schlüssel zur Modularisierung — die können Kanzleimitarbeiter selbst pflegen, ohne Entwickler.

Klick auf jeden Baustein im Diagramm, um tiefer einzusteigen. Ich würde als nächstes vorschlagen, die **Struktur der Excel-Konfig-Tabelle** und die **Template-Bibliothek** im Detail zu durchdenken — das ist das Herzstück. Womit wollen wir anfangen?
