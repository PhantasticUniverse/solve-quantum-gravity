# Mutation replay

The catalogue has 80 single-edit trials in the three mathematical helpers. Each row gives a unique literal search and replacement, numbered in order within its module. C01–C22 cover compression, spectral cut endpoints, leakage and the moving form. P01–P20 cover both sharp bounds, phases and the norm. M01–M27 cover oscillator strengths, flag branches, tilt, resolvents and area normalization.

The 11 Round 1 referee edits are appended within each module. The IDs below preserve the referee's original labels and the executable catalogue's numbering.

| Catalogue | Referee | Change |
|---|---|---|
| C23, C24 | K01, K02 | Exclude the zero level or truncate the comparison budget to an integer. |
| C25, C26 | K03, K17 | Transpose or conjugate the clock in the form difference. These are distinct source edits with the same action on a Hermitian clock. |
| C27, C28 | K05, K07 | Diagonalize the transposed clock or conjugate the overlaps in the tail projection. |
| P21, P22 | P01, P02 | Omit the brightness check for the minimum reading or the reading-cap check for maximum brightness. |
| P23, P24 | P03, P16 | Omit the leakage check for the minimum dark defect or the plane extremizer. |
| M28 | M10 | Cap each occupation number at three. |

Run this block from the repository root with its Python audit environment active. It checks a clean baseline, isolates each fault, enforces a 60-second timeout per pytest invocation, and reports a kill only on a failing test assertion. An unexpected pass, timeout, or exception-only failure aborts the replay. Temporary copies are removed on exit.

```json
{
  "compactness": [
    ["budget = (threshold + shift) / slope","budget = (threshold - shift) / slope"],
    ["budget = (threshold + shift) / slope","budget = threshold + shift / slope"],
    ["0 <= level <= budget","0 <= level < budget"],
    ["0 <= level <= budget","level <= budget"],
    ["embedding.conj().T @ confiner","embedding.T @ confiner"],
    ["clock + shift * np.eye","clock - shift * np.eye"],
    ["- slope * pulled_back","- pulled_back / slope"],
    ["np.linalg.eigvalsh(difference)[0]","np.linalg.eigvalsh(difference)[-1]"],
    ["energies >= 0","energies > 0"],
    ["energies <= threshold","energies < threshold"],
    ["levels >= 0","levels > 0"],
    ["levels <= cutoff","levels < cutoff"],
    ["core.conj().T @ accepted","core.T @ accepted"],
    ["np.abs(overlaps) ** 2","np.abs(overlaps)"],
    ["ord=2) ** 2","ord='fro') ** 2"],
    ["ord=2) ** 2","ord=2)"],
    ["(budget - ground) / (first_omitted - ground)","budget / (first_omitted - ground)"],
    ["min(1, (budget - ground) / (first_omitted - ground))","(budget - ground) / (first_omitted - ground)"],
    ["[core_amplitude, sp.I * tail_amplitude]","[core_amplitude, -sp.I * tail_amplitude]"],
    ["[sp.I * tail_amplitude, core_amplitude]","[-sp.I * tail_amplitude, core_amplitude]"],
    ["penalty * (high * high.H)","(penalty + threshold) * (high * high.H)"],
    ["threshold * (low * low.H)","threshold * (low * low.T)"],
    ["sum(0 <= level <= budget","sum(0 < level <= budget"],
    ["(threshold + shift) / slope","(threshold + shift) // slope"],
    ["difference = clock + shift","difference = clock.T + shift"],
    ["difference = clock + shift","difference = clock.conj() + shift"],
    ["np.linalg.eigh(clock)","np.linalg.eigh(clock.T)"],
    ["tail = accepted - core @ overlaps","tail = accepted - core @ overlaps.conj()"]
  ],
  "pincer": [
    ["if brightness <= leakage:","if brightness <= min(1., 1.2 * leakage):"],
    ["sqrt(brightness * (1 - leakage)) +","sqrt(brightness * (1 - leakage / 2)) +"],
    ["sqrt((1 - brightness) * leakage)","sqrt((1 - brightness)**2 * leakage)"],
    ["((brightness - leakage) / denominator) ** 2","(brightness - leakage) / denominator"],
    ["sqrt(leakage * (1 - reading_cap)) +","sqrt(leakage * (1 - reading_cap / 2)) +"],
    ["sqrt((1 - leakage) * reading_cap)) ** 2","sqrt((1 - leakage) * reading_cap))"],
    ["return 1.0","return 1.0 - leakage / 3"],
    ["bright = sqrt((1 - leakage) * (1 - reading_cap))","bright = sqrt(1 - leakage) * (1 - reading_cap)"],
    ["dark = sqrt(leakage * reading_cap)","dark = leakage * reading_cap"],
    ["(((1 - leakage) - reading_cap) / (bright + dark)) ** 2","(((1 - leakage) - reading_cap / 2) / (bright + dark)) ** 2"],
    ["basis.conj().T @ effect @ basis","basis.T @ effect @ basis"],
    ["eigvalsh(compressed)[0]","eigvalsh(compressed)[-1]"],
    ["np.eye(len(effect)) - effect","np.eye(len(effect)) - 0.5 * effect"],
    ["eigenvectors.conj().T @ basis","eigenvectors.T @ basis"],
    ["np.linalg.norm(dark_coordinates, ord=2)","np.linalg.norm(dark_coordinates, ord='fro')"],
    ["used = min(brightness, leakage)","used = leakage"],
    ["np.exp(1j * phase)","np.exp(-1j * phase)"],
    ["-rotation * sqrt(1 - brightness)","rotation * sqrt(1 - brightness)"],
    ["rotation * sqrt(used)","rotation.conjugate() * sqrt(used)"],
    ["np.outer(bright_vector, bright_vector.conj())","np.outer(bright_vector.conj(), bright_vector)"],
    ["_probabilities(brightness, leakage)\n    if brightness <= leakage:","_probabilities(leakage)\n    if brightness <= leakage:"],
    ["_probabilities(leakage, reading_cap)\n    if reading_cap >= 1 - leakage:\n        return 1.0","_probabilities(leakage)\n    if reading_cap >= 1 - leakage:\n        return 1.0"],
    ["_probabilities(leakage, reading_cap)\n    if reading_cap >= 1 - leakage:\n        return 0.0","_probabilities(reading_cap)\n    if reading_cap >= 1 - leakage:\n        return 0.0"],
    ["_probabilities(brightness, leakage)\n    used = min(brightness, leakage)","_probabilities(brightness)\n    used = min(brightness, leakage)"]
  ],
  "models": [
    ["(j + 2)","(j + 1)"],
    ["enumerate(occupation, 1)","enumerate(occupation, 2)"],
    ["m * m, 4","m * m, 8"],
    ["m * m, 4","m * (m + 1), 4"],
    ["occupation[:m]","occupation[:m+1]"],
    ["2 * sum","3 * sum"],
    [")), 16)",")), 8)"],
    ["    if flag == 0:\n        return energy + focusing_energy(m, occupation)","    if flag == 1:\n        return energy + focusing_energy(m, occupation)"],
    ["energy + h","energy + h / 2"],
    ["energy + flag + 2","energy + flag + 3"],
    ["(1 - slack) / h","(1 + slack) / h"],
    ["h * (1 - outside_mass)","h * outside_mass"],
    ["/ slack","/ (2 * slack)"],
    ["energy + 1","energy + 2"],
    ["energy + orthogonal_cost","energy + orthogonal_cost / 2"],
    ["flag == m + 1","flag == m + 2"],
    ["flag == m:","flag == m + 1:"],
    ["energy + 2 + focusing_energy","energy + 1 + focusing_energy"],
    ["(1 - ratio**2)","(1 - ratio)"],
    ["(2 * m)","(2 * m + 1)"],
    ["(3 + focusing_energy","(2 + focusing_energy"],
    ["bright_resolvent**2","bright_resolvent"],
    ["/ k","/ (k*k)"],
    ["k_max * (beta * reading + negative_remainder)","(k_max - 1) * (beta * reading + negative_remainder)"],
    ["beta * reading + negative_remainder","beta * reading - negative_remainder"],
    ["beta * reading + negative_remainder","4 * reading + negative_remainder"],
    ["beta * reading + negative_remainder","beta + negative_remainder"],
    ["(j + 2) * number for","(j + 2) * min(number, 3) for"]
  ]
}
```

