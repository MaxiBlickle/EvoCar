# EvoCar – Detaillierter Phasenplan

Arbeitsplan mit Meilensteinen, Tasks und Akzeptanzkriterien.
Dieses Dokument ist die operative Referenz — CONTEXT.md bleibt der Überblick.

---

## Phase 1 — Simulation (Vor Hardware-Ankunft)

**Ziel:** Eine stabile, validierte PyBullet-Simulation die als Grundlage für Phase 3 dient.

**Status:** ~80% fertig. Simulation läuft, aber mehrere Tasks offen.

---

### Meilenstein 1.1 — Umgebung & Basisstruktur ✅

- [x] PyBullet Environment: Plane, Gravity, GUI-Mode
- [x] `SimulationEnvironment` Klasse mit `step()`, `reset()`, `close()`
- [x] `DifferentialDriveRobot` Klasse mit `set_velocity()`, `get_state()`
- [x] Importfehler behoben, `test_simulation.py` läuft aus Projektstamm

**Akzeptanzkriterium:** `python scripts/test_simulation.py` läuft ohne Fehler durch ✅

---

### Meilenstein 1.2 — RobotConfig: offene Fragen recherchieren

Hardware ist noch nicht da — keine echten Messungen möglich. Ziel dieses Meilensteins: alle offenen Fragen identifizieren und soweit möglich aus Datenblättern beantworten. Echte Messwerte kommen erst in Phase 2 (M2.0).

**Noch zu recherchieren — Antworten in `hardware/specs.md` eintragen:**

- [ ] Welchen Rad-Radius haben die bestellten Räder? → Produktseite / Datenblatt prüfen
- [ ] Welchen Rad-Abstand wird die Konstruktion haben? → grobe Schätzung aus Gehäuse-Planung
- [ ] Welche max. RPM hat der bestellte Motor bei Nennspannung? → Datenblatt prüfen
- [ ] Wie viele Ticks pro Umdrehung hat der bestellte Encoder? → Datenblatt prüfen
- [ ] Welches Gewicht ist realistisch für den Aufbau? → grobe Schätzung

Bis die Recherche abgeschlossen ist: Platzhalter im Code belassen mit Kommentar:
`# TODO — see hardware/specs.md, replace in Phase 2 (M2.0)`

**Akzeptanzkriterium:** `hardware/specs.md` existiert mit allen offenen Fragen beantwortet (auch wenn Antwort nur "Schätzung: X" ist). Code enthält `# TODO`-Kommentare statt falscher Zahlenwerte.

---

### Meilenstein 1.3 — Testpfad & Trajectory Plot

- [ ] **Zuerst:** Heading-basierte Velocity-Transformation implementieren in `_update_physics()`: `linear_vel` muss mit aktuellem Yaw aus `quat` rotiert werden bevor er an `resetBaseVelocity` übergeben wird — sonst bewegt sich der Roboter immer entlang der Welt-X-Achse unabhängig davon wohin er schaut, und Kurvenfahrt ist physikalisch unmöglich
- [ ] `scripts/test_simulation.py` um Trajectory-Logging erweitern: Position pro Schritt in Liste speichern
- [ ] Plot nach Simulationsende: X/Y-Trajektorie mit matplotlib
- [ ] Drei Manöver testen und plotten:
  - Geradeausfahrt 2s vorwärts → erwartete Distanz berechnen und mit Plot vergleichen
  - Rückwärtsfahrt 2s → Rückkehr zum Startpunkt ±2cm
  - Rechtsdrehung 1s → erwarteter Drehwinkel aus Geometrie (Rad-Abstand × π / Fahrzeit) berechnen
- [ ] CSV-Export: Zeitstempel, Position, Velocity, Encoder, IMU pro Step
- [ ] **Sim-Video aufnehmen:** alle 3 Manöver als MP4 via `p.startStateLogging()` speichern → `docs/media/phase1/`
- [ ] Trajectory-Plot als PNG exportieren → `docs/media/phase1/`

**Akzeptanzkriterium:** Plot zeigt plausible Trajektorie — Kurvenfahrt dreht sich wirklich, fährt nicht nur schräg. Geradeausfahrt bei 50 PWM für 2s stimmt mit theoretischer Distanz (v = wheel_radius × ω) auf ±15% überein. CSV wird korrekt geschrieben.

---

