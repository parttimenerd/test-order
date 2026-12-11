---
theme: seriph
title: "Wir führen die falschen Tests zuerst aus"
info: |
  test-order — 60-Minuten-Konferenzvortrag.
  Lokale, konfigurationsfreie Testpriorisierung für Maven und Gradle.
class: text-center
highlighter: shiki
lineNumbers: false
drawings:
  persist: false
transition: none
mdc: true
fonts:
  sans: 'Merriweather'
  serif: 'DM Serif Display'
  mono: 'JetBrains Mono'
layout: cover
---


<!-- ═══ TITELFOLIE ═══════════════════════════════════════════════════════════════ -->

<div class="absolute inset-0 z-0" style="background: blue" />


<LightModeToggle />

<div class="relative z-10">

# Wir führen die falschen Tests
# zuerst aus


<div class="pt-6 text-base opacity-100">
  Johannes Bechberger · @parttimenerd · SAP SE
</div>

</div>

<!--
- Lochkarten in Bletchley Park — das ursprüngliche „Sortieren nach Relevanz"-Problem
- ERÖFFNUNGSSATZ (gesprochen): „Regressionstest ist eine wichtige, aber teure Aufgabe im Software-Engineering." — Legunsen et al., FSE 2016. Pause. „Und trotzdem führen wir Tests noch immer in alphabetischer Reihenfolge aus."
-->

---
layout: default
title: "D0 — CI-Baseline-Demo"
class: slide-base
---

<DemoCard id="D0" title="Tests ausführen kostet Zeit">



```bash
cd third-party/commons-collections
./make-change-commons.sh # remove one line from remove()
mvn test
```

</DemoCard>

<!--
DEMO D0 — CI-Baseline, OHNE test-order. prepare-demo.sh stellt sicher, dass .mvn/extensions.xml fehlt.

Worauf achten: EnumerationIteratorTest schlägt fehl — aber läuft alphabetisch, an Position 237 von 321.
Das heißt: 236 Tests laufen zuerst, und verschwenden Zeit.

VORBEREITUNG (vor dem Auftritt — prepare-demo.sh ausführen):
- Quellcode ist sauber — make-change-commons.sh spielt den Patch live auf der Bühne ein
- KEIN test-order in .mvn/extensions.xml — setup-test-order.sh fügt es live in D1 hinzu

SCHRITTE:
1. cd third-party/commons-collections
2. ./make-change-commons.sh  — Patch einspielen
3. mvn test  — scrollen lassen, NICHT abbrechen

KOMMENTAR während des Laufs:
- „Das ist Apache Commons Collections. Ein echtes Open-Source-Projekt. 321 Tests."
- „Ich habe eine Zeile aus EnumerationIterator.remove() entfernt — ein `last = null`-Reset."
- „Alphabetische Reihenfolge. A… B… C… E… wir sind bei Test 80 von 321… noch am Laufen…"
- Weiter kommentieren, während es an 150, 200, 237 vorbeikrabbelt
- Wenn EnumerationIteratorTest endlich fehlschlägt: „Da ist es. Position 237. Wir haben 236 Tests vorher ausgeführt."
- „Jeder davon war verschwendete Zeit. Der Runner wusste nicht, welcher Test diese Zeile abdeckt."

Nach dem Fehlschlag: 2 Sekunden warten. Dann weiter.

FALLBACK: asciinema play public/demo-d0.cast  (zeigt den vollständigen Lauf bis zu Position 237)
WEITER: „Jetzt geben wir dem Runner diese Karte."
-->

---
layout: center
title: "Forschung: Tests näher am geänderten Code schlagen zuerst fehl"
class: slide-base
---

<div class="absolute inset-0 z-0" />

<QuoteCard
  attr="Memon et al., Taming Google-Scale Continuous Testing, ICSE-SEIP 2017"
  class="relative z-10"
>
  "Very few of our tests ever fail, but those that do are generally <em>'closer'</em> to the code they test."
</QuoteCard>

<img src="/images/google-scale-ct-qr.png" class="absolute bottom-6 right-6 w-24 h-24 z-10" />

<!--
- Das ist ihr exakter Wortlaut. „Näher" = kürzerer Pfad im Abhängigkeitsgraphen.
- Wir operationalisieren „näher" als: deps(test) ∩ changed_classes — Schnittmenge.
- Größere Schnittmenge → Test schlägt bei dieser Änderung eher fehl → höherer Score.
- ÜBERGANG: „was zu einer harten logischen Aussage führt"
-->

---
layout: center
title: "Keine Überschneidung = Kann nicht fehlschlagen"
class: slide-base
---

<div class="absolute inset-0  z-0" />

<div class="relative z-10 flex flex-col items-center">

<div class="big-statement">

Wenn ein Test den <span class="c-green">geänderten Code</span><br/><span class="c-blue">nicht aufgerufen hat</span>,<br/>kann er bei dieser Änderung <span class="c-orange">nicht fehlschlagen</span>.

</div>

</div>

<!--
- „Kann nicht" — nicht „wird wahrscheinlich nicht". Kann nicht. Das Wort betonen.
- „Geänderter Code" = jede Klasse, deren Bytecode sich seit der letzten Kompilierung geändert hat — automatisch erkannt via Opcode-Hash, keine Flags nötig.
- Bei Google-Skala gemessen; wir setzen es lokal mit Bytecode-Instrumentierung um.
- Das ist die Garantie, die affected-test-Selektion verlässlich macht.
- ÜBERGANG: „Es gibt ein Werkzeug, das genau das tut — zero config, lokal, v0.1"
-->

---
layout: center
title: "Konfigurationsfreie lokale Lösung"
class: slide-base
---

<div class="absolute inset-0  z-0" />
<div class="relative z-10 flex flex-col items-center text-center">

<div class="big-statement">

Es gibt eine konfigurationsfreie,<br/>lokale Lösung.

</div>

<v-click/>

<div class="text-5xl font-bold mt-8 text-blue-400 tracking-wide">test-order</div>

</div>

<img src="/images/test-order-qr.png" class="absolute bottom-6 right-6 w-24 h-24 z-10" />

<!--
- Nach „Es gibt eine konfigurationsfreie, lokale Lösung." Pause. 3 Sekunden warten.
- Klick: 'test-order' einblenden. Noch nicht sprechen.
- ÜBERGANG: „Ich zeige euch, was das bedeutet."
-->

---
layout: default
title: "Fehlererkennung — früher vs. später"
class: slide-base
---

<ApfdTimeline />

<div class="mt-3 text-sm text-center opacity-50">Fehler in den ersten 10% der Suite gefunden vs. 80% — dieselben Tests, andere Reihenfolge.</div>

<!--
- X-Achse: Tests in der Reihenfolge ihrer Ausführung. Y-Achse: kumulativ gefundene Fehler.
- Alphabetisch: OrderTest läuft als 8. von 10 — der Fehler ist erst bekannt, wenn 80% der Suite durchgelaufen sind.
- Sortiert: OrderTest läuft zuerst — Fehler an Position 1. APFD springt von ~55% auf ~95%.
- APFD = Fläche unter dieser Kurve, normalisiert. Höher = frühere Erkennung.
- „Das ist der Schmerz. Bei jedem Push, jedes Mal."
-->

---
layout: default
title: "Vergleich der Ansätze"
class: slide-base
---

<LandscapeMap />

