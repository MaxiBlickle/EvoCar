# Canva 1-Pager – Schritt-für-Schritt

## Schritt 1: Template auswählen
1. canva.com öffnen → "Design erstellen" → "A4-Dokument"
2. Links "Templates" → Suchfeld: **"dark tech resume"** oder **"dark project proposal"**
3. Template wählen das dunkel ist, eine Spalte, keine Tabellen

## Schritt 2: Exakt diesen Inhalt einfügen

**Großer Titel (oben):**
```
EvoCar
```

**Subtitle direkt darunter:**
```
Sim-to-Real Differential Drive Robot
```

**Beschreibungstext:**
```
Built a 2-wheel differential drive robot from scratch — simulated in PyBullet,
calibrated against real sensor data, and PWM parameters optimized with
Differential Evolution across 10,000 virtual runs.
```

**3 Zahlen nebeneinander (Herzstück der Seite):**
```
3.2 cm          23 %             10,000
Position RMSE   Fitness          Virtual runs
after calib.    improvement
```

**Linke Spalte – Überschrift: "Hardware"**
```
ESP32 Microcontroller
TB6612FNG Motor Driver
MPU6050 IMU (Gyro + Accel)
INA219 Current Sensor
Quadrature Encoder
2× DC Motor
```

**Rechte Spalte – Überschrift: "Software"**
```
Python + PyBullet
PlatformIO / Arduino (ESP32)
scipy · Differential Evolution
Sensor Fusion · Complementary Filter
matplotlib + pandas
```

**Kleiner Textblock unten:**
```
Real drive → Serial CSV → Calibrate simulation → 10,000 virtual runs →
Optimized parameters → Transfer back to hardware.
```

**Footer (ganz unten, klein):**
```
Maximilian Blickle · Electrical Engineering · Hochschule München · 2026
```

## Schritt 3: Alles rauslöschen was nicht oben steht
- Keine Telefonnummer
- Keine Adresse
- Kein "Client", kein "Invoice", kein "Team"
- Keine Platzhalter wie "Lorem ipsum" oder "Your text here"

## Schritt 4: Exportieren
Oben rechts → "Teilen" → "Herunterladen" → **PDF (Druckqualität)** → A4
