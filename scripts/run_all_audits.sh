#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

echo "========================================================================"
echo "1. Validating Campaign 001 Claims, Siphon, Tasks & Graveyard"
echo "========================================================================"
python3 "$ROOT_DIR/scripts/validate_claims.py"

echo ""
echo "========================================================================"
echo "2. Building Audit 01 (Lean 4.36.0) & Verifying Standard-Only Axioms"
echo "========================================================================"
(
  cd "$ROOT_DIR/audits/01-sec52-finite-dim-lean"
  lake build
  AXIOM_OUT="$(lake env lean --stdin <<'EOF'
import Sec52Audit
#print axioms Sec52Audit.eq_D25_variance_bound
#print axioms Sec52Audit.eq_538_cycle_amplitude_nonpositive
#print axioms Sec52Audit.conditional_finite_dim_if_unconditional_convergence
#print axioms Sec52Audit.one_line_finiteness_from_trace_bound
#print axioms Sec52Audit.paired_exhaustion_covers_all
#print axioms Sec52Audit.paired_exhaustion_exact_positive
#print axioms Sec52Audit.cycle5_covers_all
#print axioms Sec52Audit.cycle5_disjoint
#print axioms Sec52Audit.cycle5_union_negative
#print axioms Sec52Audit.opposite_signs_on_same_basis
EOF
)"
  echo "$AXIOM_OUT"
  if echo "$AXIOM_OUT" | grep -q "sorryAx"; then
    echo "ERROR: sorryAx detected!" >&2
    exit 1
  fi
)

echo ""
echo "========================================================================"
echo "3. Running Audit 02 (Section 5.1 Noncommuting Clock Bound) + Pytest"
echo "========================================================================"
python3 "$ROOT_DIR/audits/02-sec51-clock-bound-hardy/clock_domain_audit.py"
pytest -q "$ROOT_DIR/audits/02-sec51-clock-bound-hardy/test_clock_domain_audit.py"

echo ""
echo "========================================================================"
echo "4. Running Audit 03 (Symbolic & High-Precision Checks)"
echo "========================================================================"
python3 "$ROOT_DIR/audits/03-symbolic-checks/symbolic_checks.py"

echo ""
echo "========================================================================"
echo "5. Building Static Site (site/) & Checking Artifacts"
echo "========================================================================"
python3 "$ROOT_DIR/scripts/build_site.py"
for f in site/index.html site/join.txt site/CNAME site/api/claims.json site/api/tasks.json site/api/graveyard.json site/assets/styles.css site/assets/app.js; do
  test -s "$ROOT_DIR/$f" || { echo "Missing or empty build output: $f" >&2; exit 1; }
done
echo "All site artifacts present and non-empty."

echo ""
echo "========================================================================"
echo "ALL AUDITS & SITE BUILD PASSED."
echo "========================================================================"