```sh
python - <<'PY'
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

suite = Path("audits/25-j05-compactness-vs-spectral-escape").resolve(strict=True)
doc = (suite / "MUTATION_AUDIT.md").read_text()
catalogue = json.loads(doc.split("```json\n", 1)[1].split("\n```", 1)[0])
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
           OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
for key in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    env.pop(key, None)
command = [sys.executable, "-I", "-B", "-m", "pytest", "-q", "--tb=short",
           "--noconftest", "-p", "no:cacheprovider", "-W", "error"]

def pytest(path, target):
    return subprocess.run(command + [target], cwd=path, env=env, timeout=60,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

def replay(case):
    label, module, old, new = case
    with tempfile.TemporaryDirectory(prefix="j05-mutant-") as scratch:
        path = Path(scratch)
        for source in suite.glob("*.py"):
            shutil.copyfile(source, path / source.name)
        helper = path / (module + ".py")
        original = helper.read_text()
        if original.count(old) != 1:
            raise ValueError(f"{label} needs one unique anchor")
        mutated = original.replace(old, new, 1)
        syntax = ast.dump(ast.parse(mutated))
        if syntax == ast.dump(ast.parse(original)):
            raise ValueError(f"{label} changed only formatting")
        helper.write_text(mutated)
        result = pytest(path, "test_" + module + ".py")
        # Require an actual test assertion. Collection failures, numerical
        # exceptions alone, crashes, timeouts and unexpected passes are errors.
        if result.returncode != 1 or not re.search(r"^E\s+(?:assert\b|AssertionError\b)", result.stdout, re.M):
            raise RuntimeError(f"{label} failed to produce an assertion kill\n{result.stdout}")
        return label, module, syntax

with tempfile.TemporaryDirectory(prefix="j05-baseline-") as workspace:
    for source in suite.glob("*.py"):
        shutil.copyfile(source, Path(workspace) / source.name)
    baseline = pytest(workspace, ".")
    if baseline.returncode or "skipped" in baseline.stdout:
        raise RuntimeError(baseline.stdout)
    print("Baseline:", baseline.stdout.strip().splitlines()[-1])

assert set(catalogue) == {p.stem for p in suite.glob("*.py") if not p.name.startswith("test_")}
cases = [(module[0].upper() + f"{i:02}", module, old, new)
         for module, edits in catalogue.items() for i, (old, new) in enumerate(edits, 1)]
seen = set()
with ThreadPoolExecutor(max_workers=3) as pool:
    for label, module, syntax in pool.map(replay, cases):
        assert (module, syntax) not in seen, label
        seen.add((module, syntax))
        print(label, "assertion-killed", flush=True)
print(f"{len(seen)}/{len(cases)} assertion-killed")
PY
```

The baseline passed all 15 tests. All 28 compactness, 24 pincer and 28 model mutants failed by assertion (80/80).