### Meilenstein 1.4 — Sensor-Pipeline validieren & korrigieren

- [ ] **IMU-Beschleunigung korrigieren:** `imu_accel` liefert aktuell Geschwindigkeit (m/s) statt Beschleunigung (m/s²). Fix: vorherige Velocity speichern, `accel = (velocity - prev_velocity) / dt`, dann Gravitationsvektor `[0, 0, 9.81]` addieren
- [ ] **Einheiten vereinheitlichen:** Interface-Entscheidung treffen — `set_motor_speeds` in rad/s oder RPM? `max_motor_speed` anpassen, Encoder-Formel (`/ 100` magic number) durch korrekte Umrechnung ersetzen: `ticks_per_step = omega_rad_s * encoder_ticks_per_rev / (2π) * dt`
- [ ] **Strom-Maximum konfigurierbar machen:** `2.0 A` Decke in `current_left/right` als `max_current_A` in `RobotConfig` auslagern
- [ ] Encoder-Ticks pro Schritt verifizieren: bei konstanter Geschwindigkeit müssen Ticks monoton steigen
- [ ] IMU-Daten plausibel: `imu_accel_z ≈ 9.81 m/s²` im Stand (nach Fix), `gz ≈ 0` im Stand
- [ ] `imu_noise_std` testen: 100 Schritte im Stand → Standardabweichung mit Config-Wert vergleichen
- [ ] Strom-Simulation: steigt mit Last, sinkt im Leerlauf

**Akzeptanzkriterium:** Alle Sensordaten physikalisch plausibel. `validate_sensors.py` schreiben und ausführen — alle Checks grün. `imu_accel_z` im Stand zwischen 9.5 und 10.1 m/s².

---

### Meilenstein 1.5 — CalibrationManager aufräumen & synthetisch testen

- [ ] **API-Inkonsistenz beheben:** `add_measurement_pair()` ist aktuell `pass` und speichert nichts. Entscheidung: entweder `self._measurement_pairs` Liste einführen + `add_measurement_pair()` befüllen + `compute_calibration()` ohne Argument aufrufen, oder `add_measurement_pair()` entfernen und nur `compute_calibration(pairs)` mit expliziter Liste nutzen
- [ ] **Doppelte Hardware-Werte entfernen:** `wheel_radius` und `wheel_separation` sind in `CalibrationManager.__init__` hardcodiert — sollen aus `RobotConfig` kommen, nicht selbst definiert sein
- [ ] `compute_calibration()` als Prototyp implementieren: einfaches Least-Squares-Fitting für `motor_speed_scale` und `encoder_scale_left/right` — **Achtung:** wird in M3.4 durch vollständige Nelder-Mead-Implementierung ersetzt. Hier nur Grundstruktur und Interface festlegen
- [ ] Synthetischer Test: Sim-Daten mit bekanntem Faktor skalieren → CalibrationManager muss diesen Faktor zurückfinden (±5%)
- [ ] `save()` und `load()` testen: Parameter speichern, neu laden, identisch?
- [ ] `apply_calibration()` testen: Eingabe × Kalibrierparameter = erwartete Ausgabe

**Akzeptanzkriterium:** `scripts/test_calibration.py` läuft durch. Synthetischer Test: motor_speed_scale = 1.5 eingespeist → Manager erkennt 1.5 ±0.1. Keine doppelten Hardware-Werte mehr im Code.

---

### Meilenstein 1.6 — collect_data.py korrigieren & validieren

- [ ] **Relativen Pfad fixen:** `../data/sensor_data` ist relativ zum Arbeitsverzeichnis → Datei landet im falschen Ordner wenn nicht exakt aus `scripts/` gestartet. Fix: `Path(__file__).parent.parent / 'data' / 'sensor_data'`
- [ ] **"Total distance" Berechnung korrigieren:** Aktuell wird Euklidischer Abstand vom Ursprung berechnet — bei Kurvenfahrt bedeutungslos. Fix: Summe aller Schritt-Distanzen `Σ √(Δx² + Δy²)`
- [ ] `scripts/collect_data.py` ausführen und prüfen: CSV korrekt angelegt, Header stimmt
- [ ] Prüfen: Daten wachsen pro Schritt, kein NaN, keine konstanten Werte
- [ ] Dateinamen-Schema: `data/sim_YYYY-MM-DD_HH-MM-SS.csv`

