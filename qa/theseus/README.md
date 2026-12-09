# Theseus Freehand QA playground

Related: TeaShaman-cyber/theseus-model-usage-lab#38 (QA), #30 (reviewer research).
Baseline upstream microsoft/FreeHand 114545c3dfeaaa4c89a002c44178c88658ffd7d1 (0.1.4).
The separate audit PR #1 restores precisely the original tree from an artificial base missing 11 runtime files. It is not a patch and must not be merged. Its head is c0ed16aca3cdb95fdde02c61b80bb72f8a535e63. All work remains on our own fork; no upstream issue, review or PR is submitted.

## Baseline measurements

- Original published checks successful at baseline (readback preserved).
- Python 3.14.10, uv 0.13.7, locked dev dependencies; Pyflakes 4.0.3 clean; Node 22.23.5 syntax clean; ShellCheck 0.11.0 clean on install.sh, runtime/run.sh and desktop/scripts/bundle-cli.sh. Ruff 0.17.6 installed profile 159 diagnostics; Biome 2.6.6 default lint on 22 JS files: 56 errors, 67 warnings, 73 infos. Diagnostics are not proven defects.
- Full local core 2189 tests: 2182 passed, 1 failed, 6 skipped (browser 452 excluded). First launch failed because stripped environment lacked USER; corrected launch used explicit Node 22 path. The failed limits test's fake PATH/home does not isolate find_codex's /usr/local/bin fallback. Confirmed actual host CLI selected; classify as test-isolation defect, not product installation defect. No live model inference. Full raw JUnit retained locally; compact extracted counts and nonpassing cases recorded here.
- Focused coverage run 297 passed/1 skip (optional Harbor missing), seven runtime/provider/calltrace/compaction/fault test modules. Coverage 7.13.5, branch + subprocess enabled. Scope is selected tests, NOT full-core coverage. Copied runtime under temporary sessions is not necessarily mapped to original paths; avoid attributing missing coverage to actual untested code without confirming mapping. CRAP uses Crapper commit fdd0c01387e4211c74b23c2cdd11c06d90883838 and existing Session Search donor score_function at b2bc3775e6be7c7b051af284099755d5c82eaf92, exact donor hash retained. 1109 Python units, 7 unknown, 302 above advisory 30. Runtime 282 units, 40 above 30; branch preferred, line fallback. No basis-path coverage claim. No JS CRAP or mutation score yet.
- Protocol witness demonstrates completed status for stop without DONE/usage; DONE without finish; malformed JSON frame skipped; and missing usage with configured tariff yields cost_known=true / $0. Complete stream without usage is not proof of zero cost. Strict DONE policy is provider-dependent; distinguish our research contract from general protocol bug. Duplicate dictionary keys 9, differing values 2; no UI behavior impact asserted.
- Newer upstream main ee2e106f0b998cc4c8ed27fa0615e4aa757686af inspected at baseline QA; providers.py byte-identical to baseline, agent.py changed automatic compaction fallback behavior. Do not mix revisions in comparisons.
- Sonar project not onboarded, CodeRabbit repository not connected, GitHub Codex review requested separately on #1. CodeQL and mutation testing pending. No new cloud credentials or reviewer authorizations changed.

## Reproduce

From the exact baseline source tree:
```sh
uv sync --locked --extra dev --python 3.14
uv run --no-sync pyflakes src tests .github/scripts
for f in desktop/*.js src/freehand/web/*.js; do node --check "$f"; done
uv pip install --python .venv/bin/python 'coverage==7.13.5' 'tree-sitter==0.27.0' 'tree-sitter-language-pack==1.28.0' 'crapper @ git+https://github.com/unclebob/crapper.git@fdd0c01387e4211c74b23c2cdd11c06d90883838'
```
Run in an isolated test environment (no provider credentials), fresh output directory and Node 22. Full core uses upstream .github/scripts/ci.py parallel --shards 3 -- .venv/bin/python -m pytest -q --suite=core. Focused coverage uses coverage run with retained coverage.ini and pytest tests/test_providers.py tests/test_provider_http.py tests/test_provider_conformance.py tests/test_runtime.py tests/test_calltrace.py tests/test_compaction.py tests/test_upstream_faults.py --suite=core; combine and export LCOV/JSON. Protocol witness: .venv/bin/python -B qa/theseus/evidence/20261210/protocol_witness.py (cwd repository root). CRAP calculation: parse LCOV, enumerate tracked src/freehand/**/*.py with Crapper functions_in_file('python', text, path, cwd), apply pinned donor score_function(function, coverage.get(path)). Preserve exact source pins and denominator; no silent normalization or merging of measurements. Ruff diagnostic filenames normalized to repo-relative when recording; full original retained locally. JUnit summaries derived from original local records. The checksums cover the selected exported evidence, not the entire test environment.

No changes to upstream product behavior. This branch is separate from the audit PR. Do not merge the synthetic base or publish upstream without separate authorization.
