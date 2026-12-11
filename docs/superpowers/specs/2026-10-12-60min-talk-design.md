# Design: 60-Minute Conference Talk — "You Are Running the Wrong Tests First"

## Context

Two versions of this talk already exist:
- `talks/conference-20min/` — tight 20-min overview, Slidev 53, seriph dark, 4 demos abbreviated to DemoCards
- `talks/conference-50min/` — extended version (Slidev 0.49, different theme/font setup, 130 slides)

The goal is a new `talks/conference-60min/` that:
- Adopts the **20-min visual identity** (Slidev 53, seriph dark, Merriweather/DM Serif Display)
- Expands to 60 minutes with five full live demos, dashboard walkthrough, feature catalogue, implementation internals, and OD-test detection
- Has a **coherent narrative arc** rather than a feature catalogue

---

## Engagement Principles

These rules are baked into the slide structure below. They come from conference-talk
research (Medina's 10-minute attention rule, Morling's demo fallback strategy,
the 5–6 minute bracket model) and are applied *without* changing the direct, technical
tone of the 20-minute version.

| Principle | How it shows up |
|-----------|----------------|
| **Reset attention every 8–10 min** | Every act boundary is a mode shift: slide → demo, demo → chart, chart → audience question. No two adjacent segments use the same format. |
| **Audience interaction every ~15 min** | Three show-of-hands moments — slide 3 (Act 0), slide 30 before D4 (Act 4), and slide 46 (Act 6) — spaced across the hour. Light touch: no polls, no pair-discussion, just quick hands-up that feed the next point. |
| **Demo as pattern interrupt** | Five live demos (D0–D4) double as attention resets. Each demo is ≤6 min and has a three-tier fallback (live → asciinema → screenshot). |
| **One idea per slide** | No slide carries two concepts. Dense topics (scoring signals, index format) get a slide per sub-point rather than one wall-of-text slide. |
| **Callback structure** | The opening pain (waiting at position 237) is echoed in Act 2 (position 237→1) and the closing ("one line in pom.xml"). Repetition makes the core message sticky. |
| **2–3 key takeaways, repeated** | ① Tests closest to the change fail first. ② One line of config, zero setup. ③ It works on real bugs at scale. These three claims appear in Acts 0, 2, 4, and Closing. |
| **Pacing varies by act** | Slides-only acts (5, 6) are shorter (7–8 min). Demo-heavy acts (1, 2) are longer. This mirrors how attention works: passive listening tires faster than watching someone code. |
| **"Show the end product first"** | D0 shows the *problem* (alphabetical failure). D1 immediately shows the *solution* (reordered run). The audience sees the payoff before the explanation. |
| **Strategic pauses** | Speaker notes mark three "let that land" pauses: after the 91% stat (slide 5), after the 237→1 result (slide 16), and after the Tuscan square efficiency claim (slide 50). |
| **Time buffer** | 58 min of content in a 60-min slot. The 2-min buffer absorbs demo delays or a longer-than-expected Q&A handoff. |

---

## Through-Line Story

> "You change one line. You wait. The failing test ran 237th out of 321."

The talk follows a single developer's journey from pain to solution to scale:

| Act | Developer's Question | Answer |
|-----|---------------------|--------|
| 0 — Problem | "Why do tests take so long to surface failures?" | The feedback loop is broken — you context-switch out before CI goes red. 91% of tests never fail and you're running them first. |
| 1 — Local fix | "How do I run the right ones?" | test-order: learn the map once, rank every push. Demo on your own code. |
| 2 — Proof | "Does this actually work on real bugs?" | Yes. 1 missing line. 321 tests. Alphabetically: #237. With test-order: #1. |
| 3 — Visibility | "How do I track this over time?" | Dashboard: APFD trends, failure heatmap, time-budget optimizer. |
| 4 — CI | "What about the pipeline?" | affected-only on every PR. 52 modules, 55 seconds, red before breakfast. |
| *(interlude)* | *"What else ships with this?"* | *Gradle, annotations, multi-framework, goals, staleness. (Breather before the deep dive.)* |
| 5 — Depth | "How does it actually work?" | One `invokestatic` per method. Radix trie. BFS selective learn. |
| 6 — Safety | "What if reordering *causes* failures?" | OD-test detection: Tuscan squares cover every ordered pair in ~N runs, 97.2% detection. |

Every section answers the question the audience is thinking *right then*. The interlude is not a numbered act — it's a pacing breather between the demo-heavy first half and the deep-dive second half.

---

## Key Quotes

**The research foundation (Act 1 intro):**
> *"Very few of our tests ever fail, but those that do are generally 'closer' to the code they test."*
> — Memon et al., Taming Google-Scale Continuous Testing, ICSE-SEIP 2017

**The logical bedrock (Act 1, slide 7):**
> *"If a test hasn't called the changed code, it cannot fail on this change."*
> — first principles, operationalized as `deps(test) ∩ changed_classes`

**The scale punchline (Act 0):**
> *91.3% of tests at Google passed and never failed. Not once.*
> — Memon et al. 2017, 5.5M targets, 500K+ code changes

**The OD problem (Act 6 intro):**
> *"4.56% of open-source test suite failures were order-dependent — not flaky, not broken, just wrong order."*
> — Luo et al., ICSE 2014 (studied open-source GitHub projects, not Google TAP)

---

## Research Citations (for speaker notes)

| Reference | Key finding | Used in |
|-----------|-------------|---------|
| Memon et al. (ICSE-SEIP 2017) | 91.3% tests never fail; failure correlates with proximity to change | Act 0 + Act 1 |
| Rothermel et al. (1999) | Founded TCP; defined APFD metric | Act 2 chart |
| Yoo & Harman (2012) | Failure history + code churn = two strongest predictors | Act 5 scoring |
| Luo et al. (ICSE 2014) | 4.56% of open-source GitHub test suites had order-dependent failures; victim/brittle taxonomy | Act 6 |
| Shi et al. (FSE 2019) | Refined victim/brittle classification with setter/polluter terminology | Act 6 |
| Bell et al. (ASE 2015) | Random shuffle ~60% detection; isolation-based probes for confirmation | Act 6 |
| Li et al. (ISSTA 2023) | Tuscan square combinatorial design: 97.2% detection rate, ~105 runs | Act 6 |