**Akzeptanzkriterium:** CSV mit mindestens 1000 Zeilen fehlerfrei geschrieben, egal aus welchem Verzeichnis das Skript aufgerufen wird. Pandas `read_csv()` lädt ohne Fehler, `df.describe()` zeigt Varianz in allen Spalten.

---

### Phase 1 — Definition of Done

Alle 6 Meilensteine abgehakt. SYNC.md und JOURNAL.md auf aktuellem Stand. `RobotConfig` enthält Schätzwerte mit Quellenangabe — echte Werte folgen in Phase 2. CSV-Schema aus M1.3 dokumentiert (Spalten, Einheiten) — wird in Phase 3 (M3.3) mit Real-CSV verglichen und muss kompatibel sein.

---

## Phase 2 — Firmware (Hardware kommt bald)

**Ziel:** ESP32 sendet zuverlässig Serial-CSV mit allen Sensordaten. Python auf PC liest und plottet live.

**Abhängigkeit:** Hardware muss vorhanden sein.

---

### Meilenstein 2.0 — RobotConfig mit echten Werten (Hardware-Ankunft)

- [ ] **📸 Foto: alle Teile ausgepackt, noch unverbaut** — einmalige Gelegenheit, gutes Licht, vor dem Aufbau → `docs/media/phase2/`
- [ ] Rad-Radius messen (Schieblehre) → `wheel_radius` in Metern
- [ ] Rad-Abstand messen (Mitte Rad zu Mitte Rad) → `wheel_separation` in Metern
- [ ] Roboter wiegen → `mass` in kg
- [ ] Motor-Datenblatt: max RPM bei Nennspannung → `max_motor_speed`
- [ ] Encoder-Auflösung aus Datenblatt → `encoder_ticks_per_rev`
- [ ] Schätzwerte aus Phase 1 in JOURNAL.md als "ersetzt durch Messung" markieren

**Akzeptanzkriterium:** Alle Werte gemessen oder aus Datenblatt, mit Quelle in JOURNAL.md. `# ESTIMATED`-Kommentare aus Code entfernt.

---

### Meilenstein 2.1 — Entwicklungsumgebung aufsetzen

- [ ] PlatformIO installieren (VS Code Extension oder CLI)
- [ ] `firmware/esp32/` öffnen, `platformio.ini` prüfen: Board = `esp32dev`, Framework = `arduino`
- [ ] Compile-Test: `pio run` ohne Fehler
- [ ] Blink-Sketch auf ESP32 flashen (`pio run --target upload`) — LED blinkt

**Akzeptanzkriterium:** LED blinkt. Serial Monitor zeigt "ESP32 ready".

---

### Meilenstein 2.2 — Motor-Ansteuerung (TB6612FNG)

- [ ] Pin-Belegung in `main.cpp` verifizieren gegen `docs/hardware_setup.md`
- [ ] Motor links vorwärts bei PWM 50%: dreht sich
- [ ] Motor links rückwärts bei PWM 50%: dreht sich in andere Richtung
- [ ] Motor rechts: gleiches Muster
- [ ] `MOTOR` Serial-Befehl testen: `MOTOR 50 50` → beide Motoren drehen, `MOTOR 0 0` → Stop
- [ ] Freilauf bei `MOTOR 0 0` vs. aktives Bremsen: Unterschied dokumentieren

- [ ] **📹 Erster Motor-Dreh aufnehmen:** beide Motoren, beide Richtungen — kurzes Video → `docs/media/phase2/`

**Akzeptanzkriterium:** Serial-Kommando `MOTOR 80 80` lässt Roboter geradeaus fahren. `MOTOR 0 0` stoppt zuverlässig. Kein Überhitzen nach 30s Dauerbetrieb.

---

### Meilenstein 2.3 — Encoder (Interrupt-basiert)

> ⚠️ **Erkenntnis — vor Implementierung verifizieren:** Einfache Hall-Sensoren haben oft nur einen Kanal → können keine Fahrtrichtung erkennen. Quadratur-Encoder (2 Kanäle, 90° versetzt) können es. Datenblatt des bestellten Encoders prüfen bevor Code geschrieben wird. Falls Single-Channel: Richtung nur aus bekanntem Motorbefehl ableiten, nicht aus Encoder-Signal.

