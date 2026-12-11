# Fix Failing ITs and Publish 0.1.0 to Maven Central

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix the two IT test failures blocking the v0.1.0 release CI, then trigger CI to publish to Maven Central.

**Architecture:** Two independent test-only bug fixes, then a git push to ensure HEAD matches the tag or a new tag is cut for the fixed code. The release workflow (`release.yml`) fires on tag pushes and publishes via `mvn deploy -Prelease` to OSSRH/Maven Central.

**Tech Stack:** Java 17+, Maven, JUnit 5, GitHub Actions, OSSRH/Maven Central

---

## Background

The `v0.1.0` tag exists at commit `958d0f53`. CI was triggered by that tag and failed on the `Plugin integration tests` step (JDK 21, 25, 26). There are two failing test classes in `test-order-maven-plugin`:

1. **`NestedTieredWorkflowIT.tieredSelectAndRunTierHandleNestedClass`** — `StringIndexOutOfBoundsException: Range [0, -1) out of bounds for length 41`  
   Cause: `NESTED_TEST = "com.myapp.ValidatorParameterizedClassTest"` has no `$` inner-class separator, so `NESTED_TEST.indexOf('$')` returns `-1`, and `NESTED_TEST.substring(0, -1)` throws.  
   The branch `if (tierWithNested == 1)` was intended for inner-class names like `Outer$Inner` but fires here too because the outer-class string is also in tier 1 output.

2. **`MLPredictorWorkflowIT`** (3 test methods all fail) — Two root causes:  
   a. Path mismatch: test expects `.test-order/ml/history.lz4` but code writes `.test-order/ml-history/history.lz4` (via `resolveMLHistoryDir()` which returns `ctx.resolveBaseDir().resolve("ml-history")`).  
   b. Wrong count: `EXPECTED_TEST_CLASSES = 7` but `samples/sample-basic` has 28 `com.myapp` test classes recorded per ML run (the test was authored with a stale constant).

Both bugs are in test code only. No production code changes needed.

---

## File Map

- **Modify:** `test-order-maven-plugin/src/test/java/me/bechberger/testorder/maven/it/NestedTieredWorkflowIT.java`
- **Modify:** `test-order-maven-plugin/src/test/java/me/bechberger/testorder/maven/it/MLPredictorWorkflowIT.java`

---

### Task 1: Fix `NestedTieredWorkflowIT` — guard `indexOf('$')` return value

The test checks that when `NESTED_TEST` is in tier 1, the output contains the outer class name. For an actual inner class `Outer$Inner`, the outer name is `substring(0, indexOf('$'))`. But `NESTED_TEST = "com.myapp.ValidatorParameterizedClassTest"` has no `$`, so it IS the outer class name already. Guard with a ternary.

**Files:**
- Modify: `test-order-maven-plugin/src/test/java/me/bechberger/testorder/maven/it/NestedTieredWorkflowIT.java:98`

- [ ] **Step 1: Read the current line**

Open `NestedTieredWorkflowIT.java` and confirm line ~98 reads:
```java
assertThat(select.output()).contains(NESTED_TEST.substring(0, NESTED_TEST.indexOf('$')));
```

- [ ] **Step 2: Apply the fix**

Replace that line with:
```java
String outerName = NESTED_TEST.contains("$")
    ? NESTED_TEST.substring(0, NESTED_TEST.indexOf('$'))
    : NESTED_TEST;
assertThat(select.output()).contains(outerName);
```

- [ ] **Step 3: Verify spotless formatting**

Run:
```bash
mvn -B -ntp spotless:apply -pl test-order-maven-plugin -q
```
Expected: exits 0, no diff.

- [ ] **Step 4: Commit**

```bash
git add test-order-maven-plugin/src/test/java/me/bechberger/testorder/maven/it/NestedTieredWorkflowIT.java
git commit -m "fix(test): guard indexOf('\$') in tieredSelectAndRunTierHandleNestedClass"
```

---

### Task 2: Fix `MLPredictorWorkflowIT` — correct path and expected count

Two changes to the same file:
- `historyFile` path: `.test-order/ml/history.lz4` → `.test-order/ml-history/history.lz4`
- `EXPECTED_TEST_CLASSES`: `7` → `28` (actual number of test classes recorded by ML in sample-basic)

**Files:**
- Modify: `test-order-maven-plugin/src/test/java/me/bechberger/testorder/maven/it/MLPredictorWorkflowIT.java`