<!--
- X-Achse: Zeit bis zum ersten Nutzen — wie lange, bis man sinnvolle Ergebnisse bekommt.
- Y-Achse: Priorisierungsintelligenz — wie gut fehlschlagende Tests zuerst eingereiht werden.
- Random/shuffle: kostenlos, sofort. Beseitigt alphabetische Verzerrung, priorisiert aber nicht.
- Ekstazi/STARTS: bei jedem Lauf erneut instrumentieren oder analysieren. Gute Genauigkeit, kein Stale-Risiko. Trade-off: Overhead bei jedem Lauf.
- test-order: einmal instrumentieren, 13% beim ersten Lauf, danach null Overhead. Index kann veralten — wir erkennen das und degradieren kontrolliert. Anderer Trade-off, nicht besser.
- Coverage-basiert (Skippy, OpenClover): Quellcode-Instrumentierungsoverhead bei jedem Lauf.
- Cloud TIA (Launchable, Develocity): bestes Ergebnis, braucht aber monatelange CI-Historie und ein Cloud-Abo.
- „Wählt den Trade-off, der zu eurem Workflow passt. Wenn Aktualität wichtig ist und Overhead akzeptabel, ist Ekstazi eine gute Wahl. Wenn ihr keinen Overhead bei Sortierläufen wollt und einen nächtlichen Lernlauf akzeptieren könnt, passt test-order."
- ÜBERGANG: „Hier ist der Mechanismus."
-->

---
layout: default
class: slide-base
---

# Einmal lernen. Bei jedem Lauf sortieren.

<div style="max-height: 90%; overflow: hidden; width:120%">
<PipelineDiagram />
</div>

<!--
- Lernlauf: Bytecode-Agent aktiv, jeder Methodeneinstieg aufgezeichnet → index.lz4
- Sortierlauf: Agent aus, Index geladen, git diff verschnitten → sortierte Reihenfolge
- Der Index ist nur eine Datei — in Git committen oder im CI cachen
-->

<!-- ═══ DEMOS ═══════════════════════════════════════════════════════════════════ -->

---
layout: default
title: "D1 — Learn & Order-Demo"
class: slide-base
---

<DemoCard id="D1" title="Gleicher Fehler. Test springt von #237 auf #1.">



```bash
cd third-party/commons-collections
./setup-test-order.sh   # adds .mvn/extensions.xml 
                        # and restores index
./make-change-commons.sh
mvn test-order:show
mvn test
```

</DemoCard>

<!--
Erwähnen, wie einfach test-order ist: nur :affected, :learn, :run-remaining, :show — nichts weiter.

DEMO D1 — dasselbe Projekt, derselbe Fehler, test-order aktiv.

Worauf achten: EnumerationIteratorTest springt in der Rangliste auf #1.
Mit Ctrl+C abbrechen, sobald die erste rote Zeile erscheint — ~10 Sekunden vs. der 5-Minuten-D0-Lauf.

SCHRITTE:
1. cd third-party/commons-collections
2. ./setup-test-order.sh  — fügt test-order zur .mvn/extensions.xml hinzu (zeigt diff), stellt vortrainierten Index wieder her
3. ./make-change-commons.sh  — fehlenden last-null-Patch erneut einspielen
4. mvn test-order:show  — Rangtabelle zeigen; auf Score- und Why-Spalten hinweisen
5. mvn test  — EnumerationIteratorTest läuft zuerst; Ctrl+C nach erster ROTER Zeile

KOMMENTAR zu setup-test-order.sh:
- „Eine Datei. Das ist alles. .mvn/extensions.xml — der Diff ist direkt zu sehen."
- „Und der vortrainierte Index ist bereits vorhanden — wir haben heute Morgen gelernt."

KOMMENTAR zur :show-Ausgabe:
- „Jeder Test hat einen Score. Und jeder Score hat einen Grund — die Why-Spalte."
- „Das ist keine Black Box. Man sieht genau, warum jeder Test priorisiert wurde."
- Auf EnumerationIteratorTest zeigen: „Score durch direkten Aufruf in remove() — genau die Methode, die ich kaputt gemacht habe."

KOMMENTAR während mvn test läuft:
- „Gleicher Fehler. Gleiche 321 Tests. Der einzige Unterschied: test-order weiß, welcher Test diese Methode abdeckt."
- Ctrl+C bei erstem Rot: „Fertig. Das Publikum hat gerade viereinhalb Minuten gespart."
- „Von Position 237 auf Position 1. Das ist der Wert einer abhängigkeitsbasierten Sortierung."

FALLBACK: asciinema play public/demo1.cast
WEITER: während es läuft, erklären, was unter der Haube passiert
-->

---
layout: default
title: "D2 — spring-petclinic Live-Edit"
class: slide-base
---

<DemoCard id="D2" title="Echtes Projekt. Live-Edit. Falscher Test zuerst → richtiger Test zuerst.">



```bash
cd third-party/spring-petclinic
mvn test                    # learn run — records dep map
./petclinic-make-change.sh  # edit VisitController.java
mvn test-order:show
mvn test                    # VisitControllerTests → #1
```

</DemoCard>

<!--
DEMO D2 — spring-petclinic, kalter Index.

VORBEREITUNG (prepare-demo.sh vor dem Auftritt ausführen):
- petclinic-Index FEHLT (oder durch Snapshot ersetzt, damit wir frisch mit dem Live-Lernlauf beginnen)
- VisitController.java sauber — make-change-Skript spielt die Änderung live ein

SCHRITTE:
1. cd third-party/spring-petclinic
2. mvn test  — erster Lauf, Lernmodus. ~5 s. Zeile „[test-order] learn mode" zeigen.
3. ./petclinic-make-change.sh  — bearbeitet Flash-Meldung in processNewVisitForm
4. mvn test-order:show  — Rangtabelle zeigen; auf VisitControllerTests an #1 hinweisen
5. mvn test  — Ctrl+C nach erster ROTER Zeile (~2 s)

KOMMENTAR:
- Nach Lernlauf: „Spring-Boot-Projekt. 15 Tests, 5 Sekunden, Abhängigkeitskarte gespeichert."
- Nach Edit: „Ich habe eine Zeile in VisitController geändert — eine Flash-Meldung."
- Nach show: „VisitControllerTests ist #1. Abhängigkeitsüberschneidung getroffen."
- Nach Rot: „Gleicher Befehl. Keine Konfigurationsänderung. Der richtige Test lief zuerst."

FALLBACK: Screenshot-Paar — mvn test-order:show-Ausgabe + Terminal mit VisitControllerTests rot an #1
WEITER: „Die vollständigen Belege sind im Dashboard."
-->

---
layout: default
title: "Einrichtung — pom.xml"
class: slide-base
---

# Schritt 1: zur `pom.xml` hinzufügen



```xml {all|2-3|4|5|6-10}
<plugin>
  <groupId>me.bechberger</groupId>
  <artifactId>test-order-maven-plugin</artifactId>
  <version>0.1.2</version>
  <extensions>true</extensions>
  <executions><execution>
    <goals>
      <goal>prepare</goal>
    </goals>
  </execution></executions>
</plugin>
```

<!--
Beim Klicken auf den Bildschirm zeigen.

- [alles sichtbar] „Neun Zeilen. Das ist die gesamte Installation."
- [Klick 1] „groupId me.bechberger, artifactId test-order-maven-plugin. Central, kein extra Repository."
- [Klick 2] „<extensions>true</extensions> — das ist die eine Zeile, die die Leute vergessen. Sie registriert das Plugin als Build-Extension, damit es sich vor allen Tests in Surefire einhaken kann. Ohne diese Zeile lädt das Plugin zu spät und tut nichts."
- [Klick 3] „Ein Goal: prepare. Es erkennt automatisch, ob gelernt oder sortiert werden soll — man übergibt nie ein Flag."
- „mvn test funktioniert genau wie vorher. Nichts anderes ändert sich."
- ÜBERGANG: „Bei einem Multi-Modul-Reaktor kommt noch eine Datei dazu."
-->

---
layout: default
title: "Einrichtung — .mvn/extensions.xml"
class: slide-base
---

# Schritt 2: Multi-Modul? `.mvn/extensions.xml` hinzufügen



```xml
<?xml version="1.0" encoding="UTF-8"?>
<extensions>
  <extension>
    <groupId>me.bechberger</groupId>
    <artifactId>test-order-maven-plugin</artifactId>
    <version>0.1.2</version>
  </extension>
</extensions>
```

<div class="mt-5 flex gap-8 text-lg text-slate-400">
  <div>📦 gemeinsamer Index über alle Module</div>
  <div>🔍 <code>test-order:show</code> · <code>test-order:affected</code></div>