- [ ] **Zuerst:** Encoder-Datenblatt prüfen — Single-Channel oder Quadratur?
- [ ] Interrupt-Pins definieren (bei Quadratur: 2 Pins pro Encoder)
- [ ] `attachInterrupt()` für beide Encoder
- [ ] RPM-Berechnung: Ticks pro Zeitfenster (100ms) → RPM
- [ ] Richtungserkennung implementieren (je nach Encoder-Typ: aus Signal oder aus Motorbefehl)
- [ ] Serial-Output: `READ` Befehl gibt aktuelle RPM zurück
- [ ] Plausibilitätstest: Motor bei 50% PWM → gemessene RPM gegen Datenblatt vergleichen (±20%)

**Akzeptanzkriterium:** `READ` gibt plausible RPM-Werte. Richtungslogik dokumentiert und getestet (Vorwärts = positiv, Rückwärts = negativ). Encoder-Typ in JOURNAL.md vermerkt.

---

### Meilenstein 2.4 — MPU6050 (IMU via I2C)

- [ ] I2C-Adresse verifizieren: Standard 0x68, bei AD0=HIGH → 0x69
- [ ] Bibliothek einbinden (Wire.h + MPU6050-Lib)
- [ ] Rohdaten auslesen: Accelerometer X/Y/Z, Gyroscope Z
- [ ] Einheiten-Umrechnung: Raw → m/s² und rad/s
- [ ] Kalibrierung im Stand: 100 Messungen mitteln → Bias bestimmen und in Firmware kompensieren
- [ ] Plausibilitätstest: `az ≈ 9.81 m/s²` im Stand, `gz ≈ 0 rad/s` im Stand

**Akzeptanzkriterium:** `READ` gibt plausible IMU-Werte. `az` zwischen 9.5 und 10.1 m/s² im Stand. Bei Drehung um Z-Achse: `gz` ≠ 0 und Vorzeichen stimmt mit Drehrichtung überein.

---

### Meilenstein 2.5 — INA219 (Strom & Spannung via I2C)

- [ ] I2C-Adresse verifizieren (Standard 0x40)
- [ ] Bibliothek einbinden
- [ ] Busspannung und Shunt-Spannung auslesen
- [ ] Stromberechnung: I = V_shunt / R_shunt
- [ ] Plausibilitätstest: Leerlauf ≈ 0.1–0.3A, Last (Motor unter Kraft) > 0.5A

**Akzeptanzkriterium:** `READ` gibt Strom und Spannung zurück. Werte steigen bei Motorlast messbar an.

---

### Meilenstein 2.6 — Serial CSV Output & PC-Steuerung

- [ ] Format exakt: `timestamp,left_rpm,right_rpm,ax,ay,gz,current,voltage`
- [ ] Ausgabe-Rate: 100ms Intervall (10Hz)
- [ ] Kein Jitter über 5ms (Serial-Buffer sauber geleert)
- [ ] Python-Skript `scripts/read_serial.py`: COM-Port öffnen, CSV live einlesen, in Datei schreiben
- [ ] Live-Plot mit matplotlib: RPM links und rechts über Zeit
- [ ] **PC-seitiger Motor-Command-Sender:** `scripts/send_command.py` schreibt `MOTOR <left> <right>\n` auf seriellen Port — Grundlage für `run_maneuver.py` in Phase 3 (M3.1)
- [ ] Integrierter Test: `send_command.py MOTOR 50 50` → `read_serial.py` zeigt steigende RPM in CSV

**Akzeptanzkriterium:** `read_serial.py` läuft 60s durch, schreibt ≥ 580 Zeilen CSV (10Hz × 60s = 600, ±3%). Kein Zeilenbruch mitten in einer Zeile. Live-Plot zeigt RPM-Änderungen bei Motorbefehl in <200ms. `send_command.py` sendet Befehl und Hardware reagiert messbar.

---

### Meilenstein 2.7 — Sensor-Fusion: Encoder + IMU → Odometrie

> ⚠️ **Erkenntnis — vor Phase 3 verifizieren:** Encoder-Odometrie allein driftet (Schlupf, Bodenunebenheiten). IMU-Integration allein akkumuliert Fehler quadratisch (Doppelintegration der Beschleunigung). Kombination beider ist deutlich stabiler. Für kurze Manöver (1–3m) ist Encoder + Gyro-Fusion realistisch auf ±3–5cm genau. **Vor Phase 3 Drift quantifizieren:** 5 Testläufe à 2m Geradeausfahrt — wie weit weicht die Odometrie von der gemessenen Endposition ab?