---

## Slide Structure (~59 slides, ~58 min content in a 60-min slot)

### Act 0: The Problem (6 min, 6 slides)

1. **Cover** — "You Are Running the Wrong Tests First" — 60-min edition
    - *(Memorized opening line: "Regression testing is an important but costly software engineering task." — Legunsen et al., FSE 2016. Pause. "And yet here we are, still running tests in alphabetical order.")*
2. **Feedback loop slide** — edit → commit → wait → context-switch → finally red → context-switch back. "The bottleneck isn't how fast your tests run. It's which one runs first." *(One diagram, no bullets. The audience recognises this loop immediately.)*
3. **D0 Live Demo** — `mvn test -Dtestorder.mode=skip` on `third-party/commons-collections` with the enumerationiterator patch pre-applied. 321 tests scroll by. Failure crawls in at position 237. You wait. *(Pre-warm Maven cache so it starts instantly. The audience feels the wait — that's the point. Do NOT kill it early — let it run to the failure at pos 237, ~5 min total. Fallback: asciinema → screenshot showing test count and failure position.)*
    - *(Speaker note: narrate while it runs — "C… D… E… we're at test 80 out of 321… still going… 150… 200…". Don't stay silent. Make the wait visceral.)*
4. **Show-of-hands** — "Who's been context-switched out of a problem because CI took too long?" *(First audience interaction. Feed the response: "Right. That's what we're fixing today.")*
5. **`<ApfdTimeline />`** — first failure at 80% of runtime, visualized
6. **Google stat** — 91% of tests never failed. Not once. (Memon et al., ICSE-SEIP 2017) *(Speaker note: pause 3 seconds. Let it land.)*
    - **TRANSITION →** *"Which leads to a hard logical claim."*

### Act 1: The Fix — Local Dev (10 min, 8 slides)

6. **Memon 2017 quote slide** — "closer to the code they test"
7. **Logic claim** — deps(test) ∩ changed = ∅ → cannot fail. One line.
8. **"Record the map once. Rank on every push."** — `<PipelineDiagram />`
9. **Maven POM** — 10 lines, code highlight `{all|2-3|5|6-10}`
10. **Runtime auto-detection** — no index → learn (13% overhead), index → order (zero overhead). *(Speaker note: 5 change modes exist — uncommitted, since-last-commit, since-last-run, auto, explicit — reference material for Q&A.)*
11. **D1 Live Demo** — `third-party/spring-petclinic`: *(~5 min. Audience knows petclinic. Index is cold — learn run first, then edit a controller, watch the affected test jump to #1.)*
    - `mvn test` — first run, learn mode, 15 tests, done in ~5s
    - Edit `VisitController.java` (one line)
    - `mvn test` — order mode, VisitControllerTests ranked #1, red immediately
    - `mvn test-order:show` — annotated ranking output
    - *(Speaker note: petclinic is fast enough that the contrast with D0 is immediate. "Same Maven command. One added line in pom.xml. Now the right test runs first.")*
    - Fallback: asciinema → screenshot
12. **`<ScoringBreakdown />`** — why VisitControllerTests scored highest, every signal on screen
13. **`test-order:show` output** — annotated ANSI terminal output
    - **TRANSITION →** *"That was 15 tests. Does this hold up on a real project with hundreds of tests and a real bug?"*

### Act 2: Prove It — Real Bug, Real Project (5 min, 3 slides)

14. **Setup + diff** — "You already saw position 237. One missing `last = null` in `EnumerationIterator.remove()`. Apache Commons Collections. 321 tests. Alphabetically: #237." Patch diff on same slide. *(Callback to D0. Keep it tight — the audience already lived the wait.)*
15. **D2 Live Demo** — `third-party/commons-collections`: *(~3 min. Index already warm from D0 — no learn needed. The callback is the payoff.)*
    - `mvn test-order:show` — show the ranking: EnumerationIteratorTest at #1
    - `mvn test -Dtestorder.mode=auto` → failure at 1/321 → **Ctrl+C immediately after first red line**
    - *(Speaker note: "Same project. Same bug. Same 321 tests. We waited at position 237 ten minutes ago. Now it's position 1." Pause. Let it land.)*
    - Fallback: asciinema → screenshot pair (D0 terminal vs D2 terminal side by side)
16. **`<BenchmarkChart />`** — "7 OSS repos. 66 bugs. Consistent improvement across the board — with a few misses." Per-repo APFD bar chart: alphabetical vs test-order. *(Data source: `target/bench-apfd/results.csv` from latest run. Speaker note: acknowledge no_failure and MISSED results honestly — the chart shows the full picture, not cherry-picked wins.)*
    - **TRANSITION →** *"You've seen the terminal. How do you track this over time?"*

### Act 3: Visibility — The Dashboard (8 min, 6 slides)

17. **"Let's go into the dashboard."** — single-sentence slide, `layout: center`, `.big-statement` class.
18. **D3 Live Demo** — `mvn test-order:dashboard` on `third-party/spring-petclinic` → live walkthrough: *(~5 min. Index warm from D1 — multiple runs already recorded. Audience recognises VisitControllerTests from the D1 demo. Dashboard has 6 tabs — show the first 3 live, mention the rest.)*
    - Tests tab: VisitControllerTests at #1, score bar, breakdown panel, sparklines
    - Analytics tab: APFD trend across D1 runs, rank heatmap
    - Weights tab: live score preview — drag the "dep overlap" slider, watch VisitControllerTests move
    - *(Mention but don't demo: ML Health tab, Mutations tab (PIT kill-rate), Static Analysis tab. "Three more tabs we won't walk through today.")*
    - *(Fallback: dashboard screenshots with petclinic data pre-generated)*
19. **KPI bar decoded** — APFD, failures, pass streak, at-risk, time saved, health grade A–F
20. **`<StalenessFlow />`** — opcode hash on every run, dep fingerprint on changes, over-approximate unknown
21. **`<LandscapeMap />`** — test-order vs Ekstazi/STARTS/Skippy/Cloud TIA (zero setup, local, high accuracy)
22. **"When NOT to use this"** — <20 tests, reflection-only deps, dynamic classloaders *(Honesty builds trust.)*
    - **TRANSITION →** *"Your laptop is sorted. What about the pipeline?"*

### Act 4: CI Integration (6 min, 6 slides)

23. **"What about the pipeline?"** — single-sentence slide, `layout: center`, `.big-statement` class.
24. **The CI problem** — full suite on every push, dozens per day. Show-of-hands: "Who has CI that takes more than 10 minutes?" *(Second audience interaction.)*
25. **Affected-only** — `<MavenLog />` showing real output: 1 changed class → 9 tests selected, 243 deferred. *(Use `<v-click>` to reveal the selection count after the changed-class line.)*
26. **Tiered pipeline** — affected (push) → top-scored (nightly) → full suite (pre-release). Three-box diagram. *(Speaker note: actual goals are `tiered-select` + `run-tier 1/2/3`. Mention parallel sharding `shard=k/N` only if asked.)*
27. **GitHub Actions YAML** — cache `.test-order/` between runs, `changeMode=since-last-commit`. *(Speaker note: mention `download` goal as an aside.)*
28. **Scale results** — SAP CDS Services: 52 modules, `mvn clean test` → 90s compile, zero tests started. `mvn test-order:affected test` → 55s, RED, right failure. "80% earlier signal × 30 pushes/day = a completely different dev loop." *(Numbers from a real run — too big to fake.)*
    - **TRANSITION →** *"Before we go under the hood — a quick tour of what else is in the box."*

### Interlude: Feature Catalogue (7 min, 7 slides)

29. **Gradle** — three lines, same index format, `./gradlew test`
30. **Multi-framework** — JUnit 5/6, JUnit 4 via Vintage, TestNG 7.x+, Kotest
31. **Annotations** — `@AlwaysRun` (pin critical tests), `@TestOrder` (scoreBonus/changeBonus). Flaky quarantine: `testorder.flaky.quarantine=true` — reports exhausted retries as ABORTED, build stays green.
32. **TDD enforcement** — `testorder.tdd=true`. Animated: new test passes on first run → build fails "TDD VIOLATION". *(Pause for the laugh. Then: "Flip this on in CI and it will catch tests written after the feature, not before.")*
33. **Goals overview** — 3×2 grid: `show`, `affected`, `dashboard`, `optimize`, `analyze-mutations`, `detect-dependencies`. *(Speaker note: `diagnose` and `download` exist too — mention only if asked.)*
34. **Staleness & safety nets** — opcode-hash invalidation, selective re-learn on dep changes, deferred-test safety net for unknown classes.
35. **`<LandscapeMap />`** — where test-order fits vs existing tools, one-sentence positioning.
    - **TRANSITION →** *"Now — how does it actually work?"*

### Act 5: Under the Hood (8 min, 10 slides)

36. **"One `invokestatic` per method entry."** — `<InstrumentationPipeline />`
37. **Instrumentation modes** — three-row table: CLASS (which classes load, coarsest precision), METHOD (per-method tracking, mid precision), MEMBER (default — field + method accesses, most precise, best index quality). All three modes have similar overhead (~11–13%); the real differentiator is precision and index size, not speed. "Use CLASS if you have a huge legacy suite and need smaller index files; MEMBER is the default and works everywhere."
38. **Java before/after** — ASM injection, a handful of bytes per method entry.
39. **Thread-local bitset** — zero contention until test method ends
40. **`<SocketBatchDiagram />`** — binary batch over TCP socket at session end → index server running in the build tool process
41. **Index format** — Radix trie + RoaringBitmap, compressed, fast diff on git change
42. **`<DepGraphDiagram />`** — how the index maps test → class → method-level edges
43. **`<SelectiveLearnDiagram />`** — BFS static analysis: instrument only classes reachable from changed set, 4-hop limit
44. **Scoring signals** — 11-signal table: signal, weight, rationale (Yoo & Harman 2012). Signals: changedTestPoints, depOverlapPoints, complexityPoints, staticFieldPoints, failurePoints, newTestPoints, speedPoints, setCoverPoints, killRatePoints, packageProximityPoints, nameMatchPoints.
45. **`test-order:optimize`** — genetic algorithm (population-based, Jenetics) over run history, weights tuned to your project
    - **TRANSITION →** *"There's a second problem in your test suite. And reordering is what reveals it."*

### Act 6: The Hidden Problem — OD Tests (7 min, 8 slides)

46. **"There's a second problem in your suite."** — tests that only fail in certain orders, hidden by alphabetical
    - *(Show-of-hands #3: "Has anyone had a test that passes alone but fails in the suite — or vice versa?")*
47. **Research** — Luo 2014 (4.56%), Shi 2019 (victim/brittle/setter/polluter), Bell 2015 (isolation probes), Li 2023 (97.2% Tuscan)
48. **Option 1: brute force** — O(N!) — untenable for N > 10
49. **Option 2: random shuffle** — cheap but misses correlated patterns (~60% detection, Bell 2015)
50. **Option 3: Tuscan square** — `<TuscanSquareViz />` — every ordered pair in N rows. N=50 → 50 runs vs 3×10⁶⁴ *(Speaker note: pause after the comparison. The efficiency gap is the punchline.)*
51. **`detect-dependencies` algorithm** — Tuscan generation → run matrix → outcome comparison → exclusion probes → victim/brittle classification. Show pseudocode.
52. **Result** — "97.2% detection rate. Run before release. Fix the test, not the order."
53. **How test-order uses this** — `test-order:detect-dependencies` goal, report output, integration with quarantine
    - **TRANSITION →** *"So — where does this leave us?"*

### Closing (2 min, 4 slides)

54. **"The technique works. The research is solid. The tool is a proof of concept."** — v0.1.0 on Maven Central, Apache 2.0, open for experimentation. *(Honest framing: not production-ready, not used in production anywhere. This is a research prototype that demonstrates the approach is viable.)*
55. **Recap** — three takeaways: ① Tests closest to the change fail first. ② One line of config to try it. ③ It works on real bugs at scale.
56. **"One line in pom.xml."** — callback to the opening demo. *(Speaker note: "Try it on a project you own. File issues. The approach is sound — the tool needs real-world feedback to mature.")*
57. **Q&A** — docs QR, GitHub issues QR, SapMachine QR

---

## Timing Budget

| Section | Slides | Time | Demo? | Attention reset |
|---------|--------|------|-------|-----------------|
| Act 0: The Problem | 6 | 6 min | D0 live (~5 min) | Show-of-hands at slide 4 |
| Act 1: The Fix | 8 | 10 min | D1 live (5 min) | Demo as mode shift |
| Act 2: Prove It | 3 | 5 min | D2 live (3 min) | Dramatic result + pause |
| Act 3: Dashboard | 6 | 8 min | D3 live (5 min) | Dashboard is visual shift |
| Act 4: CI | 6 | 6 min | — | Show-of-hands at slide 24 |
| Feature catalogue | 7 | 7 min | — | TDD slide as laugh + pause |
| Act 5: Under the Hood | 10 | 8 min | — | Diagrams as visual variety |
| Act 6: OD Tests | 8 | 7 min | — | Show-of-hands at slide 46 |
| Closing | 4 | 2 min | — | Recap + callback |
| **Buffer** | — | **1 min** | — | — |
| **Total** | **58** | **~59 min** | 3 live demos (~13 min) | 3 audience interactions + 3 demos |

**Pacing check:** The longest slide-only stretch is Acts 5+6 (18 min, slides 36–53). Mitigations:
- Act 5 uses five diagram components (`InstrumentationPipeline`, `SocketBatchDiagram`, `DepGraphDiagram`, `SelectiveLearnDiagram`) + instrumentation modes table — visual variety within a technical section.
- Act 6 opens with a show-of-hands (slide 46) and uses `TuscanSquareViz` as a visual anchor.
- The Tuscan square pause (slide 50) serves as a mid-section attention reset.

---

## Demo Arc Summary

| Demo | Project | Index state | Core moment |
|------|---------|-------------|-------------|
| **D0** | commons-collections (patch pre-applied) | cold, mode=skip | 321 tests, failure at pos 237 after ~5 min. Audience feels the full wait. |
| **D1** | spring-petclinic | cold → warm in demo | Learn run → edit controller → VisitControllerTests #1 → **Ctrl+C** after first red. ~10s to failure. *(Maven compile cache pre-warmed before talk; `.test-order/` index intentionally absent so D1 live-learns from scratch.)* |
| **D2** | commons-collections | **warm from D0** | `show` → EnumerationIteratorTest #1. `mvn test` → **Ctrl+C** after first red. ~10s. Callback to D0. |
| **D3** | spring-petclinic | **warm from D1** | Dashboard with real run history. Audience recognises test names from D1. |

**The thread:** commons-collections bookends Acts 0→2 (D0 plants the pain, D2 pays it off). Petclinic bookends Acts 1→3 (D1 shows the fix, D3 makes it visible). Act 4 scale story told via real numbers slide (SAP CDS Services) — no live demo needed after three terminal sessions.

**Pre-talk setup:**
- Apply enumerationiterator patch to commons-collections: `bash make-change-commons.sh`
- Do NOT run `mvn test` on commons-collections — let D0 be the first run live
- Run one learn pass on petclinic: `cd third-party/spring-petclinic && mvn test` — so D1 starts with a warm Maven cache but a cold test-order index
- Pre-generate petclinic dashboard with several runs: `bash prepare-demo.sh` populates run history for D3

## Demo Safety Protocol

Each demo has three fallback tiers:

| Tier | What | When to use |
|------|------|-------------|
| 1 | **Live terminal** | Default. Rehearse 10+ times. Every keystroke scripted in speaker notes. |
| 2 | **asciinema playback** | If live demo fails within 30 seconds of starting. `asciinema play` from the talk directory. |
| 3 | **Screenshot slide** | If asciinema also fails (e.g. terminal emulator issue). Static before/after images in `public/`. |

**Pre-talk checklist (in README.md):**
- T-30: Run `bash prepare-demo.sh` — builds all 4 demo projects, warms Maven cache
- T-10: Verify each demo runs end-to-end once
- T-5: Open 4 terminal tabs, one per demo, cd'd to the right directory, font size 24pt+
- Verify fallback casts exist: `ls public/demo-d*.cast` (5 files, generated by `bash record-all-demos.sh`)

**Generating fallback casts:**
Run `bash record-all-demos.sh` from the `talks/conference-60min/` directory at least one day before the talk. This records all 5 demos as asciinema casts and trims idle gaps to 1.0s. Each cast uses `_demo_lib.sh` for realistic typed output. Re-record if any demo workflow changes.

**If a demo breaks live:** fiddle for max 60 seconds, then `asciinema play public/demo-dN.cast`. If asciinema also fails, advance to the screenshot slide. Never spend >2 min on a broken demo — the audience remembers the recovery more than the failure.

---

## Benchmark Verification

Slide 17 claims: "7 OSS repos. 43 synthetic + 23 real bugs."

**Before building slides**, run:
```bash
python3 scripts/bench_summarise.py target/bench-apfd/<latest-timestamp>/results.csv
```

Verify the exact counts from the output and update slide 17 + speaker notes. The 7 repos in the default benchmark set are: commons-collections, commons-io, guava, jackson-core, logbook, spring-ai, spring-petclinic.

**Key data points for speaker notes (from Oct 2026 benchmark run):**

| Repo | Tests | Best bug | Alpha pos | Order pos | APFD swing |
|------|-------|----------|-----------|-----------|------------|
| commons-collections | 321 | enumerationiterator-remove-no-reset | 237 | 1 | +73.5 |
| jackson-core | 249 | UTF-32 reader surrogate | 142 | 1 | +29.0 |
| spring-ai | 105 | OpenAI chat model | varies | varies | +19.6 |
| guava | 522 | (synthetic, 4 patches) | varies | varies | +19.2 |

**Why commons-collections for D2:** Largest single-bug APFD swing (+73.5 points), real bug from project history (not synthetic), large test suite (321), simple narrative ("one missing `last = null`"). Alternatives if needed: jackson-core (UTF-32 reader, pos 142→1), spring-ai (modern LLM library, audience recognition).

---

## Files to Create

```
talks/conference-60min/
├── slides.md               ← ~59 slides, Slidev 53, seriph dark
├── package.json            ← copied from talks/conference-20min/package.json
├── components/
│   ├── ApfdTimeline.vue           ← from talks/conference-20min/
│   ├── BenchmarkChart.vue         ← from talks/conference-20min/
│   ├── BlueText.vue               ← from talks/conference-20min/
│   ├── DemoCard.vue               ← from talks/conference-20min/
│   ├── DemoCue.vue                ← from talks/conference-20min/
│   ├── DepGraphDiagram.vue        ← from talks/conference-20min/
│   ├── GreenText.vue              ← from talks/conference-20min/
│   ├── InstrumentationOverhead.vue← from talks/conference-20min/
│   ├── InstrumentationPipeline.vue← from talks/conference-20min/
│   ├── LandscapeMap.vue           ← from talks/conference-20min/
│   ├── MavenLog.vue               ← from talks/conference-20min/
│   ├── OrangeText.vue             ← from talks/conference-20min/
│   ├── PipelineDiagram.vue        ← from talks/conference-20min/
│   ├── RedText.vue                ← from talks/conference-20min/
│   ├── ScoringBreakdown.vue       ← from talks/conference-20min/
│   ├── StalenessFlow.vue          ← from talks/conference-20min/
│   ├── TuscanSquareViz.vue        ← from talks/conference-50min/
│   ├── SelectiveLearnDiagram.vue  ← from talks/conference-50min/
│   └── SocketBatchDiagram.vue     ← from talks/conference-50min/
├── public/                 ← fallback screenshots + asciinema casts
│   ├── demo-d0.cast              ← generated by record-demo-d0.sh
│   ├── demo-d1.cast              ← generated by record-demo-d1.sh
│   ├── demo-d2.cast              ← generated by record-demo-d2.sh
│   ├── demo-d3.cast              ← generated by record-demo-d3.sh
│   ├── demo-d4.cast              ← generated by record-demo-d4.sh
│   ├── d0-petclinic-alpha.png
│   ├── d1-sample-shop-before.png
│   ├── d1-sample-shop-after.png
│   ├── d2-commons-alpha.png
│   ├── d2-commons-ordered.png
│   ├── d3-dashboard-main.png      ← from samples/dashboard-main.png
│   ├── d3-dashboard-analytics.png ← from samples/analytics-tab.png
│   ├── d3-dashboard-weights.png   ← from samples/dashboard-weights.png
│   ├── d4-cds-before.png
│   └── d4-cds-after.png
├── record-demo-d0.sh      ← record asciinema cast for D0
├── record-demo-d1.sh      ← record asciinema cast for D1
├── record-demo-d2.sh      ← record asciinema cast for D2
├── record-demo-d3.sh      ← record asciinema cast for D3 (dashboard screenshot capture)
├── record-demo-d4.sh      ← record asciinema cast for D4
├── record-all-demos.sh    ← orchestrator: records D0–D4, trims idle, verifies
├── make-change-commons.sh  ← apply enumerationiterator patch for D2
├── reset-demo-commons.sh   ← revert patch + clear index for D2
├── prepare-demo.sh         ← pre-warm all 4 demo projects
└── README.md               ← T-30/T-10/T-5 checklist, demo commands, fallbacks
```

**Total: 19 components** (16 from 20-min talk + 3 from 50-min talk)

### Key source files

| File | Purpose |
|------|---------|
| `talks/conference-20min/slides.md` | CSS theme, font setup, Acts 0–2 patterns |
| `talks/conference-50min/slides.md` | Acts 5–6: instrumentation, scoring, OD detection content |
| `talks/conference-20min/package.json` | Exact Slidev 53 + dep versions |
| `scripts/bugs/commons-collections/real-enumerationiterator-remove-no-reset.patch` | D2 bug patch |
| `third-party/commons-collections/` | D2 demo project |
| `samples/sample-shop/` | D1 demo project |
| `target/bench-apfd/` | Benchmark results for slides 17–18 |
| `samples/*.png` | Dashboard screenshots for D3 fallback |
| `scripts/_demo_lib.sh` | Shared demo helpers: `banner`, `step`, `type_cmd`, `slow_type`, `pause` |
| `scripts/trim-cast-idle.sh` | Post-processor: caps idle gaps in `.cast` files (default 1.5s) |

### Asciinema recording scripts

The project already has `scripts/_demo_lib.sh` (type simulation, colors, pacing) and
`scripts/trim-cast-idle.sh` (idle-gap compression). The 20-min talk has `record-demo0.sh`
as a working example. The 60-min talk needs one script per demo.

**Pattern:** Each `record-demo-dN.sh` follows the same structure:
1. Set up the demo project (cd, reset state, apply patches if needed)
2. Call `asciinema rec --cols 100 --rows 28 --idle-time-limit 2 --overwrite --command "..."` 
3. The `--command` argument runs the demo steps using `_demo_lib.sh` helpers for typed output
4. Post-process with `trim-cast-idle.sh` (cap at 1.0s for talk pacing)
5. Output to `public/demo-dN.cast`

**`record-all-demos.sh`** orchestrates all five, runs trim, and verifies each `.cast` exists.

```bash
# record-all-demos.sh — Record all 5 asciinema casts for the 60-min talk.
# Run from talks/conference-60min/ after prepare-demo.sh.
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
TRIM="$REPO_ROOT/scripts/trim-cast-idle.sh"
MAX_IDLE=1.0  # snappier than docs demos — talk pacing

for n in 0 1 2 3 4; do
  echo "═══ Recording D${n} ═══"
  bash "$SCRIPT_DIR/record-demo-d${n}.sh"
  if [ -f "$SCRIPT_DIR/public/demo-d${n}.cast" ]; then
    bash "$TRIM" "$SCRIPT_DIR/public/demo-d${n}.cast" "$MAX_IDLE"
    echo "  ✓ demo-d${n}.cast ($(wc -l < "$SCRIPT_DIR/public/demo-d${n}.cast") lines)"
  else
    echo "  ✗ demo-d${n}.cast MISSING" >&2
  fi
done

echo ""
echo "All casts recorded. Verify with: asciinema play public/demo-dN.cast"
```

```bash
# record-demo-d0.sh — D0: plain mvn test on spring-petclinic (no test-order)
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
PETCLINIC="$REPO_ROOT/third-party/spring-petclinic"
EXT="$PETCLINIC/.mvn/extensions.xml"
CAST_OUT="$SCRIPT_DIR/public/demo-d0.cast"

# Temporarily disable test-order
[ -f "$EXT" ] && mv "$EXT" "$EXT.bak" && trap 'mv "$EXT.bak" "$EXT" 2>/dev/null; true' EXIT

asciinema rec --cols 100 --rows 28 --idle-time-limit 2 --overwrite \
  --command "bash -c 'source $REPO_ROOT/scripts/_demo_lib.sh; cd $PETCLINIC; banner \"D0: mvn test — alphabetical order\"; slow_type \"mvn test\"; pause 1'" \
  "$CAST_OUT"
```

```bash
# record-demo-d1.sh — D1: learn + order on sample-shop
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
SHOP="$REPO_ROOT/samples/sample-shop"
CAST_OUT="$SCRIPT_DIR/public/demo-d1.cast"

rm -rf "$SHOP/.test-order/"

asciinema rec --cols 100 --rows 28 --idle-time-limit 2 --overwrite \
  --command "bash -c '
    source $REPO_ROOT/scripts/_demo_lib.sh
    cd $SHOP
    banner \"D1: Learn run\"
    slow_type \"mvn test\"
    pause 1
    banner \"D1: Edit Cart.java + order run\"
    step \"Injecting bug into Cart.java...\"
    # (insert a one-line change for the demo)
    slow_type \"mvn test-order:show\"
    pause 0.5
    slow_type \"mvn test\"
    pause 1
  '" "$CAST_OUT"
```

```bash
# record-demo-d2.sh — D2: commons-collections real bug
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
CC="$REPO_ROOT/third-party/commons-collections"
CAST_OUT="$SCRIPT_DIR/public/demo-d2.cast"

# Reset to clean state
git -C "$CC" checkout src/ 2>/dev/null
rm -rf "$CC/.test-order/"

asciinema rec --cols 100 --rows 28 --idle-time-limit 2 --overwrite \
  --command "bash -c '
    source $REPO_ROOT/scripts/_demo_lib.sh
    cd $CC
    banner \"D2: Alphabetical — failure at #237\"
    slow_type \"mvn test -Dtestorder.mode=skip\"
    pause 1.5
    banner \"D2: Apply bug + test-order\"
    bash $SCRIPT_DIR/make-change-commons.sh
    slow_type \"mvn test -Dtestorder.mode=auto\"
    pause 2
  '" "$CAST_OUT"
```

```bash
# record-demo-d3.sh — D3: dashboard walkthrough (screenshot-based for browser content)
# NOTE: D3 is a browser-based demo (mvn test-order:dashboard opens localhost).
# asciinema captures terminal only, so this records the mvn command + startup.
# The actual dashboard walkthrough should be screen-recorded separately if needed.
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
SHOP="$REPO_ROOT/samples/sample-shop"
CAST_OUT="$SCRIPT_DIR/public/demo-d3.cast"

asciinema rec --cols 100 --rows 28 --idle-time-limit 2 --overwrite \
  --command "bash -c '
    source $REPO_ROOT/scripts/_demo_lib.sh
    cd $SHOP
    banner \"D3: Dashboard\"
    slow_type \"mvn test-order:dashboard\"
    step \"Dashboard is at http://localhost:8090 — switching to browser...\"
    pause 3
  '" "$CAST_OUT"
```

```bash
# record-demo-d4.sh — D4: CDS Services affected-only
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
CDS="$REPO_ROOT/third-party/cds-services"
CAST_OUT="$SCRIPT_DIR/public/demo-d4.cast"

asciinema rec --cols 100 --rows 28 --idle-time-limit 2 --overwrite \
  --command "bash -c '
    source $REPO_ROOT/scripts/_demo_lib.sh
    cd $CDS
    banner \"D4: 52 modules — full suite\"
    slow_type \"mvn clean test\"
    pause 1
    banner \"D4: affected-only\"
    slow_type \"mvn test-order:affected test\"
    pause 2
  '" "$CAST_OUT"
```

### D2 demo scripts (content)

```bash
# make-change-commons.sh — apply the bug, ready for demo
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT/../../third-party/commons-collections"
git apply "$ROOT/../../scripts/bugs/commons-collections/real-enumerationiterator-remove-no-reset.patch"
echo "Patch applied."

# reset-demo-commons.sh — revert to clean state
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT/../../third-party/commons-collections"
git checkout src/
rm -rf .test-order/
echo "Reset. Learn index cleared."
```

### prepare-demo.sh (content)

```bash
#!/usr/bin/env bash
# Pre-warm all 4 demo projects before the talk.
# Run at T-30 from the talks/conference-60min/ directory.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "=== D0: spring-petclinic ==="
cd "$ROOT/../../third-party/spring-petclinic"
mvn -q compile test-compile -DskipTests 2>/dev/null || echo "  (D0 pre-warm failed — check project)"

echo "=== D1: sample-shop ==="
cd "$ROOT/../../samples/sample-shop"
rm -rf .test-order/
mvn -q compile test-compile -DskipTests 2>/dev/null || echo "  (D1 pre-warm failed)"

echo "=== D2: commons-collections ==="
cd "$ROOT/../../third-party/commons-collections"
git checkout src/ 2>/dev/null
rm -rf .test-order/
mvn -q compile test-compile -DskipTests 2>/dev/null || echo "  (D2 pre-warm failed)"

echo "=== D3: dashboard (sample-shop post-learn) ==="
echo "  (Uses D1 index — run D1 learn first during T-10 check)"

echo "=== D4: cds-services ==="
cd "$ROOT/../../third-party/cds-services"
mvn -q compile test-compile -DskipTests 2>/dev/null || echo "  (D4 pre-warm failed)"

echo ""
echo "Pre-warm complete. Run each demo once at T-10 to verify."
```

---

## Verification

1. `cd talks/conference-60min && npm install && npm run dev` → localhost:3030, no Vue/console errors
2. All demo scripts executable; `bash make-change-commons.sh` applies cleanly; `bash reset-demo-commons.sh` reverts cleanly
3. `bash prepare-demo.sh` completes without errors
4. Slide count = 57, all act headings present, speaker notes on every substantive slide
5. `npm run build` succeeds (static HTML export)
6. Manually step through acts with a timer: each act within ±1 min of budget
7. Run benchmark verification: `python3 scripts/bench_summarise.py` — confirm "7 repos, N synthetic + M real" matches slide 17
8. `bash record-all-demos.sh` produces 5 `.cast` files in `public/` with no errors
9. `asciinema play public/demo-dN.cast` plays back each demo correctly (for all N in 0–4)
10. All three fallback tiers work: live → asciinema → screenshot for each demo

---

## Slide Style Guide

Carry the 20-min talk's visual identity verbatim. The builder should copy these elements
from `talks/conference-20min/slides.md`:

### Frontmatter

```yaml
theme: seriph
colorSchema: 'dark'
highlighter: shiki
mdc: true
transition: slide-left
lineNumbers: false
drawings:
  persist: false
fonts:
  sans: 'Merriweather'
  serif: 'DM Serif Display'
  mono: 'JetBrains Mono'
```

### CSS classes (copy the full `<style>` block from the 20-min talk)

| Class | Purpose | Used in |
|-------|---------|---------|
| `.big-statement` | 3rem bold centered — hero claim slides | Slides 7, 19, 25, 54, 56 |
| `.quote-slide` + `.quote-text` + `.quote-attr` | Full-screen quotes with giant `"` watermark | Slides 6, 46 |
| `.pull-quote` | Orange left-border callout for data claims | Slide 17 (benchmark note) |
| `.hands-up` | Yellow badge for show-of-hands prompts | Slides 3, 30, 46 |
| `.tag-bad` / `.tag-ok` | Inline code-style labels (red/grey) | Slide 24 (when NOT to use) |

### `<v-click>` usage

The 20-min talk uses `<v-click>` for dramatic reveals. Apply the same pattern:

- **Slide 7** (logic claim): reveal the `deps(test) ∩ changed = ∅` formula after stating the claim in prose.
- **Slide 9** (Maven POM): use `{all|2-3|5|6-10}` code highlight clicks to walk through the config.
- **Slide 12** (`ScoringBreakdown`): reveal the EMA failure-history signal after the main signals.
- **Slide 17** (`BenchmarkChart`): reveal the methodology pull-quote after the chart.
- **Slide 27** (affected-only): reveal the selection count after showing the changed class.
- **Slide 50** (Tuscan square): reveal the "50 runs vs 3×10⁶⁴" comparison after the explanation.

Rule of thumb: use `<v-click>` when revealing information *after* building anticipation. Don't use it for routine content — it slows pacing.

### Sponsors placeholder

Insert a sponsors slide after the cover (between slides 1 and 2) if the event requires it. Use `layout: image` with the sponsor graphic. This slide is **not counted in the 57-slide budget** — it's a zero-time overlay.

---

## Speaker Note Template

Every substantive slide should have a presenter note following this structure (matching the 20-min talk's pattern):

```markdown
<!--
[CONTEXT — one sentence on what this slide shows]

NARRATE:
- "Exact spoken phrasing in quotes"
- "Second sentence..."

[Optional: STEPS (for demo slides):
1. exact command
2. exact command]

[Optional: FALLBACK: asciinema play public/demo-dN.cast → screenshot slide]

TRANSITION: "Exact sentence that bridges to the next slide."
-->
```

**Narration cues vs. talking points:** Write exact sentences the speaker *could* say, not bullet-point topics. The speaker won't read them verbatim, but having full sentences forces clear thinking and makes rehearsal easier.

**Timing cues:** For slides with pauses, note the pause explicitly: `[PAUSE 3 seconds]`.

---

## Q&A Policy

- **Questions during the talk:** hold until the end. If someone raises a hand mid-act, acknowledge briefly: *"Great question — let's park that for the Q&A."* Don't break demo flow.
- **Q&A slot:** the 2-min buffer can expand to ~5 min if the talk finishes early. Otherwise, keep Q&A informal after stepping off stage.
- **Closing line:** end with a statement, not "any questions?" — the last slide says *"One line in pom.xml."* The Q&A slide (57) is a separate layout that stays up while the speaker takes questions. The spoken closing is the callback: *"One line. That's it."*

---

## Emergency Cuts

If running 5+ minutes over at the marked checkpoints, cut these sections. They are
self-contained and removing them doesn't break the narrative arc.

| Checkpoint | If behind by... | Cut | Saves |
|------------|----------------|-----|-------|
| After Act 2 (~24 min mark) | ≥3 min | Feature catalogue (slides 32–36) — mention Gradle/annotations verbally in 30 seconds | ~3.5 min |
| After Act 4 (~41 min mark) | ≥4 min | `DepGraphDiagram` slide (42) + `test-order:optimize` slide (45) — skip to scoring signals | ~2 min |
| After Act 5 (~49 min mark) | ≥5 min | Shorten Act 6 to 3 slides: problem statement (46), Tuscan square (50), result (52) — skip research review, brute force, random shuffle, algorithm pseudocode | ~4 min |

**Never cut:** D2 demo (the narrative climax), the 237→1 moment, or the closing recap. These are the three things the audience will remember.

---

## Energy Curve Awareness

60-minute talks have a predictable attention pattern:

```
 Attention
 ▲
 │ ████
 │ ████████               ████
 │ ████████████       ████████
 │ ████████████████████████████████
 │ ████████████████████████████████████
 └──────────────────────────────────────►
   0    10    20    30    40    50    60  min
        ↑Act1  ↑Act2   ↑Act4  ↑Act5  ↑Close
```

The dip around 30–40 min is mitigated by D3 (dashboard demo, ~25–33 min) and D4 (CI demo, ~35–40 min). The deeper concern is Acts 5+6 (45–58 min) — the densest slide-only content lands when the audience is most tired.

**Mitigations already in the spec:**
- Four diagram components in Act 5 provide visual variety
- Show-of-hands at slide 46 resets attention at the Act 5→6 boundary
- The Tuscan square efficiency reveal (slide 50) is designed as a "wow" moment
- Acts 5+6 total only 15 min — short enough to sustain

**Additional speaker guidance:**
- In Act 5, stand closer to the screen and physically point at diagram elements. Movement draws attention.
- Drop voice volume before the Tuscan square reveal. The contrast makes the number land harder.
- If energy is visibly low in Act 6, skip the brute-force and random-shuffle slides (48–49) and go straight to Tuscan square. The "option 1, option 2, option 3" buildup is elegant but expendable.

---

## Backup Slides

After the Q&A slide (57), add backup slides that are *not* part of the main deck but available if specific questions come up. Group by likely question:

**Setup & configuration:**
- **`.mvn/extensions.xml`** — the multi-module setup for reactor-level goals. Show the 8-line XML.
- **Method ordering** — `-Dtestorder.methodOrder.enabled=true`. Same dep index, one flag.
- **JaCoCo chaining** — automatic argLine property chaining, zero-config. "It just works."

**Advanced features:**
- **`@TestOrder` annotation** — per-test priority pinning: `scoreBonus` adds a flat score bonus (e.g., `+10`), `changeBonus` adds a bonus only when the test's deps overlap a change. Fine-grained alternative to `@AlwaysRun` for tests that should jump up only on relevant changes.
- **`test-order:explain`** — prints a human-readable breakdown of why each test was scored and ranked the way it was. Shows each signal's contribution, staleness flags, and cache decisions. Invaluable for debugging unexpected orderings.
- **Flaky test detection** — `mvn test-order:detect-dependencies` with 8 detection algorithms (Delta Debugging, PFAST, Tuscan Systematic, Random Reordering, etc.). How it differs from retry plugins: retry hides flakes, `detect-dependencies` finds root causes.
- **Skip-if-unchanged caching** — `testorder.cache.skipUnchanged=true`, `minPassStreak` (how many green runs before skipping), `maxSkipFraction=0.9` safety cap.
- **ML predictions** — `testorder.ml.enabled=true`. Failure probability model from run history. ML Health tab shows test health classification (HEALTHY/DEGRADING/FLAKY/FAILING — no BRITTLE or UNKNOWN states). Needs ~5+ historical runs.
- **Mutation testing integration** — `mvn test-order:analyze-mutations` runs PIT, feeds kill-rate into the scoring model. Mutations tab in dashboard shows per-test and per-mutant analysis.
- **TDD enforcement** — `testorder.tdd=true`. `TddEnforcementExtension` fails new tests that don't have a prior failure recorded — enforces write-test-first workflow.

**CI / scale:**
- **Parallel sharding** — `mvn test-order:run-tiered -Dtestorder.tiered.shard=2/4` splits tier 3 across 4 parallel CI runners. Each shard gets a disjoint slice of the deferred tests.
- **Index download** — `mvn test-order:download` fetches the pre-built index from GitHub Actions artifacts, GitLab CI, or Nexus. No learn run needed on CI — the nightly job publishes the index, every PR fetches it.
- **GitHub step summaries** — test-order writes APFD, selection count, and timing data into the GitHub Actions step summary. Visible on every PR without opening logs.
- **`test-order:diagnose`** — health check goal that validates index freshness, config sanity, and framework detection. "Run this first if something isn't working."

These don't affect slide count or timing — they're insurance against predictable audience questions.

---

## Diff from 20-min Talk

For the builder's awareness — what changed between the 20-min and 60-min versions:

| Aspect | 20-min talk | 60-min talk |
|--------|-------------|-------------|
| Demo projects | `cloud-sdk-java` (D0+D1) — **needs updating to commons-collections** | D0: `commons-collections`, D1: `spring-petclinic`, D2: `commons-collections`, D3: `spring-petclinic`, D4: `cds-services` |
| Demo format | DemoCards (abbreviated) | Full live terminal with 3-tier fallback |
| D0 timing | DemoCard, no live wait | Live ~5 min run, failure at pos 237, narrate throughout |
| D1 timing | DemoCard | Live learn → edit → Ctrl+C after first red (~10s to failure) |
| Dashboard | Static screenshots | Live walkthrough (D3) on petclinic with real run history |
| Act 2 (real bug) | Not present | New: commons-collections EnumerationIterator bug, Ctrl+C payoff |
| Feature catalogue | Inline "also works for…" slide | Dedicated 6-slide section |
| Act 5 (internals) | `InstrumentationPipeline` only | Full: ASM, bitset, socket I/O, index format, BFS, scoring, optimize |
| Act 6 (OD tests) | Brief mention | Full 8-slide section with research, three options, algorithm |
| Closing | CTA + Q&A | CTA + recap + callback + Q&A |
| Backup slides | "Method ordering and Gradle" | 14 backup slides for Q&A |

**20-min talk migration needed:** swap `cloud-sdk-java` → `commons-collections` for D0+D1. Same `copy-in-db.sh` pattern; add `make-change-commons.sh`. For D0, start live, fade to asciinema after ~30s so it doesn't eat 5 of the 20 minutes — unlike the 60-min version where the full wait is intentional.

---

## Deliberately Omitted

The codebase has 34 Maven goals and 80+ configuration properties. The following are **not** in the
main deck or backup slides — they're too niche for a conference audience. If the builder is tempted
to add them, this list explains why they're left out.

| Feature | Why omitted |
|---------|-------------|
| `dump` / `export-json` goals | Data export for tooling integration — not user-facing enough for a talk. |
| `instrument` / `restore-instrumentation` goals | Offline bytecode instrumentation mode — niche use case (standalone agent without Maven). |
| `reactor-order` goal | Suggests which Maven modules to build first — useful but hard to demo visually. |
| `aggregate` / `compact` goals | Multi-module index maintenance — operational detail, not a feature pitch. |
| `metrics` goal (standalone) | APFD on command line — already shown via dashboard and BenchmarkChart. |
| `coverage` goal | Identifies least-tested classes — useful but overlaps with dashboard's coverage treemap. |
| `@GuardedBy` annotation | Documents synchronization guards — concurrency utility, not test-ordering related. |
| Incremental learn (`alwaysLearn`) | Config property for keeping index fresh without dedicated learn runs — too granular. |
| EMA decay constants | Scoring internals — the 11-signal table covers the concept without implementation detail. |
| LZ4 vs GZIP compression choice | Index compression option — operational config, not interesting on stage. |
| Legacy property aliases | Backward compatibility layer — internal concern. |
| Greedy set-cover diversity algorithm | Selection internals — mentioned implicitly via `orderByScoreAndDiversity` but not worth a dedicated slide. |

**Rule of thumb:** if a feature requires explaining a configuration property to make it interesting, it belongs in documentation, not in a talk. The talk should make the audience *want* to read the docs.