</div>

<!--
- „Wurzel eures Reaktors. Gleicher Ordner wie das Parent-Pom."
- „Es macht zwei Dinge."
- „Erstens — gemeinsamer Index. Ohne diese Datei schreibt jedes Modul sein eigenes .test-order/. Ein Test in Modul A, der Code in Modul B aufruft? Der Scorer sieht diese Abhängigkeit nie. Diese Datei legt den Index im Wurzelverzeichnis ab, damit der gesamte Reaktor ein gemeinsames Bild hat."
- „Zweitens — die Befehle. mvn test-order:show, test-order:affected — das sind Reaktor-Level-Goals. Maven muss das Plugin kennen, bevor der Lifecycle aufgelöst wird. Ohne diese Datei schlagen diese Befehle einfach fehl: unbekanntes Goal."
- „Große Multi-Modul-Projekte wie Spring oder Guava haben 50–150 Module. Eine Datei, acht Zeilen, alles funktioniert."
- „Einzelnes Modul? Nicht nötig. Der pom-Eintrag reicht."
- Bonus: `mvn test-order:reactor-order` — schlägt vor, welche Maven-Module zuerst gebaut werden sollen, basierend auf dem Abhängigkeitsindex (höchste Anzahl betroffener Tests zuerst). Nützlich in sehr großen Reaktoren, wo sogar die Modulauflösungszeit eine Rolle spielt.
- ÜBERGANG: „Was passiert also zur Laufzeit?"
-->

---
layout: default
title: "Einrichtung — Ablauf"
class: slide-base
---

# Schritt 3: `mvn test` erkennt automatisch

<div class="mt-4 flex flex-col gap-5 text-xl">

<div class="p-4 rounded-xl  border border-red-500/30 flex items-start gap-4">
  <div class="text-red-800 font-bold text-2xl mt-0.5">①</div>
  <div>
    <div class="text-red-800 font-bold">Kein Index gefunden → Learn-Run</div>
    <div class="text-slate-400 text-base mt-1">Bytecode-Agent aktiv · zeichnet jeden Methodenaufruf auf · schreibt <code>.test-order/</code> · normale Testergebnisse</div>
  </div>
</div>

<div class="p-4 rounded-xl  border border-green-500/30 flex items-start gap-4">
  <div class="text-green-800 font-bold text-2xl mt-0.5">②</div>
  <div>
    <div class="text-green-800 font-bold">Index gefunden → Order-Run</div>
    <div class="text-slate-400 text-base mt-1">Agent aus · Index geladen · mit <code>git diff</code> verschnitten · Tests umsortiert · null Overhead</div>
  </div>
</div>

<div class="mt-1 text-slate-500 text-base"><code>.test-order/</code> committen oder im CI cachen, um den Learn-Run im CI zu überspringen.</div>

</div>

<!--
- „Keine neuen Befehle. Keine Flags. Kein Profilwechsel. Nur mvn test."
- „Beim ersten Mal — kein Index vorhanden — hängt sich der Bytecode-Agent in Surefire ein. Jeder Methodeneinstieg in jeder Klasse wird in einem thread-lokalen Bitset aufgezeichnet, nach dem Testende geleert und in .test-order/ serialisiert. Tests laufen trotzdem, Ergebnisse sind normal. Das kostet ca. 13% Overhead (gemessen an spring-petclinic, MEMBER-Modus — docs/PERFORMANCE_OPTIMIZATIONS.md)."
- „Bei jedem folgenden Lauf — Index liegt auf der Festplatte — der Agent ist nicht eingehängt. Maven lädt den Index, verschneidet ihn mit git diff, bewertet jeden Test und sortiert um. Null Instrumentierung, null Overhead."
- „.test-order/ ins Repo committen oder im CI cachen. Dann zahlt CI nie wieder die 13%."
- „Der Index ist nur Dateien. Er reist mit eurem Branch mit. Jeder im Team bekommt sofort eine sortierte Reihenfolge."
- ÜBERGANG: „Ich zeige es euch auf commons-collections."
-->

---
layout: default
title: "Gradle"
class: slide-base
---

## Gradle? Drei Zeilen.


```groovy
plugins {
    id 'me.bechberger.test-order' version '0.1.2'
}
```


```bash
./gradlew test   # same index format, same dep map
```

<!--
Derselbe Index funktioniert für Maven und Gradle. Man kann einen Index über Build-Tools hinweg teilen.
-->

---
layout: default
title: "Score-Aufschlüsselung"
class: slide-base
---

## Warum hat VisitControllerTests #1 belegt?

<ScoringBreakdown />

<!--
Auf der Folie gezeigt (dominante Signale für VisitControllerTests):
- Abhängigkeitsüberschneidung: VisitController ist direkt in der Abhängigkeitskarte → +2 (normalisiert durch sqrt(depTotal))
- Paket-Nähe: gleiches Paket wie geänderte Klasse → +2
- Änderungskomplexität: 1 geänderte Klasse im Abhängigkeitsset → +1

Nicht gezeigt — alles trägt zu jedem Score bei:
- Fehlerhistorie: EMA-Verfall über letzte Läufe (Test, der vor 3 Läufen fehlschlug, bekommt noch einen verblassenden Bonus)
- Geänderter Test: Testklasse selbst wurde bearbeitet → großer fester Bonus, immer an erster Stelle
- Neuer Test: noch nie ausgeführt → wird bedingungslos auf Position 1 gesetzt
- Geschwindigkeit: schnelle Tests nach oben, langsame Tests nach unten — hält die Feedbackschleife eng
- Namensabgleich: „VisitControllerTests" ↔ „VisitController" — heuristischer Namens-Nähe-Bonus
- Statischer Feld-Overlap: gemeinsame statische Fixture mit geänderter Klasse
- Set-Cover / Kill-Rate: Einzigartiger Coverage-Bonus für Tests, die Bereiche abdecken, die andere nicht abdecken

Gesamt: 5 → VisitControllerTests belegt #1 aller Suite-Klassen.
-->

---
layout: default
title: "test-order:show Ausgabe"
class: slide-base
hide: t
---

## `mvn test-order:show`

```
[test-order] Ranked 15 tests (order mode, since-last-commit)

  #1  VisitControllerTests          score=14  ★ dep-overlap=8  fail=4  new=2
  #2  PetControllerTests            score=9   dep-overlap=6  speed=3
  #3  OwnerControllerTests          score=7   dep-overlap=5  speed=2
  ...
 #15  PetTypeFormatterTests         score=1   speed=1
```

<!--
„Das ist, was euch vor dem Lauf angezeigt wird. Man sieht genau, warum jeder Test dort eingereiht ist."
ÜBERGANG: „Das waren 15 Tests in einem Spielzeugprojekt. Hält das bei einem echten Projekt mit Hunderten von Tests und einem echten Fehler stand?"
-->

<!--
═══ AKT 2: BEWEISEN ═══════════════════════════════════════════════════════
-->

---
layout: default
title: "test-order:show Ausgabe"
class: slide-base
hide: tur
---

## `mvn test-order:show`

```
[test-order] Ranked 15 tests (order mode, since-last-commit)

  #1  VisitControllerTests          score=14  ★ dep-overlap=8  fail=4  new=2
  #2  PetControllerTests            score=9   dep-overlap=6  speed=3
  #3  OwnerControllerTests          score=7   dep-overlap=5  speed=2
  ...
 #15  PetTypeFormatterTests         score=1   speed=1
```

<!--
„Das ist, was euch vor dem Lauf angezeigt wird. Man sieht genau, warum jeder Test dort eingereiht ist."
ÜBERGANG: „Das waren 15 Tests in einem Spielzeugprojekt. Hält das bei einem echten Projekt mit Hunderten von Tests und einem echten Fehler stand?"
-->

<!--
═══ AKT 2: BEWEISEN ═══════════════════════════════════════════════════════
-->

---
layout: default
title: "test-order:show Ausgabe"
class: slide-base
hide: t
---

## `mvn test-order:show`