- [ ] **Alpha-Wert für Komplementärfilter bestimmen:** empirisch testen mit α ∈ {0.95, 0.97, 0.99} → Variante mit niedrigstem Drift in 5 Läufen übernehmen, Wert und Begründung in JOURNAL.md
- [ ] Komplementärfilter implementieren: `heading = α × (heading + gyro_z × dt) + (1-α) × encoder_heading`
- [ ] Odometrie-Klasse in Python: `update(left_ticks, right_ticks, gyro_z, dt)` → `(x, y, theta)`
- [ ] Drift-Test: 5 × 2m Geradeausfahrt, Endposition manuell messen (Maßband), Odometrie-Fehler protokollieren
- [ ] Akzeptanzgrenze definieren: falls Drift > 8cm auf 2m → Filter-Parameter anpassen
- [ ] Ergebnis in JOURNAL.md: Drift-Messung mit Zahlenwerten, ob Sensor-Fusion ausreicht oder externe Messmethode nötig

**Akzeptanzkriterium:** Odometrie-Fehler auf 2m Geradeausfahrt < 5cm (Mittelwert über 5 Läufe). Heading-Fehler < 3°. Alpha-Wert begründet in JOURNAL.md. Ergebnis verifiziert und dokumentiert.

---

### Meilenstein 2.8 — Reset & Fehlerbehandlung

- [ ] `RESET` Befehl: Encoder-Ticks auf 0, Motoren stop
- [ ] Watchdog: Kein Serial-Befehl für >2s → Motoren automatisch stoppen
- [ ] Overflow-Schutz: Encoder-Tick-Counter korrekt bei Overflow (uint32 wrap-around)
- [ ] I2C-Fehlerbehandlung: Sensor nicht verbunden → Fehlermeldung im Serial, kein Crash

**Akzeptanzkriterium:** `RESET` bringt System in definierten Startzustand. Watchdog-Test: Befehl senden, dann 3s warten → Motoren stoppen. I2C-Sensor abziehen → kein Absturz.

---

### Phase 2 — Definition of Done

Alle 9 Meilensteine abgehakt. `read_serial.py` läuft 5 Minuten ohne Fehler durch. Alle Serial-Befehle (`MOTOR`, `READ`, `RESET`) getestet. `send_command.py` sendet Motorbefehl, Hardware reagiert. Sensor-Fusion-Drift auf 2m < 5cm verifiziert. Alle echten RobotConfig-Werte eingetragen. `run_maneuver.py` (M3.1-Voraussetzung) einmalig manuell getestet.

---

## Phase 3 — Datenerfassung & Kalibrierung

**Ziel:** Sim-Parameter so kalibrieren, dass Simulations-Trajektorie ≤ 5cm Abweichung von echter Fahrt über 2m hat.

**Abhängigkeit:** Phase 2 vollständig abgeschlossen.

---

### Meilenstein 3.1 — Standardisierte Testmanöver definieren

Drei Manöver werden für alle Kalibrierungsläufe verwendet:

| Manöver | Beschreibung | Erwartetes Ergebnis |
|---------|-------------|---------------------|
| **M1 Geradeaus** | 50% PWM, 3s vorwärts | Endposition messen, Distanz aufzeichnen |
| **M2 Linkskurve** | Links 30%, Rechts 70%, 2s | Drehwinkel aufzeichnen (nicht vorhersagbar ohne echte Hardware-Werte) |
| **M3 Rechtskurve** | Links 70%, Rechts 30%, 2s | Drehwinkel aufzeichnen (symmetrisch zu M2 erwartet, aber verifizieren) |

- [ ] Manöver in `scripts/run_maneuver.py` implementieren (Parameter: Manöver-ID, PWM-Werte, Dauer)
- [ ] Gleiches Skript für Sim und Real verwendbar (Parameter `--mode sim|real`)
- [ ] Start- und Endposition automatisch aufzeichnen

**Akzeptanzkriterium:** `run_maneuver.py --mode sim M1` läuft durch und schreibt CSV. `run_maneuver.py --mode real M1` sendet `MOTOR`-Befehl und liest Sensordaten zurück. Beide CSVs haben identische Spalten-Header.

---

### Meilenstein 3.2 — Echte Fahrten aufzeichnen

