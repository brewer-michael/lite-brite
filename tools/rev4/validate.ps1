# Validates revision 4 in a disposable Docker container (nothing is installed on the host):
#   1. tools/rev4/check.py      nets, shorts, holes, jumpers and case routes against the schematic
#   2. render.py, case_wiring.py regenerated from the model and compared with docs/rev4/*.svg
#   3. rsvg-convert              both SVGs render; PNGs land in $Out for a look
#   4. ngspice tools/rev4/power.cir  cell current, protection-MOSFET drop, rail and XIAO 5V at peak load
# The image is removed afterwards if it wasn't already on the machine.
#
#   pwsh tools/rev4/validate.ps1 [-Out <folder for PNGs and the log>]
param([string]$Out = (Join-Path $env:TEMP 'lite-brite-rev4-validate'))
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
New-Item -ItemType Directory -Force $Out | Out-Null
$img = 'python:3.12-slim'
docker image inspect $img 2>$null | Out-Null; $had = $LASTEXITCODE -eq 0
$script = @'
set -e
apt-get update -qq >/dev/null
apt-get install -y -qq --no-install-recommends ngspice librsvg2-bin fonts-dejavu-core >/dev/null 2>&1
mkdir -p /tmp/repo/tools /tmp/repo/docs/rev4 && cp -a /repo/tools/rev4 /tmp/repo/tools/ && cd /tmp/repo
echo "== 1. netlist and case-route check"
python -X utf8 tools/rev4/check.py
echo "== 2. regenerate the sheets and compare"
python -X utf8 tools/rev4/render.py >/dev/null && python -X utf8 tools/rev4/case_wiring.py >/dev/null
for f in backplate-rev4.svg case-wiring-rev4.svg; do
  if cmp -s docs/rev4/$f /repo/docs/rev4/$f; then echo "PASS $f matches the checked model"; else echo "FAIL $f differs from the model"; exit 1; fi
done
echo "== 3. render"
rsvg-convert -z 1 -o /out/backplate-rev4.png docs/rev4/backplate-rev4.svg
rsvg-convert -z 1 -o /out/case-wiring-rev4.png docs/rev4/case-wiring-rev4.svg
echo "PASS both sheets render"
echo "== 4. ngspice power path"
ngspice -b tools/rev4/power.cir 2>/dev/null | grep '^RESULT' | tee /tmp/spice.txt
python3 - <<'PY'
r = {l.split()[1]: float(l.split()[2]) for l in open('/tmp/spice.txt')}
checks = [
    ("peak cell current <= 1.5 A (PKCELL continuous)", r["icell_max"] <= 1.5, f'{r["icell_max"]:.3f} A'),
    ("protection drop < 120 mV (DW01A minimum trip)", r["vfet_max"] < 0.120, f'{r["vfet_max"]*1000:.0f} mV'),
    ("T+ rail >= 3.0 V at the panel and MiniBoost", r["vtp_min"] >= 3.0, f'{r["vtp_min"]:.3f} V'),
    ("XIAO 5V pin >= 4.4 V at its peak draw", r["vx5_min"] >= 4.4, f'{r["vx5_min"]:.3f} V'),
]
bad = 0
for name, ok, val in checks:
    print(("PASS " if ok else "FAIL ") + name + ": " + val)
    bad += not ok
print(f'cell current at 3.80 V: {r["icell_380"]:.3f} A, at 4.20 V: {r["icell_420"]:.3f} A')
raise SystemExit(bad)
PY
'@ -replace "`r", ''
try {
  docker run --rm --name lite-brite-rev4-validate `
    --mount "type=bind,source=$repo,target=/repo,readonly" `
    --mount "type=bind,source=$Out,target=/out" $img sh -c $script 2>&1 | Tee-Object (Join-Path $Out 'validate.log')
  $status = $LASTEXITCODE
} finally {
  if (-not $had) { docker image inspect $img 2>$null | Out-Null; if ($LASTEXITCODE -eq 0) { docker image rm $img | Out-Null } }
}
exit $status