```
[test-order] Ranked 15 tests (order mode, since-last-commit)

  #1  VisitControllerTests          score=14  ★ dep-overlap=8  fail=4  new=2
  #2  PetControllerTests            score=9   dep-overlap=6  speed=3
  #3  OwnerControllerTests          score=7   dep-overlap=5  speed=2
  ...
 #15  PetTypeFormatterTests         score=1   speed=1
```

<!--
„Das ist, was euch vor dem Lauf angezeigt wird. Man sieht genau, warum jeder Test dort eingereiht ist."
ÜBERGANG: „Das waren 15 Tests in einem Spielzeugprojekt. Hält das bei einem echten Projekt mit Hunderten von Tests und einem echten Fehler stand?"
-->

<!--
═══ AKT 2: BEWEISEN ═══════════════════════════════════════════════════════
-->

---
layout: default
title: "test-order:show Ausgabe"
class: slide-base
hide: true
---

## `mvn test-order:show`

```
[test-order] Ranked 15 tests (order mode, since-last-commit)

  #1  VisitControllerTests          score=14  ★ dep-overlap=8  fail=4  new=2
  #2  PetControllerTests            score=9   dep-overlap=6  speed=3
  #3  OwnerControllerTests          score=7   dep-overlap=5  speed=2
  ...
 #15  PetTypeFormatterTests         score=1   speed=1
```

<!--
„Das ist, was euch vor dem Lauf angezeigt wird. Man sieht genau, warum jeder Test dort eingereiht ist."
ÜBERGANG: „Das waren 15 Tests in einem Spielzeugprojekt. Hält das bei einem echten Projekt mit Hunderten von Tests und einem echten Fehler stand?"
-->

<!--
═══ AKT 2: BEWEISEN ═══════════════════════════════════════════════════════
-->

---
layout: default
class: slide-base
---

## Wann schlägt der erste Test fehl?

<BenchmarkChart />

<!--
- X-Achse: % der vergangenen Suite-Laufzeit, wenn der erste Fehler erscheint (niedriger = besser).
- Roter Balken = alphabetische Reihenfolge. Grüner Balken = test-order.
- Fehlerbalken sind Standardfehler über alle Patches pro Repo.
- ÜBERGANG: „Was kostet das?"
-->

---
layout: default
title: "Overhead"
class: slide-base
---

## Der Preis: ein Learn-Run. Danach null Overhead.

<OverheadChart />

<!--
spring-petclinic, 15 Tests, MEMBER-Modus (Standard). Quelle: docs/PERFORMANCE_OPTIMIZATIONS.md.
„Die Instrumentierung läuft einmal. Bei jedem folgenden Lauf — kein Agent, kein Overhead. Der Index ist nur ein Sort-Key."
„.test-order/ ins Repo committen, und CI zahlt es auch nie."
ÜBERGANG: „Dasselbe Bild über alle Benchmark-Repos — drei Modi, ein Muster"
-->

---
layout: default
title: "Lernoverhead über Repos und Modi"
class: slide-base
hide: true
---

## Dasselbe Bild über alle Benchmark-Repos.

<OverheadChart />

<!--
Das Diagramm zeigt die Wanduhrzeit als Vielfaches der Baseline ohne Plugin (1,0×). Drei Balken pro Repo = drei Instrumentierungsgranularitäten:
- CLASS (blau): zeichnet auf, welche Klassen jeder Test berührt hat — günstigster, gröbster Modus
- METHOD (lila): fügt Methoden-Eingangs-/Ausstiegskanten hinzu — feingranularer, etwas mehr Overhead
- MEMBER* (pink, Standard): fügt Feld-Lese-/Schreibverfolgung hinzu — präzisester, höchster Overhead

Der Overhead gilt nur für den Learn-Run. Jeder folgende Lauf nutzt den gespeicherten Index: kein Agent, keine Instrumentierung, null Overhead.
ÜBERGANG: „Ihr habt das Terminal gesehen. Wie verfolgt man das über die Zeit?"
-->

<!--
═══ AKT 3: DASHBOARD ══════════════════════════════════════════════════════
-->

---
layout: center
title: "Dashboard-Übergang"
---

<div class="big-statement">Schauen wir uns das Dashboard an.</div>

<!--
Ein Satz. Atemzug. Das Publikum vom Terminal zum Browser überleiten.
-->

---
layout: default
title: "D4 — Dashboard Live-Demo"
class: slide-base
---

<DemoCard id="D4" title="test-order:dashboard">



```bash
cd third-party/spring-petclinic
mvn test-order:dashboard
open target/test-order-dashboard/index.html
```

</DemoCard>

<!--
DEMO D4 — spring-petclinic, Index warm von D2 mit mehreren aufgezeichneten Läufen.

TABS ZEIGEN (live, ~5 min):
1. Tests-Tab: VisitControllerTests an #1, Score-Balken, „Why"-Aufschlüsselung, Sparkline-Historie
2. Analytics-Tab: APFD-Trend über D2-Läufe, Rang-Heatmap
3. Weights-Tab: „dep overlap"-Schieberegler ziehen → VisitControllerTests bewegt sich in Echtzeit

ERWÄHNEN, ABER NICHT VORFÜHREN:
- ML-Health-Tab, Mutations-Tab (PIT kill-rate), Static-Analysis-Tab
- „Drei weitere Tabs, die wir heute nicht durchgehen."

KOMMENTAR:
- „VisitControllerTests kennt ihr — das ist der Test, den wir gerade in D1 rot gesehen haben."
- „Tests-Tab: Rang, Score, Abhängigkeits-Overlap-Anzahl, Ausführungshistorie. Belege, keine alphabetische Reihenfolge."
- Zu Weights-Tab: „Man kann die Bewertung für sein Projekt anpassen und den Effekt live sehen."

FALLBACK: Dashboard-Screenshots aus public/images/ (dashboard-tests.png, dashboard-analytics.png, dashboard-weights.png)
-->

---
layout: default
title: "KPI-Leiste erklärt"
class: slide-base
---

## Sechs Zahlen, die die Geschichte erzählen

<div class="grid grid-cols-3 gap-6 mt-6 text-center">
  <div class="p-4 rounded-xl  border border-zinc-700">
    <div class="text-3xl font-bold text-green-400">APFD</div>
    <div class="text-sm opacity-70 mt-2">Durchschnittl. % früh<br/>erkannter Fehler</div>
  </div>
  <div class="p-4 rounded-xl  border border-zinc-700">
    <div class="text-3xl font-bold text-red-400">Failures</div>
    <div class="text-sm opacity-70 mt-2">Tests, die in<br/>letzten Läufen fehlschlugen</div>
  </div>
  <div class="p-4 rounded-xl  border border-zinc-700">
    <div class="text-3xl font-bold text-yellow-400">Pass streak</div>
    <div class="text-sm opacity-70 mt-2">Aufeinanderfolgende grüne<br/>Läufe pro Test</div>
  </div>
  <div class="p-4 rounded-xl border border-zinc-700">
    <div class="text-3xl font-bold text-orange-400">At-risk</div>
    <div class="text-sm opacity-70 mt-2">Tests mit<br/>VERSCHLECHTERNDEM Trend</div>
  </div>
  <div class="p-4 rounded-xl border border-zinc-700">
    <div class="text-3xl font-bold text-blue-400">Time saved</div>
    <div class="text-sm opacity-70 mt-2">Minuten nicht mit<br/>falschen Tests verbracht</div>
  </div>
  <div class="p-4 rounded-xl  border border-zinc-700">
    <div class="text-3xl font-bold text-purple-400">Health A–F</div>
    <div class="text-sm opacity-70 mt-2">Gesamtqualitäts-<br/>bewertung der Suite</div>
  </div>
</div>

---
layout: default
title: "Staleness Flow"
class: slide-base
hide: tru
---

## So bleibt der Index aktuell

<StalenessFlow />

