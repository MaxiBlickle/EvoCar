# Poster-Konzept: EvoCar Blueprint 1-Pager

Selbstgebauter 1-Pager statt Canva (siehe `canva_anleitung.md` für die alte Variante).
Entstanden 2026-06-10 mit Claude (Cowork) — Design frei entwickelt, nicht nach dem alten
Canva-Prompt. Status: **Konzept/Mockup**, Kennzahlen sind noch Platzhalter.

---

## Design-Idee

Engineering-Blueprint trifft Mission-Poster. Kein Stock-Look, sondern: "der hat das
Ding wirklich gebaut". Das Poster erzählt die Projekt-Story in einem Blick:

1. **Blueprint-Header** — dunkles Navy (#0b1020) mit technischem Raster,
   Seitenansicht des Roboters als Konstruktionszeichnung (Bemaßungslinien,
   ESP32 + IMU eingezeichnet, Speed-Lines hinterm Rad)
2. **Hook-Zitat** — kursiv, wie ein Filmzitat: *"10.000 Sim-Runs. Einer davon zählt."*
   (aus MEDIA.md, Showcase-Video 0:00)
3. **Trajektorien-Plot Gen 1 → 50** — das Herzstück. Gen 1 driftet grau ab,
   Gen 25 gelb, Gen 50 cyan fast deckungsgleich auf der gestrichelten Soll-Geraden.
   Entspricht der geplanten M4.3-Visualisierung aus `opt_trajectories.csv`
4. **Terminal-Fenster** — Serial-CSV-Stream (115200 Baud) mit Annotation
   "drift: encoder L/R Δ ≈ 1.6 %" → motiviert nebenbei den ganzen Kalibrierungs-Loop
5. **Mission Timeline** — 4 Phasen mit ehrlichem Stand (Phase 1 ~80 %, Hardware
   bestellt), farbcodiert statt Fantasie-Metriken
6. **Footer** — Stack einzeilig + Name/Hochschule/Jahr

## Farbsprache (konsequent durchgezogen)

| Farbe | Hex | Bedeutung |
|---|---|---|
| Navy (Hintergrund) | `#0b1020` / Karten `#0d1428` | Blueprint-Papier |
| Cyan | `#38bdf8` | fertig / Simulation / Akzent |
| Gelb/Amber | `#fbbf24` | in Arbeit / Zwischenstand |
| Grau | `#334155` / `#475569` | wartet / neutral |
| Grid-Linien | `#16213e` / `#1e293b` | technisches Raster |

Regel: Farbe codiert Status, nicht Dekoration. Derselbe Code gilt im
Trajektorien-Plot (Generationen) und in der Timeline (Phasen).

## Was vor dem finalen Export ersetzt werden muss

- [ ] Trajektorien-Plot → echter Plot aus `data/opt_trajectories.csv` (nach M4.3)
- [ ] Terminal-Zeilen → echter Serial-Log-Auszug (nach M2.6)
- [ ] Encoder-Drift-Wert → gemessener Wert
- [ ] Timeline-Stände aktualisieren
- [ ] GitHub-URL im Footer ergänzen

## Prompt-Template (Reproduktion / Iteration mit Claude)

```
Erstelle einen 1-Pager / ein Poster für mein Robotik-Projekt EvoCar
(Sim-to-Real Differential Drive Robot, ESP32, PyBullet, Differential Evolution).

Stil: Engineering-Blueprint trifft Mission-Poster.
- Hintergrund: dunkles Navy #0b1020 mit dezentem technischem Raster
- Akzente: Cyan #38bdf8 (fertig/Sim), Amber #fbbf24 (in Arbeit), Grau (wartet)
- Header: Seitenansicht des Roboters als Konstruktionszeichnung mit
  Bemaßungslinien, ESP32 und IMU eingezeichnet
- Hook-Zitat kursiv: "10.000 Sim-Runs. Einer davon zählt."

Elemente:
1. Trajektorien-Plot: mehrere Fahrten von Generation 1 (grau, driftet ab)
   über Gen 25 (gelb) bis Gen 50 (cyan, deckungsgleich mit gestrichelter
   Soll-Geraden), Start- und Endpunkt markiert
2. Terminal-Fenster (Mac-Style-Dots) mit Serial-CSV-Stream und einer
   technischen Annotation (z.B. Encoder-Drift)
3. Timeline der 4 Phasen (Simulation / Hardware / Calibration / Evolution)
   mit farbcodiertem Status als Border-Top-Balken
4. Footer: Hardware-/Software-Stack einzeilig, Name + Hochschule + Jahr

Wichtig: Farbe codiert Status, nicht Dekoration. Ehrlicher Projektstand
statt erfundener Metriken. Echte Detailtiefe (Baudrate, CSV-Header,
Drift-Prozent) macht es glaubwürdig.
```

## HTML/SVG-Quellcode des Mockups

Direkt renderbar (z.B. in Browser einbetten, dann Screenshot/PDF-Export).
Für den finalen Export: Werte ersetzen (siehe Checkliste oben).

```html
<div style="width: 620px; background: #0b1020; border-radius: 4px; font-family: sans-serif; box-sizing: border-box; overflow: hidden;">

<svg width="100%" viewBox="0 0 620 240" role="img" aria-label="EvoCar blueprint header with robot side view">
  <rect width="620" height="240" fill="#0b1020"/>
  <g stroke="#16213e" stroke-width="0.5">
    <line x1="0" y1="40" x2="620" y2="40"/><line x1="0" y1="80" x2="620" y2="80"/><line x1="0" y1="120" x2="620" y2="120"/><line x1="0" y1="160" x2="620" y2="160"/><line x1="0" y1="200" x2="620" y2="200"/>
    <line x1="80" y1="0" x2="80" y2="240"/><line x1="160" y1="0" x2="160" y2="240"/><line x1="240" y1="0" x2="240" y2="240"/><line x1="320" y1="0" x2="320" y2="240"/><line x1="400" y1="0" x2="400" y2="240"/><line x1="480" y1="0" x2="480" y2="240"/><line x1="560" y1="0" x2="560" y2="240"/>
  </g>
  <text x="48" y="78" fill="#ffffff" font-size="52" font-weight="500">EvoCar</text>
  <text x="48" y="104" fill="#38bdf8" font-size="13" letter-spacing="3">SIM-TO-REAL DIGITAL TWIN PLATFORM</text>
  <text x="48" y="146" fill="#94a3b8" font-size="17" font-style="italic">"10.000 Sim-Runs. Einer davon zählt."</text>
  <g transform="translate(390,120)">
    <line x1="-10" y1="84" x2="210" y2="84" stroke="#334155" stroke-width="1"/>
    <rect x="30" y="30" width="140" height="34" rx="6" fill="#111c33" stroke="#38bdf8" stroke-width="1.5"/>
    <circle cx="60" cy="74" r="20" fill="#0b1020" stroke="#38bdf8" stroke-width="2"/>
    <circle cx="60" cy="74" r="6" fill="#1e293b" stroke="#64748b"/>
    <circle cx="150" cy="80" r="7" fill="#1e293b" stroke="#64748b" stroke-width="1.5"/>
    <rect x="58" y="14" width="56" height="16" rx="2" fill="#0f1a30" stroke="#fbbf24" stroke-width="1"/>
    <text x="86" y="25" text-anchor="middle" fill="#fbbf24" font-size="8" font-family="monospace">ESP32</text>
    <rect x="124" y="18" width="30" height="12" rx="2" fill="#0f1a30" stroke="#64748b"/>
    <text x="139" y="27" text-anchor="middle" fill="#94a3b8" font-size="7" font-family="monospace">IMU</text>
    <line x1="40" y1="30" x2="40" y2="2" stroke="#38bdf8" stroke-width="0.75" stroke-dasharray="3 3"/>
    <line x1="170" y1="30" x2="170" y2="2" stroke="#38bdf8" stroke-width="0.75" stroke-dasharray="3 3"/>
    <line x1="40" y1="6" x2="170" y2="6" stroke="#38bdf8" stroke-width="0.75"/>
    <text x="105" y="0" text-anchor="middle" fill="#38bdf8" font-size="8" font-family="monospace">chassis</text>
    <path d="M 8 60 Q 18 48 28 56" fill="none" stroke="#fbbf24" stroke-width="1.2"/>
    <path d="M 2 70 Q 14 56 26 64" fill="none" stroke="#fbbf24" stroke-width="1.2" opacity="0.5"/>
  </g>
</svg>

<div style="padding: 28px 48px 44px;">

<div style="display: grid; grid-template-columns: 1.4fr 1fr; gap: 18px;">
  <div style="border: 1px solid #1e293b; border-radius: 8px; padding: 16px 18px 10px; background: #0d1428;">
    <div style="font-size: 10.5px; letter-spacing: 2px; color: #38bdf8; margin-bottom: 4px;">EVOLUTION — TRAJECTORIES GEN 1 → 50</div>
    <svg width="100%" viewBox="0 0 300 150" role="img" aria-label="Trajectories converging to straight line over generations">
      <line x1="20" y1="130" x2="290" y2="130" stroke="#1e293b"/>
      <line x1="20" y1="10" x2="20" y2="130" stroke="#1e293b"/>
      <line x1="20" y1="70" x2="285" y2="70" stroke="#e2e8f0" stroke-width="1.2" stroke-dasharray="5 4"/>
      <text x="284" y="62" text-anchor="end" fill="#e2e8f0" font-size="8.5">target path</text>
      <path d="M 20 70 Q 100 130 230 145" fill="none" stroke="#475569" stroke-width="1.5" opacity="0.55"/>
      <path d="M 20 70 Q 110 118 250 128" fill="none" stroke="#475569" stroke-width="1.5" opacity="0.55"/>
      <path d="M 20 70 Q 120 106 265 110" fill="none" stroke="#fbbf24" stroke-width="1.5" opacity="0.7"/>
      <path d="M 20 70 Q 130 92 275 90" fill="none" stroke="#fbbf24" stroke-width="1.5" opacity="0.85"/>
      <path d="M 20 70 Q 140 76 283 73" fill="none" stroke="#38bdf8" stroke-width="2.2"/>
      <circle cx="20" cy="70" r="3.5" fill="#e2e8f0"/>
      <circle cx="283" cy="73" r="3.5" fill="#38bdf8"/>
      <text x="30" y="142" fill="#475569" font-size="8.5">gen 1</text>
      <text x="200" y="104" fill="#fbbf24" font-size="8.5">gen 25</text>
      <text x="230" y="64" fill="#38bdf8" font-size="8.5">gen 50</text>
    </svg>
  </div>
  <div style="display: flex; flex-direction: column; gap: 18px;">
    <div style="border: 1px solid #1e293b; border-radius: 8px; padding: 14px 16px; background: #0d1428; flex: 1;">
      <div style="font-size: 26px; font-weight: 500; color: #38bdf8;">2WD</div>
      <div style="font-size: 11px; color: #94a3b8; line-height: 1.5; margin-top: 4px;">differential drive, from scratch — kein Kit, kein Bausatz</div>
    </div>
    <div style="border: 1px solid #1e293b; border-radius: 8px; padding: 14px 16px; background: #0d1428; flex: 1;">
      <div style="font-size: 26px; font-weight: 500; color: #fbbf24;">6</div>
      <div style="font-size: 11px; color: #94a3b8; line-height: 1.5; margin-top: 4px;">Sensor-/Aktor-Komponenten, alle einzeln angesteuert &amp; geloggt</div>
    </div>
  </div>
</div>

<div style="border: 1px solid #1e293b; border-radius: 8px; margin-top: 18px; background: #080d1a; overflow: hidden;">
  <div style="display: flex; align-items: center; gap: 6px; padding: 8px 14px; border-bottom: 1px solid #1e293b;">
    <span style="width: 9px; height: 9px; border-radius: 50%; background: #ef4444; display: inline-block;"></span>
    <span style="width: 9px; height: 9px; border-radius: 50%; background: #fbbf24; display: inline-block;"></span>
    <span style="width: 9px; height: 9px; border-radius: 50%; background: #22c55e; display: inline-block;"></span>
    <span style="font-size: 10.5px; color: #475569; margin-left: 8px; font-family: monospace;">esp32 — serial 115200</span>
  </div>
  <div style="padding: 12px 16px; font-family: monospace; font-size: 11.5px; line-height: 1.8; color: #94a3b8;">
    <span style="color: #22c55e;">&gt;</span> MOTOR 50 50<br/>
    t,enc_l,enc_r,gyro_z,acc_x,cur_l,cur_r<br/>
    0.10, 142, 138, 0.021, 0.94, 0.31, 0.33<br/>
    0.20, 285, 279, 0.018, 0.12, 0.30, 0.32<br/>
    <span style="color: #38bdf8;">0.30, 428, 421, 0.014, 0.03, 0.30, 0.31</span> <span style="color: #475569;">← drift: encoder L/R Δ ≈ 1.6 %</span>
  </div>
</div>

<div style="font-size: 10.5px; letter-spacing: 2px; color: #38bdf8; margin: 26px 0 14px;">MISSION TIMELINE</div>
<div style="display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 10px;">
  <div style="border-top: 3px solid #38bdf8; padding: 10px 4px 0;">
    <div style="font-size: 12px; color: #e2e8f0; font-weight: 500;">Phase 1 · Simulation</div>
    <div style="font-size: 10.5px; color: #94a3b8; margin-top: 4px; line-height: 1.5;">PyBullet-Twin fährt, Sensoren validiert — ~80 %</div>
  </div>
  <div style="border-top: 3px solid #fbbf24; padding: 10px 4px 0;">
    <div style="font-size: 12px; color: #e2e8f0; font-weight: 500;">Phase 2 · Hardware</div>
    <div style="font-size: 10.5px; color: #94a3b8; margin-top: 4px; line-height: 1.5;">Teile bestellt, Lötkolben wartet</div>
  </div>
  <div style="border-top: 3px solid #334155; padding: 10px 4px 0;">
    <div style="font-size: 12px; color: #e2e8f0; font-weight: 500;">Phase 3 · Calibration</div>
    <div style="font-size: 10.5px; color: #94a3b8; margin-top: 4px; line-height: 1.5;">Sim gegen reale CSV-Daten fitten</div>
  </div>
  <div style="border-top: 3px solid #334155; padding: 10px 4px 0;">
    <div style="font-size: 12px; color: #e2e8f0; font-weight: 500;">Phase 4 · Evolution</div>
    <div style="font-size: 10.5px; color: #94a3b8; margin-top: 4px; line-height: 1.5;">10.000 Runs, Differential Evolution</div>
  </div>
</div>

<div style="margin-top: 28px; padding-top: 14px; border-top: 1px solid #1e293b; display: flex; justify-content: space-between; align-items: center;">
  <span style="font-size: 11px; color: #475569;">ESP32 · TB6612FNG · MPU6050 · INA219 · PyBullet · scipy</span>
  <span style="font-size: 11px; color: #38bdf8; font-family: monospace;">M. Blickle · HM München · 2026</span>
</div>

</div>
</div>
```

---

## Frühere Iterationen (gleiche Session)

- **v1:** 1:1-Umsetzung der `canva_anleitung.md` (dunkel #0f0f0f, Electric Blue
  #3b82f6, 3 Kennzahlen, Hardware/Software-Spalten) — solide, aber generisch
- **v2:** v1 + Top-Down-Roboter, Loop-Diagramm, Fitness-Kurve — Zwischenschritt
- **v3 (dieses Konzept):** freies Redesign, Blueprint-Ästhetik — Favorit

## Offene Ideen für weitere Varianten

- Helle/minimalistische Variante für Bewerbungs-PDFs (Druck-freundlich)
- Retro-Terminal-Ästhetik (alles monospace, grün auf schwarz)
- Export-Pipeline: HTML → Playwright-Screenshot → PNG/PDF nach `docs/media/showcase/`
