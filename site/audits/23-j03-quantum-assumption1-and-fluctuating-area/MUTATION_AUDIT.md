# Audit 23 mutation replay

The baseline passed all 18 tests with warnings treated as errors. The witnesses detected **110/110** catalogue trials in fresh copies of the affected helper and test module. Astra contributed 69 trials, Opus contributed 39 in Round 1, and Round 2 added two mixed-spacing guard checks. The original slates share 17 pairs of identical mutated syntax trees. The total counts each trial separately and excludes equivalent controls. [Round 1 report](https://github.com/PhantasticUniverse/solve-quantum-gravity/pull/52#issuecomment-7342201690) · [Round 2 report](https://github.com/PhantasticUniverse/solve-quantum-gravity/pull/52#issuecomment-7342996642)

| Helper | Astra detected | Opus detected |
|---|---:|---:|
| `area_model.py` | 16/16 | 10/10 |
| `ordering.py` | 15/15 | 8/8 |
| `boundary_kernel.py` | 12/12 | 7/7 |
| `chiral_clock.py` | 26/26 | 16/16 |
| **Total** | **69/69** | **41/41** |

M06, M34 and M35 survived at `a274eea`. The revised tests detect negative spectral mass below the cutoff and silent acceptance of a float ground or spacing. F4 and F5 survived at `f3296cc` because each checked only one spacing. With threshold 3/10, ground 0 and two exact spacings of 1/10, there are ten states. Making just the unchecked spacing a float gave nine under F4 and six under F5. Each new case requires a `TypeError`.

Each catalogue trial failed at least one witness assertion. M26 failed two assertions and also raised a `LinAlgError` in a third test. Collection failures, import errors, timeouts and setup failures receive no credit.

## Single-expression edits

Each row replaces the indicated substring once on the specified helper line at `a274eea`. A01–A69 reproduce the original Astra edits. M01–M39 and F4–F5 use Opus's identifiers from the two reviews. Each trial runs the same revised witnesses.

| Trial | Module and line | Original | Replacement |
|---|---|---|---|
| A01 | area_model:9 | `sp.I * hbar * sp.diff(wave, k)` | `-sp.I * hbar * sp.diff(wave, k)` |
| A02 | area_model:9 | `potential * wave / 2` | `potential * wave` |
| A03 | area_model:14 | `sp.sqrt(strength / k)` | `sp.sqrt(strength * k)` |
| A04 | area_model:15 | `- k * sp.diff(potential, q)` | `+ k * sp.diff(potential, q)` |
| A05 | area_model:16 | `scale * q * wave` | `q * wave` |
| A06 | area_model:21 | `n_tests**2` | `n_tests` |
| A07 | area_model:21 | `(4 * solid_angle)` | `(2 * solid_angle)` |
| A08 | area_model:26 | `(4 * threshold)` | `(2 * threshold)` |
| A09 | area_model:27 | `max(k_low, cutoff)` | `cutoff` |
| A10 | area_model:28 | `k_high - k_low` | `k_high + k_low` |
| A11 | area_model:33 | `np.sqrt(np.arange(1, dim))` | `np.arange(1, dim)` |
| A12 | area_model:35 | `lower.T - lower` | `lower - lower.T` |
| A13 | area_model:37 | `values**2` | `values` |
| A14 | area_model:37 | `/ (2 * hbar)` | `/ hbar` |
| A15 | area_model:40 | `unitary @ p @ unitary.conj().T` | `unitary.conj().T @ p @ unitary` |
| A16 | area_model:40 | `scale * q, scale *` | `q, scale *` |
| A17 | boundary_kernel:8 | `np.cos(phase) / radius` | `np.cos(phase) * radius` |
| A18 | boundary_kernel:8 | `np.sin(phase) / radius` | `-np.sin(phase) / radius` |
| A19 | boundary_kernel:14 | `radius**(-1.5)` | `radius**(-0.5)` |
| A20 | boundary_kernel:15 | `rotation_rate / np.sqrt(radius)` | `rotation_rate * np.sqrt(radius)` |
| A21 | boundary_kernel:16 | `-scale * c - twist * s` | `-scale * c + twist * s` |
| A22 | boundary_kernel:16 | `-scale * s + twist * c` | `scale * s + twist * c` |
| A23 | boundary_kernel:22 | `cut_strength * (np.outer` | `(cut_strength / 2) * (np.outer` |
| A24 | boundary_kernel:22 | `np.outer(u, v) - np.outer(v, u)` | `np.outer(v, u) - np.outer(u, v)` |
| A25 | boundary_kernel:27 | `np.sqrt(weights)[:, None]` | `weights[:, None]` |
| A26 | boundary_kernel:30 | `triangular[1, 1]` | `triangular[0, 1]` |
| A27 | boundary_kernel:30 | `abs(cut_strength * triangular[0, 0] * triangular[1, 1])` | `cut_strength * abs(triangular[0, 0] * triangular[1, 1])` |
| A28 | boundary_kernel:30 | `cut_strength * triangular[0, 0]` | `cut_strength**2 * triangular[0, 0]` |
| A29 | ordering:8 | `-hbar**2 * (sp.diff(state` | `-hbar * (sp.diff(state` |
| A30 | ordering:8 | `sp.exp(-2*x)*sp.diff(state` | `sp.exp(2*x)*sp.diff(state` |
| A31 | ordering:13 | `density = sp.exp(x)` | `density = sp.exp(2*x)` |
| A32 | ordering:14 | `state / sp.sqrt(density)` | `state * sp.sqrt(density)` |
| A33 | ordering:15 | `flux_x = density *` | `flux_x =` |
| A34 | ordering:16 | `density * sp.exp(-2*x)` | `density * sp.exp(-x)` |
| A35 | ordering:17 | `/ sp.sqrt(density)` | `/ density` |
| A36 | ordering:25 | `sp.diff(coefficient, q, j)` | `sp.diff(coefficient, q, max(j-1, 0))` |
| A37 | ordering:26 | `/ 2**j` | `/ 3**j` |
| A38 | ordering:26 | `sp.binomial(degree, j)` | `1` |
| A39 | ordering:26 | `(-sp.I*hbar)**degree` | `(sp.I*hbar)**degree` |
| A40 | ordering:32 | `g_third * hbar**2 / 4` | `g_third * hbar**2 / 8` |
| A41 | ordering:32 | `scale + weight` | `scale - weight` |
| A42 | ordering:33 | `commutator = hbar * effective_scale` | `commutator = effective_scale` |
| A43 | ordering:34 | `abs(commutator) / 4` | `commutator / 4` |
| A44 | chiral_clock:12 | `modes * half_angle / np.pi` | `modes * half_angle / (2 * np.pi)` |
| A45 | chiral_clock:11 | `np.sqrt(np.outer(modes, modes))` | `np.outer(modes, modes)` |
| A46 | chiral_clock:13 | `weights * np.sinc(phases[:, None] - phases)` | `np.diag(modes)` |
| A47 | chiral_clock:14 | `weights * np.sinc(phases[:, None] + phases)` | `weights * np.sinc(2 * (phases[:, None] + phases))` |
| A48 | chiral_clock:15 | `np.sinc(phases - 0.5)` | `np.sinc(phases - 1.5)` |
| A49 | chiral_clock:15 | `np.sqrt(modes / 2)` | `np.sqrt(modes / 4)` |
| A50 | chiral_clock:16 | `np.exp(-2 * damping)` | `np.exp(-damping)` |
| A51 | chiral_clock:17 | `np.outer(first_mode, first_mode)` | `np.diag(first_mode**2)` |
| A52 | chiral_clock:17 | `(1 - complement) * np.outer` | `(1 - complement)**2 * np.outer` |
| A53 | chiral_clock:23 | `kinetic = occupation - pair` | `kinetic = occupation - pair / 2` |
| A54 | chiral_clock:24 | `potential = occupation + pair` | `potential = occupation + pair / 2` |
| A55 | chiral_clock:26 | `factor.T @ potential @ factor` | `factor @ potential @ factor.T` |
| A56 | chiral_clock:26 | `np.sqrt(np.linalg.eigvalsh(factor.T @ potential @ factor))` | `np.linalg.eigvalsh(factor.T @ potential @ factor)` |
| A57 | chiral_clock:27 | `np.trace(occupation)) / 2` | `np.trace(occupation)) / 4` |
| A58 | chiral_clock:28 | `hbar * frequencies` | `frequencies` |
| A59 | chiral_clock:35 | `np.vdot(alpha, occupation @ alpha).real` | `(alpha @ occupation @ alpha).real` |
| A60 | chiral_clock:36 | `(alpha @ pair @ alpha).real` | `np.vdot(alpha, pair @ alpha).real` |
| A61 | chiral_clock:37 | `hbar * (kinetic + pairing + offset)` | `hbar * (kinetic + pairing) + offset` |
| A62 | chiral_clock:34 | `pair @ alpha.conj()` | `pair @ alpha` |
| A63 | chiral_clock:38 | `np.sum(pair**2) / 2` | `np.sum(np.diag(pair)**2) / 2` |
| A64 | chiral_clock:38 | `np.sum(pair**2) / 2` | `np.sum(pair**2) / 4` |
| A65 | chiral_clock:39 | `hbar**2 * variance` | `hbar * variance` |
| A66 | chiral_clock:48 | `if budget < 0` | `if budget <= 0` |
| A67 | chiral_clock:51 | `range(1 + int(budget // low))` | `range(int(budget // low))` |
| A68 | chiral_clock:53 | `1 + int(remaining // high)` | `1 + int(remaining // low)` |
| A69 | chiral_clock:46 | `threshold - ground` | `threshold - ground / 2` |
| M01 | area_model:9 | `potential * wave / 2` | `potential * wave / 4` |
| M02 | area_model:15 | `- k * sp.diff(potential, q)` | `+ k * sp.diff(potential, q)` |
| M03 | area_model:14 | `sp.sqrt(strength / k)` | `sp.sqrt(strength) / k` |
| M04 | area_model:21 | `(4 * solid_angle)` | `(2 * solid_angle)` |
| M05 | area_model:26 | `(4 * threshold)` | `(2 * threshold)` |
| M06 | area_model:27 | `max(0, k_high - max(k_low, cutoff))` | `k_high - max(k_low, cutoff)` |
| M07 | area_model:37 | `/ (2 * hbar)` | `/ hbar` |
| M08 | area_model:35 | `lower.T - lower` | `lower - lower.T` |
| M09 | area_model:38 | `(vectors * phases) @ vectors.T` | `(vectors * phases.conj()) @ vectors.T` |
| M10 | area_model:28 | `accepted_length / (k_high - k_low)` | `accepted_length / k_high` |
| M11 | ordering:8 | `sp.exp(-2*x)*sp.diff(state` | `sp.exp(-x)*sp.diff(state` |
| M12 | ordering:14 | `state / sp.sqrt(density)` | `state * sp.sqrt(density)` |
| M13 | ordering:17 | `/ sp.sqrt(density)` | `/ density` |
| M14 | ordering:26 | `/ 2**j` | `/ (-2)**j` |
| M15 | ordering:26 | `(-sp.I*hbar)**degree` | `(sp.I*hbar)**degree` |
| M16 | ordering:32 | `g_third * hbar**2 / 4` | `g_third * hbar**2 / 8` |
| M17 | ordering:34 | `abs(commutator) / 4` | `commutator / 4` |
| M18 | ordering:24 | `range(degree + 1)` | `range(degree)` |
| M19 | boundary_kernel:8 | `np.sin(phase) / radius` | `np.sin(phase) / radius**2` |
| M20 | boundary_kernel:14 | `radius**(-1.5)` | `radius**(-1.49)` |
| M21 | boundary_kernel:15 | `rotation_rate / np.sqrt(radius)` | `rotation_rate * np.sqrt(radius)` |
| M22 | boundary_kernel:16 | `-scale * s + twist * c` | `-scale * s - twist * c` |
| M23 | boundary_kernel:22 | `np.outer(u, v) - np.outer(v, u)` | `np.outer(v, u) - np.outer(u, v)` |
| M24 | boundary_kernel:27 | `np.sqrt(weights)[:, None]` | `weights[:, None]` |
| M25 | boundary_kernel:30 | `abs(cut_strength * triangular[0, 0] * triangular[1, 1])` | `cut_strength * triangular[0, 0] * triangular[1, 1]` |
| M26 | chiral_clock:13 | `np.sinc(phases[:, None] - phases)` | `np.sinc(phases[:, None] + phases)` |
| M27 | chiral_clock:15 | `np.sqrt(modes / 2)` | `(np.sqrt(modes) / 2)` |
| M28 | chiral_clock:15 | `np.sinc(phases + 0.5)` | `np.sinc(phases + 0.4999)` |
| M29 | chiral_clock:16 | `np.exp(-2 * damping)` | `np.exp(-damping)` |
| M30 | chiral_clock:26 | `factor.T @ potential @ factor` | `factor @ potential @ factor.T` |
| M31 | chiral_clock:27 | `np.trace(occupation)) / 2` | `np.trace(potential)) / 2` |
| M32 | chiral_clock:36 | `(alpha @ pair @ alpha).real` | `(alpha @ pair @ alpha.conj()).real` |
| M33 | chiral_clock:38 | `np.sum(pair**2) / 2` | `np.sum(pair**2) / 4` |
| M34 | chiral_clock:44 | `(threshold, ground, *spacings)` | `(threshold, *spacings)` |
| M35 | chiral_clock:44 | `(threshold, ground, *spacings)` | `(threshold, ground)` |
| M36 | chiral_clock:48 | `if budget < 0` | `if budget <= 0` |
| M37 | chiral_clock:52 | `remaining = budget - n * low` | `remaining = budget - n * high` |
| M38 | chiral_clock:37 | `(kinetic + pairing + offset)` | `(kinetic + pairing + 2 * offset)` |
| M39 | chiral_clock:23 | `kinetic = occupation - pair` | `kinetic = occupation + pair` |
| F4 | chiral_clock:44 | `*spacings` | `spacings[0]` |
| F5 | chiral_clock:44 | `*spacings` | `spacings[1]` |

## Reproduce

From the repository root, with its pinned Python requirements installed, run the baseline and the following command. It reads the table above, creates a separate temporary directory per row, runs the helper's test module with a 60-second timeout and prints the failing witness names. `MUTATION_JOBS` controls parallelism. To replay just the two mixed-spacing mutants, add `F4 F5` immediately after the Python command's `-`.

```sh
export PYTHONDONTWRITEBYTECODE=1
python -B -m pytest -q --noconftest -p no:cacheprovider -W error audits/23-j03-quantum-assumption1-and-fluctuating-area
python -B - <<'PY'
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import re
import shutil
import subprocess
import sys

suite = Path(os.environ.get("AUDIT_SUITE", "audits/23-j03-quantum-assumption1-and-fluctuating-area")).resolve()
doc = Path(os.environ.get("MUTATION_CATALOGUE", suite / "MUTATION_AUDIT.md"))
pattern = r"^\| ([AM]\d\d|F[45]) \| (\w+):(\d+) \| `([^`]+)` \| `([^`]+)` \|$"
trials = re.findall(pattern, doc.read_text(), re.M)
assert len(trials) == len({t[0] for t in trials}) == 110
selected = set(sys.argv[1:])
if selected:
    trials = [t for t in trials if t[0] in selected]
    assert len(trials) == len(selected), "unknown trial"
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
           OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", OMP_NUM_THREADS="1")
for key in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    env.pop(key, None)
command = [sys.executable, "-B", "-m", "pytest", "-q", "--noconftest", "-p", "no:cacheprovider", "-W", "error"]

def run(trial):
    label, module, line_number, old, new = trial
    with TemporaryDirectory(prefix=label+"-") as name:
        case = Path(name)
        source = case / (module + ".py")
        lines = (suite / source.name).read_text().splitlines(keepends=True)
        index = int(line_number) - 1
        assert lines[index].count(old) == 1, (label, old)
        lines[index] = lines[index].replace(old, new, 1)
        source.write_text("".join(lines))
        test = "test_" + module + ".py"
        shutil.copyfile(suite / test, case / test)
        result = subprocess.run(command + [test], cwd=case, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
    output = result.stdout
    failed = re.findall(r"^FAILED .*?::(test_\w+)", output, re.M)
    # pytest.raises reports a missing required TypeError as "DID NOT RAISE".
    assertion = re.search(r"^E\s+.*(?:assert |AssertionError|DID NOT RAISE)", output, re.M)
    if result.returncode == 1 and failed and assertion and "ERROR collecting" not in output:
        return label, "KILLED", ",".join(failed)
    if result.returncode == 0:
        return label, "SURVIVED", ""
    raise RuntimeError(f"{label}: unexpected failure\n{output}")

if __name__ == "__main__":
    workers = int(os.environ.get("MUTATION_JOBS", "2"))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = []
        for result in pool.map(run, trials):
            print(*result, flush=True)
            results.append(result)
    if any(status != "KILLED" for _, status, _ in results):
        sys.exit(1)
PY
```