<!--
Drei Mechanismen:
1. Opcode-Hash bei jedem Lauf geprüft — wenn Bytecode geändert, Eintrag invalidieren
2. Dependency-Fingerprint bei Quelländerungen — selektiven Neulernen auslösen
3. Für unbekannte Klassen über-approximieren — aufgeschobenes Sicherheitsnetz
„Man aktualisiert den Index nie manuell."
-->

---
layout: default
title: "Landscape-Map"
class: slide-base
hide: t
---

## Wo test-order einzuordnen ist

<LandscapeMap />

<!--
Andere Trade-offs als Ekstazi/STARTS/Skippy/Cloud TIA.
Keine anderen Tools schlecht machen — nur zeigen, wo test-order im Spektrum steht.
-->

---
layout: default
title: "Landscape-Map"
class: slide-base
hide: true
---

## Wo test-order einzuordnen ist

<LandscapeMap />

<!--
Andere Trade-offs als Ekstazi/STARTS/Skippy/Cloud TIA.
Keine anderen Tools schlecht machen — nur zeigen, wo test-order im Spektrum steht.
-->

---
layout: default
title: "Staleness Flow"
class: slide-base
hide: true
---

## So bleibt der Index aktuell

<StalenessFlow />

<!--
Drei Mechanismen:
1. Opcode-Hash bei jedem Lauf geprüft — wenn Bytecode geändert, Eintrag invalidieren
2. Dependency-Fingerprint bei Quelländerungen — selektiven Neulernen auslösen
3. Für unbekannte Klassen über-approximieren — aufgeschobenes Sicherheitsnetz
„Man aktualisiert den Index nie manuell."
-->

---
layout: default
title: "CI-Konfigurationsbeispiel"
class: slide-base ci-config
---

## GitHub Actions — Drop-in-Konfiguration (1/2)



```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }        # needed for git diff

      - name: Restore test-order index
        uses: actions/cache@v4
        with:
          path: .test-order/
          key: test-order-${{ github.ref }}-${{ github.sha }}
          restore-keys: |
            test-order-refs/heads/main-
            test-order-

      - name: "Learn: full instrumented run"
        if: github.ref == 'refs/heads/main'
        run: mvn test -Dtestorder.mode=learn
```

<!--
- fetch-depth: 0 nötig, damit test-order gegen die Merge-Basis diffenzieren kann
- restore-keys: PRs fallen auf den neuesten main-Cache zurück
- Lernlauf auf main hält den Index nach jedem Merge aktuell
-->

---
layout: default
title: "CI-Konfigurationsbeispiel 2"
class: slide-base ci-config
---

## GitHub Actions — Drop-in-Konfiguration (2/2)



```yaml
      - name: Run affected tests
        if: github.ref != 'refs/heads/main'
        run: |
          mvn test-order:affected test \
            -Dtestorder.changeMode=since-last-commit

      - name: Run remaining tests (if affected passed)
        if: github.ref != 'refs/heads/main'
        run: mvn test-order:run-remaining test

      - name: Save test-order index
        if: github.ref == 'refs/heads/main'
        uses: actions/cache/save@v4
        with:
          path: .test-order/
          key: test-order-${{ github.ref }}-${{ github.sha }}
```

<!--
- affected + run-remaining nur auf PRs; learn + save nur auf main
- run-remaining: vervollständigt die gesamte Suite, nachdem betroffene Tests bestanden haben
-->

---
layout: default
title: "CI Live-Demo"
class: slide-base
---

# Live ansehen

<div class="flex flex-col items-center justify-center h-64 gap-6">
  <a href="https://github.com/parttimenerd/sample-ci-test-order/actions" target="_blank"
     class="text-2xl font-bold text-blue-400 hover:text-blue-300 underline">
    github.com/parttimenerd/sample-ci-test-order
  </a>
  <div class="text-slate-400 text-lg">→ Actions-Tab</div>
  <img src="/images/sample-ci-qr.png"/>
</div>

<!--
- Actions-Tab live öffnen
- Einen grünen PR-Lauf zeigen: der affected-Schritt nimmt nur die geänderten Tests auf
- Einen fehlschlagenden PR-Lauf zeigen: der affected-Schritt schlägt fehl, run-remaining wird ganz übersprungen
-->

---
layout: default
title: "Nur betroffene Tests"
class: slide-base
hide: trru
---

## `mvn test-order:affected test`

<MavenLog>

```
[test-order] change detection: since-last-commit
[test-order] changed class: EnumerationIterator
[test-order] selected 9 tests (316 deferred)

Running EnumerationIteratorTest ...  FAILED
```

</MavenLog>

<!--
v-click verwenden, um „selected 9 tests (316 deferred)" nach der geänderten-Klasse-Zeile zu enthüllen.
„Eine geänderte Klasse. Neun Tests ausgewählt. 316 zurückgestellt."
-->

---
layout: default
title: "Nur betroffene Tests"
class: slide-base
hide: tr
---

## `mvn test-order:affected test`

<MavenLog>

```
[test-order] change detection: since-last-commit
[test-order] changed class: EnumerationIterator
[test-order] selected 9 tests (316 deferred)

Running EnumerationIteratorTest ...  FAILED
```

</MavenLog>

<!--
v-click verwenden, um „selected 9 tests (316 deferred)" nach der geänderten-Klasse-Zeile zu enthüllen.
„Eine geänderte Klasse. Neun Tests ausgewählt. 316 zurückgestellt."
-->

---
layout: default
title: "Nur betroffene Tests"
class: slide-base
hide: true
---

## `mvn test-order:affected test`

<MavenLog>

```
[test-order] change detection: since-last-commit
[test-order] changed class: EnumerationIterator
[test-order] selected 9 tests (316 deferred)

Running EnumerationIteratorTest ...  FAILED
```

</MavenLog>

<!--
v-click verwenden, um „selected 9 tests (316 deferred)" nach der geänderten-Klasse-Zeile zu enthüllen.
„Eine geänderte Klasse. Neun Tests ausgewählt. 316 zurückgestellt."
-->

---
layout: default
title: "Skalierungsergebnisse"
class: slide-base
---

## Großes Multi-Modul-Projekt · 52 Module

<div class="grid grid-cols-2 gap-8 mt-6">
<div class="p-6 rounded-xl border border-red-800/40 text-center">
  <div class="text-4xl font-bold text-red-400">90s</div>
  <div class="mt-2 opacity-70"><code>mvn clean test</code></div>
  <div class="text-sm mt-1 opacity-50">Compile-Kriechen. Null Tests gestartet.</div>
</div>
<div class="p-6 rounded-xl  border border-green-800/40 text-center">
  <div class="text-4xl font-bold text-green-400">55s → ROT</div>
  <div class="mt-2 opacity-70"><code>mvn test-order:affected test</code></div>
  <div class="text-sm mt-1 opacity-50">Richtiger Fehler. Sofort.</div>
</div>
</div>

<div class="pull-quote mt-8">
  80% früheres Signal × 30 Pushes/Tag = eine komplett andere Entwicklungsschleife.
</div>

<!--
Zahlen aus einem echten Lauf auf einem großen internen Projekt (sap-cap-Skala — 52 Module).
Den Projektnamen auf der Bühne nicht nennen.
ÜBERGANG: „Bevor wir unter die Haube schauen — ein kurzer Überblick, was noch im Paket steckt."
-->

<!--
═══ ZWISCHENSPIEL: FEATURE-KATALOG ══════════════════════════════════════════
-->

---
layout: default
title: "Gradle"
class: slide-base
hide: t
---

## Gradle? Drei Zeilen.

```groovy
plugins {
    id 'me.bechberger.test-order' version '0.1.2'
}
```

```bash
./gradlew test   # same index format, same dep map
```

<!--
Derselbe Index funktioniert für Maven und Gradle. Man kann einen Index über Build-Tools hinweg teilen.
-->

---
layout: default
title: "Gradle"
class: slide-base
hide: true
---

## Gradle? Drei Zeilen.

```groovy
plugins {
    id 'me.bechberger.test-order' version '0.1.2'
}
```

```bash
./gradlew test   # same index format, same dep map
```