- [ ] Physische Startmarkierung auf Boden (Klebeband)
- [ ] **📹 Video: mindestens einen kompletten Testlauf pro Manöver filmen** — Rohdaten, kein Schnitt, zeigt auch wenn er schief fährt → `docs/media/phase3/`
- [ ] **📸 Maßband-Messung der Endposition** — Foto als Beweis → `docs/media/phase3/`
- [ ] Pro Manöver: 5 Wiederholungen aufzeichnen → Mittelwert und Standardabweichung berechnen
- [ ] CSV pro Manöver: `data/real_M1_001.csv`, `data/real_M1_002.csv`, etc.
- [ ] Ausreißer-Erkennung: Läufe mit > 2σ Abweichung verwerfen und wiederholen

**Akzeptanzkriterium:** Mindestens 4 valide Läufe pro Manöver. Standardabweichung der Endposition < 2cm (zeigt reproduzierbare Hardware).

---

### Meilenstein 3.3 — Sim vs. Real Vergleich (Baseline)

- [ ] **Vor Vergleich:** CSV-Spalten-Schema Sim vs. Real abgleichen — identische Header, gleiche Einheiten, gleiche Spaltenreihenfolge. Abweichungen jetzt korrigieren, nicht erst wenn der Vergleich scheitert
- [ ] Gleiche Manöver in Simulation mit aktuellen RobotConfig-Werten
- [ ] Trajektorien-Vergleich plotten: Sim (blau) vs. Real (rot), beide im gleichen Plot
- [ ] Metriken berechnen:
  - Positions-RMSE am Endpunkt
  - Heading-Fehler am Endpunkt (Grad)
  - Integral der Trajektorienabweichung (Area between curves)
- [ ] Baseline-Bericht in `analysis/baseline_comparison.md` dokumentieren

**Akzeptanzkriterium:** Baseline-Fehler ist bekannt und quantifiziert. Typisch erwartet: 10–30cm Abweichung ohne Kalibrierung.

---

### Meilenstein 3.4 — Kalibrierungsparameter bestimmen

Zu kalibrierende Parameter (in `CalibrationManager`):

| Parameter | Beschreibung | Startwert | Bounds |
|-----------|-------------|-----------|--------|
| `motor_speed_scale` | Globaler Motor-Skalierungsfaktor | 1.0 | 0.5 – 2.0 |
| `encoder_scale_left` | Linker Encoder-Korrekturfaktor | 1.0 | 0.8 – 1.2 |
| `encoder_scale_right` | Rechter Encoder-Korrekturfaktor | 1.0 | 0.8 – 1.2 |
| `wheel_radius` | Effektiver Rad-Radius | gemessen | ±20% |
| `wheel_separation` | Effektiver Rad-Abstand | gemessen | ±20% |

- [ ] `compute_calibration()` vollständig implementieren: Nelder-Mead auf Positions-RMSE über alle 3 Manöver — **ersetzt den Least-Squares-Prototyp aus M1.5.** Interface-Entscheidung aus M1.5 beibehalten, Innenleben austauschen
- [ ] Gewichtete Zielfunktion: `0.6 × Positions-RMSE + 0.4 × Heading-RMSE`
- [ ] Kalibrierung auf Manöver M1+M2 trainieren, M3 als Validierung

**Akzeptanzkriterium:** Kalibrierung konvergiert (< 1% Verbesserung in 50 Iterationen). Validierungs-RMSE auf M3 < 5cm.

---

### Meilenstein 3.5 — Kalibrierung validieren & dokumentieren

- [ ] **Split-Screen vorbereiten:** Sim-Video (Phase 1, M1.3) + echte Fahrt (Phase 3, M3.2) nebeneinander — gleiche Parameter, visueller Vorher/Nachher-Vergleich → `docs/media/phase3/`
- [ ] Mit kalibrierten Parametern: neuen Vergleichsplot erstellen (Sim vs. Real, nach Kalibrierung)
- [ ] Metriken vor/nach Kalibrierung tabellarisch darstellen
- [ ] Kalibrierparameter in `data/calibration_final.json` speichern
- [ ] In JOURNAL.md: Was hat sich verändert? Welcher Parameter hatte den größten Einfluss?

