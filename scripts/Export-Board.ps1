param(
    [Parameter(Mandatory)] [string] $BoardFile,
    [Parameter(Mandatory)] [ValidatePattern('^[a-z0-9][a-z0-9-]*$')] [string] $BoardId,
    [Parameter(Mandatory)] [string] $KiCadCli,
    [Parameter(Mandatory)] [string] $Python
)
$ErrorActionPreference = 'Stop'
$board = (Resolve-Path -LiteralPath $BoardFile).Path
$raw = Join-Path ([IO.Path]::GetTempPath()) ('pcb-workbench-' + [Guid]::NewGuid().ToString('N') + '.glb')
$dest = Join-Path $PSScriptRoot "../viewer/models/$BoardId.glb"
try {
    & $KiCadCli pcb export glb --force --cut-vias-in-body --include-pads --include-silkscreen --include-soldermask --include-tracks --include-zones --include-inner-copper -o $raw $board
    if ($LASTEXITCODE -ne 0) { throw 'KiCad GLB export failed.' }
    & $Python (Join-Path $PSScriptRoot 'optimize-glb.py') $raw $dest
    if ($LASTEXITCODE -ne 0) { throw 'GLB optimization failed.' }
} finally {
    if (Test-Path -LiteralPath $raw) { Remove-Item -LiteralPath $raw }
}