- [ ] **Step 1: Fix the history path**

Find line ~73:
```java
Path historyFile = project.path(".test-order/ml/history.lz4");
```
Replace with:
```java
Path historyFile = project.path(".test-order/ml-history/history.lz4");
```

- [ ] **Step 2: Fix EXPECTED_TEST_CLASSES**

Find line ~39:
```java
private static final int EXPECTED_TEST_CLASSES = 7;
```
Replace with:
```java
private static final int EXPECTED_TEST_CLASSES = 28;
```

- [ ] **Step 3: Apply spotless**

```bash
mvn -B -ntp spotless:apply -pl test-order-maven-plugin -q
```

- [ ] **Step 4: Commit**

```bash
git add test-order-maven-plugin/src/test/java/me/bechberger/testorder/maven/it/MLPredictorWorkflowIT.java
git commit -m "fix(test): correct ML history path and expected test class count in MLPredictorWorkflowIT"
```

---

### Task 3: Push fixes and re-tag for CI release

The `v0.1.0` tag points to `958d0f53` (before these fixes). To trigger CI and publish, we need to move to 0.1.1 or re-cut the tag. The cleanest approach per the `release.yml` workflow is to push the commits and create a new `v0.1.1` version tag — the workflow publishes whatever version is in `pom.xml`.

**Important:** Before doing this, confirm with the user whether to:  
- (A) Bump version to `0.1.1`, re-tag, and push  
- (B) Delete and re-push the `v0.1.0` tag (destructive — GitHub release already exists)  
- (C) Skip publish; the user handles the tag manually

- [ ] **Step 1: Push the fix commits to main**

```bash
git push origin main
```
Expected: `main` branch updated on GitHub.

- [ ] **Step 2: Decide on version bump (ask user)**

Ask: "Should I bump the version to `0.1.1` and create a `v0.1.1` tag, or do you want to handle the tag/version yourself?"

If bumping to `0.1.1`:

- [ ] **Step 3: Bump pom.xml version to 0.1.1**

In the root `pom.xml` and all child modules, change `<version>0.1.0</version>` to `<version>0.1.1</version>`. Use:

```bash
mvn -B -ntp versions:set -DnewVersion=0.1.1 -DprocessAllModules=true -DgenerateBackupPoms=false
cd test-order-gradle-plugin && sed -i 's/version = "0.1.0"/version = "0.1.1"/' build.gradle.kts
cd ..
```

Then verify:
```bash
grep -r "0\.1\.0" pom.xml */pom.xml test-order-gradle-plugin/build.gradle.kts
```
Expected: no hits (all updated).

- [ ] **Step 4: Run unit tests locally to confirm no regressions**

```bash
mvn -B -ntp test -q
```
Expected: `BUILD SUCCESS`.

- [ ] **Step 5: Commit version bump**

```bash
git add -A
git commit -m "chore: release 0.1.1"
```

- [ ] **Step 6: Push commits and tag**

```bash
git push origin main
git tag v0.1.1
git push origin v0.1.1
```
Expected: GitHub Actions `Release` workflow triggers and passes `full-tests`, `full-tests-gradle`, `maven-version-compat`, then `publish`.

- [ ] **Step 7: Verify CI**

```bash
gh run list --workflow=release.yml --limit 3
```
Expected: a new run in `in_progress` or `completed / success` state.

- [ ] **Step 8: Confirm Maven Central publication**

After CI completes (typically 30–45 min total), check:
```bash
curl -s "https://search.maven.org/solrsearch/select?q=g:me.bechberger+AND+a:test-order-maven-plugin&rows=1&wt=json" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['response']['docs'])"
```
Expected: `latestVersion` = `0.1.1` (or `0.1.0` if version unchanged).

---

## Notes

- The `publish` job in `release.yml` requires secrets `OSSRH_USERNAME`, `OSSRH_TOKEN`, `GPG_PASSPHRASE`, and `GPG_PRIVATE_KEY` to be set on the repo. If they are missing the publish job will fail — confirm with repo owner.
- Maven Central propagation can take 10–30 minutes after the publish job succeeds.
- If user chooses option (B) (re-push `v0.1.0`): `git tag -d v0.1.0 && git push origin :refs/tags/v0.1.0 && git tag v0.1.0 && git push origin v0.1.0` — but this is destructive and requires the existing GitHub Release to be deleted first.