**Akzeptanzkriterium:** Positions-RMSE ≤ 5cm auf allen 3 Manövern. Heading-Fehler ≤ 5°. Kalibrierdatei existiert und wird von `CalibrationManager.load()` korrekt geladen.

---

### Phase 3 — Definition of Done

Alle 5 Meilensteine abgehakt. `data/calibration_final.json` vorhanden. Sim ≈ Real auf allen Testmanövern innerhalb der definierten Toleranzen.

---

## Phase 4 — Evolutionäre Optimierung

**Ziel:** 10.000 virtuelle Fahrten optimieren PWM-Parameter für maximale Effizienz und Pfadtreue.

**Abhängigkeit:** Phase 3 vollständig abgeschlossen, `calibration_final.json` vorhanden.

---

### Meilenstein 4.1 — Optimierungsziel & Zielfunktion definieren

**Konkretes Ziel:** Roboter soll Manöver M1 (2m Geradeausfahrt) so ausführen, dass Abweichung vom Soll-Pfad minimal und Energieverbrauch niedrig ist. Das sind die Parameter die optimiert werden — nicht allgemeine Fahrtüchtigkeit.

Zu optimierende Parameter:

| Parameter | Beschreibung | Bounds |
|-----------|-------------|--------|
| `left_pwm_gain` | Skalierungsfaktor linkes PWM-Signal | 0.5 – 2.0 |
| `right_pwm_gain` | Skalierungsfaktor rechtes PWM-Signal | 0.5 – 2.0 |
| `acceleration_ramp` | Anstiegsrate PWM pro Schritt | 0.1 – 5.0 |

Fitness-Funktion (minimieren) — Ziel: 2m Geradeausfahrt, Heading-Abweichung < 2°:

```
fitness = 0.5 × laterale Abweichung vom Sollpfad (RMSE)
        + 0.3 × Heading-Fehler am Endpunkt
        + 0.2 × Energieverbrauch (∫ current × dt)
```

- [ ] Referenzpfad definieren: gerade Linie von (0,0) nach (2,0)
- [ ] **Default-Fitness messen und als Baseline dokumentieren:** `run_episode(default_params)` 5× laufen lassen, Fitness-Mittelwert in `data/baseline_fitness.json` und JOURNAL.md festhalten — ohne diese Zahl ist "≥10% Verbesserung" in M4.3 nicht überprüfbar
- [ ] **Sim-Episode-Wrapper schreiben:** `run_episode(params) → float` Funktion die eine `SimulationEnvironment` startet, das Manöver ausführt, Fitness berechnet und die Umgebung sauber schließt — das Bindeglied zwischen Optimizer und Simulation existiert aktuell nicht
- [ ] **`bounds` in Nelder-Mead tatsächlich übergeben:** `optimize_nelder_mead()` akzeptiert `bounds` als Parameter aber ignoriert sie — scipy `minimize` mit `bounds=bounds` aufrufen
- [ ] **`record_iteration()` in alle `optimize_*` Methoden einbauen** damit `get_history()` nicht immer `[]` zurückgibt
- [ ] `scripts/run_optimization.py` schreiben: lädt `calibration_final.json`, startet Differential Evolution
- [ ] Fitness-Funktion als separate Funktion `compute_fitness(params)` implementieren
- [ ] Logging: jede Iteration schreibt `iteration, left_pwm_gain, right_pwm_gain, acceleration_ramp, fitness` in `data/opt_log.csv`

**Akzeptanzkriterium:** `run_optimization.py` startet ohne Fehler. Erste 10 Iterationen laufen durch, Fitness fällt oder bleibt gleich.

---

### Meilenstein 4.2 — Laufzeit-Evaluation & Infrastruktur

> ⚠️ **Erkenntnis — vor dem großen Run evaluieren:** 10.000 Evaluierungen könnten je nach CPU 10 Minuten oder 10 Stunden dauern. Lokaler Laptop ist möglicherweise zu langsam. Option: Cloud-Instanz für 1–2€/h anmieten (Hetzner CX21, AWS t3.medium, Google Cloud e2-standard-2). Vorher mit 10 Testläufen Echtzeit messen und hochrechnen.

- [ ] **Benchmark:** 10 Evaluierungen lokal laufen lassen, Echtzeit messen → auf 10.000 hochrechnen
- [ ] Entscheidung treffen: lokal oder Cloud?
  - Lokal < 2h → lokal starten
  - Lokal > 2h → Cloud-Instanz (Hetzner/AWS/GCP) für den Run anmieten, Kosten schätzen