<!--
Derselbe Index funktioniert für Maven und Gradle. Man kann einen Index über Build-Tools hinweg teilen.
-->

---
layout: default
title: "Annotationen"
class: slide-base
---

## Feingranulare Steuerung



```java
@AlwaysRun          // always ranked #1 regardless of score
class SmokeTest { }

@TestOrder(scoreBonus = 10)
class CriticalPathTest { }

@TestOrder(changeBonus = 5) 
class IntegrationTest { }
```

<!--
IN DAS TERMINAL WECHSELN — @AlwaysRun live auf petclinic vorführen:
  @AlwaysRun zu VisitControllerTests hinzufügen, dann mvn test-order:show ausführen — zusehen, wie es auf #1 springt.
Sagen: „Das zeige ich euch live — 30 Sekunden."
-->

---
layout: default
title: "D2.5 – Annotationen Live"
class: slide-base
hide: t
---

<DemoCard id="D2.5" title="@AlwaysRun live — Ranking-Änderung in Echtzeit">

```bash
cd third-party/spring-petclinic

# Step 1 – see current ranking
mvn test-order:show

# Step 2 – add @AlwaysRun to VisitControllerTests (one line)
# Open VisitControllerTests.java, add @AlwaysRun above the class declaration

# Step 3 – ranking preview instantly updates
mvn test-order:show   # VisitControllerTests → #1
```

</DemoCard>

<!--
ZURÜCK ZU DEN FOLIEN nach dieser Demo.
Der Punkt: Annotationen erfordern kein erneutes Lernen. Das Plugin liest sie zur show-Zeit.
Kurz halten — Schritt 1, Annotation hinzufügen, Schritt 3. Nicht mehr.
-->

---
layout: default
title: "TDD-Durchsetzung"
class: slide-base
---

## `testorder.tdd=true`



```
[test-order] TDD VIOLATION: NewFeatureTest
  → Test passed on first run with no prior failure recorded.
  → Write the failing test BEFORE the implementation.
BUILD FAILURE
```

<v-click>

<div class="pull-quote mt-6">
  Im CI aktivieren. Es erkennt Tests, die nach dem Feature geschrieben wurden, nicht davor.
</div>

</v-click>

<!--
Pause für das Lachen nach „BUILD FAILURE". Wirken lassen.
Dann: „Das ist opt-in. Man muss es nicht verwenden. Aber wenn man TDD-Disziplin im CI wichtig findet, eine Property."
Der v-click enthüllt das Pull-Quote nach dem Code — gibt dem Publikum Zeit, zuerst den Fehler zu lesen.
ZURÜCK ZU DEN FOLIEN.
-->

---
layout: default
title: "Agentischer TDD-Fluss"
class: slide-base
---

## KI-Agenten + CI = TDD-Durchsetzung

<AgenticTddFlow class="mt-6" />

<!--
KI-Agenten schreiben Code schnell. Ohne CI-Durchsetzung überspringen sie den Rot-Grün-Zyklus.
testorder.tdd=true blockiert jeden PR, bei dem ein Test nie fehlgeschlagen ist, bevor er bestanden hat.
Der Agent ist gezwungen, zuerst den fehlschlagenden Test zu schreiben — TDD-Disziplin ohne Ehrensystem.
-->

---
layout: default
title: "Agentische Schleife — Skill"
class: slide-base
---

## Der test-order-Skill — Agenten nutzen ihn nativ

<div class="mt-6 grid grid-cols-2 gap-6">

<div class="p-5 rounded-xl" style="background: rgba(96,165,250,0.08); border: 1px solid rgba(96,165,250,0.25)">
  <div class="text-blue-400 font-bold mb-3 text-lg">Innere Schleife des Agenten</div>
  <ol class="text-sm space-y-2 opacity-85 list-decimal list-inside">
    <li>Eine Codeänderung vornehmen</li>
    <li><code>mvn test-order:affected test</code></li>
    <li>Fehler lesen — Grundursache beheben</li>
    <li>Wiederholen bis grün</li>
    <li>PR öffnen → CI führt vollständige Suite aus</li>
  </ol>
</div>

<div class="p-5 rounded-xl" style="background: rgba(74,222,128,0.08); border: 1px solid rgba(74,222,128,0.25)">
  <div class="text-green-400 font-bold mb-3 text-lg">Warum es Agenten hilft</div>
  <ul class="text-sm space-y-2 opacity-85">
    <li>Nur betroffene Tests → <strong>10× schnelleres Feedback</strong></li>
    <li>JSON-Ausgabe → Fehler leicht parsbar</li>
    <li>Skill-Datei liefert die genauen Befehle</li>
    <li>Keine halluzinierten Flags — Manifest sichert jedes Goal ab</li>
  </ul>
</div>

</div>

<div class="mt-4 text-sm opacity-60 text-center">
  <code>skills/test-order/SKILL.md</code> — ins Projekt legen, Agenten laden es automatisch
</div>

<!--
Die Skill-Datei unter skills/test-order/SKILL.md dokumentiert jedes stabile Goal, JSON-Ausgabe-Flags und das Run:-Fehlerwiederherstellungsmuster.
Claude Code (und jeder andere Agent) erkennt sie automatisch über .claude/-Discovery.
Der Agent muss nie raten — er liest das Manifest, wählt den richtigen Befehl und bekommt strukturierte Ausgabe zurück.
-->

---
layout: default
title: "D6 — Agentische Schleife Live-Demo"
class: slide-base
---

<DemoCard id="D6" title="Claude Code × test-order: Fehler in < 60 s finden">



```bash
cd third-party/spring-petclinic

# Agent already has skills/test-order/SKILL.md loaded.
# Introduce a bug, then hand off to the agent:

claude "There's a regression in VisitController. Find it,
        fix it, and verify with test-order:affected. Use
        the test-order skill."
```

</DemoCard>

<!--
DEMO D6 — agentische Schleife live.

VORBEREITUNG (prepare-demo.sh kümmert sich darum):
  spring-petclinic-Index WARM von D2
  skills/test-order/SKILL.md im Projektwurzelverzeichnis vorhanden
  Fehler vorab eingebaut: petclinic-make-change.sh fügt eine absichtliche Regression ein

SCHRITTE:
1. petclinic-make-change.sh ausführen, um den Fehler einzubauen (oder live: eine Null-Guard in VisitController entfernen)
2. Neues Terminal öffnen, cd zu spring-petclinic
3. Ausführen: claude "There's a regression in VisitController. Find it, fix it, and verify with test-order:affected."
4. Kommentieren, während der Agent läuft:
   - „Er ruft test-order:affected auf — nur die Tests, die möglicherweise von VisitController betroffen sein können"
   - „Er liest die strukturierte Ausgabe, findet den Fehler, bearbeitet die Datei"
   - „Zweiter affected-Lauf — grün. Fertig."
5. Anzahl der ausgewählten Tests vs. volle Suite-Größe zeigen (9 Tests vs. 42)

KOMMENTAR:
- „Die Skill-Datei teilt dem Agenten genau mit, welche Befehle stabil sind. Keine halluzinierten Flags."
- „Affected-Modus gibt dem Agenten eine enge Feedbackschleife — er wartet nicht auf 300 Tests, wenn nur 9 relevant sind."
- „Im CI läuft die vollständige Suite trotzdem. Der Agent muss nur nicht darauf warten."

FALLBACK: asciinema-Aufnahme unter public/demo-d6.cast
DAUER: 45–60 Sekunden Agentenausgabe auf dem Bildschirm anstreben

# Innere Schleife des Agenten (Terminal beobachten):
#  1. mvn test-order:affected test          ← only relevant tests
#  2. reads failure, edits source
#  3. mvn test-order:affected test          ← green
#  4. opens PR summary
-->

---
layout: default
title: "D2.5 – Annotationen Live"
class: slide-base
---

<DemoCard id="D2.5" title="@AlwaysRun live — Ranking-Änderung in Echtzeit">


```bash
cd third-party/spring-petclinic

# Step 1 – see current ranking
mvn test-order:show

# Step 2 – add @AlwaysRun to VisitControllerTests (one line)
# Open VisitControllerTests.java, add @AlwaysRun above the class declaration

# Step 3 – ranking preview instantly updates
mvn test-order:show   # VisitControllerTests → #1
```

</DemoCard>

<!--
ZURÜCK ZU DEN FOLIEN nach dieser Demo.
Der Punkt: Annotationen erfordern kein erneutes Lernen. Das Plugin liest sie zur show-Zeit.
Kurz halten — Schritt 1, Annotation hinzufügen, Schritt 3. Nicht mehr.
-->

---
layout: default
title: "Index-Aktualität und Sicherheitsnetze"
class: slide-base
---

## Der Index veraltet nie

<div class="grid grid-cols-1 gap-4 mt-6 max-w-2xl mx-auto">
  <div class="p-4 rounded-xl border border-zinc-700">
    <strong>Opcode-Hash</strong> — bei jedem Lauf geprüft. Bytecode geändert → Eintrag invalidieren.<br/>
    <span class="text-sm opacity-60">z.B. man bearbeitet <code>CartService.java</code> und kompiliert neu → sein Eintrag wird entfernt, betroffene Tests laufen uncached</span>
  </div>
  <div class="p-4 rounded-xl  border border-zinc-700">
    <strong>Dependency-Fingerprint</strong> — Quelländerung löst selektives Neulernen nur für betroffene Klassen aus.<br/>
    <span class="text-sm opacity-60">z.B. man fügt eine neue Abhängigkeit zur <code>pom.xml</code> hinzu → Plugin wechselt automatisch in den Lernmodus</span>
  </div>
  <div class="p-4 rounded-xl border border-zinc-700">
    <strong>Unbekannte Klassen</strong> — über-approximiert und zurückgestellt, nie stillschweigend übersprungen.<br/>
    <span class="text-sm opacity-60">z.B. eine neue Klasse ohne Abhängigkeitseintrag → alle Tests, die sie möglicherweise berühren könnten, werden einbezogen</span>
  </div>
</div>

<!--
ÜBERGANG: „Jetzt — wie funktioniert das eigentlich?"
-->

<!--
═══ AKT 5: UNTER DER HAUBE ════════════════════════════════════════════════
-->

---
layout: default
title: "Instrumentation Pipeline"
class: slide-base
---

## Ein `invokestatic` pro Methodeneinstieg.

<InstrumentationPipeline />

<!--
Der gesamte Aufzeichnungsmechanismus ist ein einzelner statischer Methodenaufruf, der am Methodeneinstieg eingefügt wird.
Alles andere (thread-lokales Bitset, Batch-Flush, Index-Server) fließt aus diesem einen Hook.
-->

---
layout: default
title: "Instrumentation Modes"
class: slide-base
---

## Drei Modi. Ähnlicher Overhead.

| Modus | Verfolgt | Präzision | Index-Größe |
|-------|----------|-----------|-------------|
| `CLASS` | Welche Klassen geladen werden | Gröbste | Kleinste |
| `METHOD` | Methodenaufrufe | Mittel | Mittel |
| `MEMBER` *(Standard)* | Feld- + Methodenzugriffe | Präziseste | Größte |

<div class="mt-6 text-base opacity-70">
  Alle drei Modi haben ähnlichen Overhead (~11–13%). Der eigentliche Unterschied ist die Präzision.<br/>
  <code>CLASS</code> für große Legacy-Suites verwenden, wo Index-Größe wichtig ist. <code>MEMBER</code> funktioniert überall.
</div>

---
layout: default
title: "ASM-Injektion"
class: slide-base
---

## ASM · eine Handvoll Bytes pro Methode



```java
// Before instrumentation
public void remove() {
    last = null;
    iterator.remove();
}

// After
public void remove() {
    UsageStore.recordMemberUsageIdFast(42);
    last = null;
    iterator.remove();
}
```

<!--
ASM arbeitet auf Bytecode-Ebene — schneller als Javassist, keine Laufzeitabhängigkeit.
Die Integer-ID verweist im Index zurück auf Klasse/Methode.
-->

---
layout: default
title: "Thread-lokales Bitset"
class: slide-base
---

## Zero Contention bis zum Ende der Testmethode



```
Thread 1: test A runs      [bitset: 0b10110100...]
Thread 2: test B runs      [bitset: 0b01001011...]
Thread 3: test C runs      [bitset: 0b11000010...]
                                        ↓
                           batch flush at test end
                                        ↓
                              index server (TCP)
```

<!--
Jeder Test sammelt seine Abhängigkeitstreffer in einem thread-lokalen Bitset.
Keine Synchronisation während des Tests — nur ein Flush pro Testmethode am Ende.
„Null Overhead für den kritischen Pfad."
-->

---
layout: default
title: "TCP-Socket-Batch"
class: slide-base
hide: tr
---

## Binärer Batch über TCP-Socket

<SocketBatchDiagram />

<!--
Index-Server läuft im Build-Tool-Prozess (Maven/Gradle).
Jede geforkte JVM sendet ihr Bitset als Binär-Batch am Ende der Testsitzung.
TCP (kein Unix-Socket) — funktioniert über Fork-Grenzen hinweg.
-->

---
layout: default
title: "TCP-Socket-Batch"
class: slide-base
---

## Binärer Batch über TCP-Socket

<SocketBatchDiagram />

<!--
Index-Server läuft im Build-Tool-Prozess (Maven/Gradle).
Jede geforkte JVM sendet ihr Bitset als Binär-Batch am Ende der Testsitzung.
TCP (kein Unix-Socket) — funktioniert über Fork-Grenzen hinweg.
-->

---
layout: default
title: "Abhängigkeitsgraph-Diagramm"
class: slide-base
---

## Der Index: Test → Klasse → Methodenkanten

<DepGraphDiagram />

<!--
Jeder Testknoten hat eine Menge von Klassen-IDs, die er berührt hat.
Auf METHOD/MEMBER-Ebene gehen die Kanten tiefer — zu einzelnen Methodenaufrufen.
Das macht depOverlapPoints präzise: es zählt exakte Klassen-Level-Überschneidungen mit changed_classes.
-->

---
layout: default
title: "Selektives Lernen"
class: slide-base
hide: tru
---

## BFS-selektives Neulernen · 4-Hop-Limit

<SelectiveLearnDiagram />

<!--
Wenn testorder.learn.selective=true:
BFS expandiert von geänderten Klassen durch den statischen Aufrufgraphen bis zu 4 Hops.
Nur Klassen, die von der Änderung erreichbar sind, werden erneut instrumentiert.
Unveränderte Klassen verwenden ihre bestehenden Abhängigkeitseinträge wieder.
„Man zahlt nur für das, was sich geändert hat."
-->

---
layout: default
title: "Selektives Lernen"
class: slide-base
hide: true
---

## BFS-selektives Neulernen · 4-Hop-Limit

<SelectiveLearnDiagram />

<!--
Wenn testorder.learn.selective=true:
BFS expandiert von geänderten Klassen durch den statischen Aufrufgraphen bis zu 4 Hops.
Nur Klassen, die von der Änderung erreichbar sind, werden erneut instrumentiert.
Unveränderte Klassen verwenden ihre bestehenden Abhängigkeitseinträge wieder.
„Man zahlt nur für das, was sich geändert hat."
-->

---
layout: default
title: "Abhängigkeitsgraph-Diagramm"
class: slide-base
hide: tr
---

## Der Index: Test → Klasse → Methodenkanten

<DepGraphDiagram />

<!--
Jeder Testknoten hat eine Menge von Klassen-IDs, die er berührt hat.
Auf METHOD/MEMBER-Ebene gehen die Kanten tiefer — zu einzelnen Methodenaufrufen.
Das macht depOverlapPoints präzise: es zählt exakte Klassen-Level-Überschneidungen mit changed_classes.
-->

---
layout: center
title: "OD-Tests Einführung"
hide: t
---