- [ ] Headless-Modus (`use_gui=False`) sicherstellen — GUI kostet ~5× mehr Rechenzeit
- [ ] Differential Evolution mit `population_size=50`, `maxiter=200` → ~10.000 Evaluierungen
- [ ] Checkpoint alle 100 Iterationen: beste Parameter in `data/opt_checkpoint.json` speichern
- [ ] Abbruchkriterium: < 0.5% Verbesserung über 50 Generationen

**Akzeptanzkriterium:** Benchmark-Laufzeit dokumentiert, Infrastrukturentscheidung getroffen. Optimierung läuft durch bis Abbruchkriterium. `opt_log.csv` enthält ≥ 9.000 Zeilen.

---

### Meilenstein 4.3 — Ergebnisse analysieren

- [ ] **Evolution-Replay aufnehmen:** beste Individuen pro Generation als MP4 — sieht man wie der Roboter besser wird → `docs/media/phase4/`
- [ ] **Fitness-Kurve animiert exportieren:** matplotlib `FuncAnimation` → GIF oder MP4, Kurve wächst von links nach rechts → `docs/media/phase4/`
- [ ] Konvergenzkurve plotten: Fitness über Iterationen
- [ ] Beste Parameter aus `opt_log.csv` extrahieren
- [ ] Vergleich: Default-Parameter vs. optimierte Parameter — Fitness-Verbesserung in %
- [ ] Sensitivitätsanalyse: Welcher Parameter hat den größten Einfluss? (Einen Parameter variieren, andere fixieren)
- [ ] Ergebnisbericht in `analysis/optimization_results.md`

**Akzeptanzkriterium:** Optimierte Parameter zeigen ≥ 10% Fitness-Verbesserung gegenüber Default. Konvergenzkurve flacht am Ende ab (zeigt echte Konvergenz, kein vorzeitiger Abbruch).

---

### Meilenstein 4.4 — Transfer auf Hardware & Validierung

- [ ] Optimierte Parameter in Firmware `main.cpp` eintragen (PWM-Gain als Konstanten)
- [ ] **Manöver M1 auf echter Hardware ausführen** (optimierte Parameter) — das ist das primäre Optimierungsziel
- [ ] **Manöver M2 und M3 als Regressions-Check:** optimierte Parameter dürfen diese Manöver nicht verschlechtern (Optimierung lief nur auf M1)
- [ ] Vergleich: Hardware mit Default-Parametern vs. optimierten Parametern
- [ ] Metriken: Positions-RMSE, Heading-Fehler, Energieverbrauch (INA219)
- [ ] **📹 Side-by-Side-Video:** Default-Parameter vs. optimierte Parameter auf echter Hardware — gleiche Kamera-Position, gleicher Boden → `docs/media/phase4/`
- [ ] **📹 Finaler "bester Lauf":** sauber gefilmt, kein Terminal sichtbar, gutes Licht → `docs/media/phase4/showcase_final.mp4`
- [ ] Falls Verschlechterung auf Hardware: Kalibrierung in Phase 3 wiederholen

- [ ] **[Optional] Canva-Präsentation für Firmen/Portfolio erstellen** — 1-Pager + 5-Slide-Deck, Vorlage und Kern-Botschaft in `MEDIA.md` → via ChatGPT @Canva

**Akzeptanzkriterium:** Hardware mit optimierten Parametern zeigt ≥ 5% Verbesserung bei Positions-RMSE gegenüber Default-Parametern. Kein Stabilitätsverlust (kein Oszillieren, kein Aufschaukeln).

---

### Phase 4 — Definition of Done

Alle 4 Meilensteine abgehakt. Optimierte Parameter auf Hardware validiert. `analysis/optimization_results.md` dokumentiert Ergebnisse. Projekt abgeschlossen — nach 06 Archiv/ verschieben auf Maxis Anweisung.

---

## Übergreifende Regeln

- Nach jedem abgehakten Meilenstein: JOURNAL.md und SYNC.md aktualisieren
- Kein neuer Meilenstein ohne Definition of Done des vorherigen
- Alle Messwerte mit Quelle dokumentieren (gemessen / Datenblatt / geschätzt)
- Platzhalter-Werte in Code sind verboten — lieber TODO-Kommentar als falsche Zahl