<div class="big-statement">
  Es gibt ein zweites Problem<br/>in eurer Test-Suite.
</div>

<!--
Handzeichen #3: „Hat schon jemand einen Test gehabt, der allein besteht, aber in der Suite fehlschlägt — oder umgekehrt?"
Feed: „Einige davon sind reihenfolgenabhängige Tests. Nicht flaky. Nicht kaputt. Nur falsche Reihenfolge."
Alphabetische Sortierung verbirgt sie — sie tauchen nur auf, wenn sich die Reihenfolge ändert.
-->

---
layout: center
title: "OD-Tests Einführung"
hide: true
---

<div class="big-statement">
  Es gibt ein zweites Problem<br/>in eurer Test-Suite.
</div>

<!--
Handzeichen #3: „Hat schon jemand einen Test gehabt, der allein besteht, aber in der Suite fehlschlägt — oder umgekehrt?"
Feed: „Einige davon sind reihenfolgenabhängige Tests. Nicht flaky. Nicht kaputt. Nur falsche Reihenfolge."
Alphabetische Sortierung verbirgt sie — sie tauchen nur auf, wenn sich die Reihenfolge ändert.
-->

---
layout: default
title: "Erkennung reihenfolgenabhängiger Tests"
class: slide-base
hide: t
---

## Reihenfolgenabhängige Tests erkennen

<div class="grid grid-cols-2 gap-12 mt-4 items-start">
<div class="text-center pt-4">

<div class="text-8xl font-black text-red-400/70 leading-none">N!</div>
<div class="text-xl font-bold text-red-300 mt-3">Brute-Force</div>
<div class="text-sm opacity-50 mt-2">N=50 → 3 × 10<sup>64</sup> Läufe</div>

</div>
<div class="text-center">

<div class="text-8xl font-black text-green-400/80 leading-none pt-4">N</div>
<div class="text-xl font-bold text-green-300 mt-3">Tuscan square</div>
<div class="text-sm opacity-50 mt-2">jedes geordnete Paar abgedeckt</div>

<TuscanSquareViz class="mt-4" style="max-height: 180px" />

</div>
</div>

<v-click>

<div class="pull-quote mt-4">
  97,2% Erkennung (Li et al. ISSTA 2023) · Phase 1 findet Opfer · Phase 2 benennt den Verursacher
</div>

</v-click>

<!--
„test-order weiß bereits, welche Paare beobachtet werden müssen — gemeinsamer statischer Zustand, Abhängigkeitsüberschneidung, Ausführungshistorie. Das reduziert die Suche, bevor wir überhaupt anfangen."
„Ein Tuscan square garantiert, dass jedes geordnete Paar (A vor B) genau einmal vorkommt. N Tests → N Läufe."
„Phase 1: jeder Test, der von Bestanden zu Fehlgeschlagen wechselt, ist ein potenzielles Opfer. Phase 2: chirurgische Isolation — T allein ausführen, dann mit jedem Vorgänger. Benennt den Verursacher und schlägt die Lösung vor."
ÜBERGANG: „Also — wo stehen wir jetzt?"
-->

<!--
═══ ABSCHLUSS ══════════════════════════════════════════════════════════════
-->

---
layout: default
title: "Drei Erkenntnisse"
class: slide-base
hide: t
---

## Drei Dinge zum Mitnehmen

<div class="grid grid-cols-1 gap-5 mt-6 max-w-2xl mx-auto">
  <div class="p-5 rounded-xl bg-zinc-800/60 border border-zinc-700 text-lg">
    ① Tests näher an der Änderung schlagen zuerst fehl. Das ist ein Gesetz, keine Heuristik.
  </div>
  <div class="p-5 rounded-xl bg-zinc-800/60 border border-zinc-700 text-lg">
    ② Eine Konfigurationszeile zum Ausprobieren. Alles andere ist automatisch.
  </div>
  <div class="p-5 rounded-xl bg-zinc-800/60 border border-zinc-700 text-lg">
    ③ Es funktioniert bei echten Fehlern in großem Maßstab. Der Benchmark zeigt das vollständige Bild — Fehlschläge eingeschlossen.
  </div>
</div>

---
layout: default
title: "Drei Erkenntnisse"
class: slide-base
---

## Drei Dinge zum Mitnehmen

<div class="grid grid-cols-1 gap-5 mt-6 max-w-2xl mx-auto">
  <div class="p-5 rounded-xl  border border-zinc-700 text-lg">
    ① Tests näher an der Änderung schlagen zuerst fehl. Das ist ein Gesetz, keine Heuristik.
  </div>
  <div class="p-5 rounded-xl  border border-zinc-700 text-lg">
    ② Eine Konfigurationszeile zum Ausprobieren. Alles andere ist automatisch.
  </div>
  <div class="p-5 rounded-xl  border border-zinc-700 text-lg">
    ③ Es funktioniert bei echten Fehlern in großem Maßstab.
  </div>
</div>

<!--
Rückbezug auf die Eröffnungsdemo. „Erinnert ihr euch an Position 237? Das war, bevor diese Zeile existierte."
-->

---
layout: default
title: "Abhängigkeitsgraph-Diagramm"
class: slide-base
hide: true
---

## Der Index: Test → Klasse → Methodenkanten

<DepGraphDiagram />

<!--
Jeder Testknoten hat eine Menge von Klassen-IDs, die er berührt hat.
Auf METHOD/MEMBER-Ebene gehen die Kanten tiefer — zu einzelnen Methodenaufrufen.
Das macht depOverlapPoints präzise: es zählt exakte Klassen-Level-Überschneidungen mit changed_classes.
-->

---
layout: none
title: "Fragen?"
class: slide-base
---

<div class="absolute inset-0 " />

<div class="absolute inset-0 flex flex-col items-center justify-center text-center px-12">

<div class="big-statement" style="font-size:4rem">

Fragen?

</div>

<div class="mt-12 flex gap-12 items-start justify-center w-full">

<div class="flex flex-col items-center gap-3">
  <img src="/images/test-order-qr.png" class="rounded-lg" width="180" height="180" />
  <div class="text-sm font-mono opacity-80">parttimenerd.github.io/test-order</div>
  <div class="text-xs opacity-50">Docs · Repo</div>
</div>

<div class="flex flex-col items-center gap-3">
  <img src="/images/sapmachine-qr.png" class="rounded-lg" width="180" height="180" />
  <div class="text-sm font-mono opacity-80">sapmachine.io</div>
  <div class="text-xs opacity-50">mein Team</div>
</div>

</div>

</div>

<!--
Diese Folie für die gesamte Fragerunde anzeigen.

Häufige Fragen:
- „Kotlin / Scala?" JVM-Bytecode — die Quellsprache ist irrelevant.
- „Parallele Testausführung?" Klassenebene: Sortierung ist eine Scheduling-Priorität, kein Problem.
  Methodenebene: Bitset pro Thread, kein Problem.
- „Kann der Index falsch sein?" Nur Über-Approximation — falsch-positive, nie falsch-negative.
- „Develocity PTS / Launchable?" Beide sind stark, wenn man monatelange Fehlerhistorie hat — ML-Signal ist bei echter Größenordnung leistungsfähig. Der Trade-off von test-order: lokal, keine Trainingsdaten nötig, nützlich ab Lauf 2; deren Genauigkeit wächst über Zeit.
- „CI-Caching?" `.test-order/` zwischen Läufen cachen (winzig) oder in Git committen.
- „Wie verhält sich APFD zur Wanduhrzeit?" 22-Minuten-Suite bei 85% APFD = erster Fehler bei ~Minute 3, nicht Minute 18.
- „Reihenfolgenabhängige Tests?" Li et al. (ISSTA 2023): Tuscan-Square-Designs, 97,2% Erkennung bei ~105 Testreihenfolgen vs. n! Brute-Force.
- „Warum nicht einfach Tests parallel ausführen?" Parallelität reduziert die Gesamtzeit; Sortierung reduziert die Zeit bis zum ersten Fehler. Beides ergänzt sich.
-->
