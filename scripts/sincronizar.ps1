param(
    [string]$Mensaje = '',
    [switch]$SoloPreparar
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$repositoryRoot = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot)).TrimEnd('\', '/')

function Invoke-ProjectGit {
    param([string[]]$GitArguments)
    & git -c pack.threads=1 -c pack.window=0 -c pack.depth=0 -c gc.auto=0 -C $repositoryRoot @GitArguments
    if ($LASTEXITCODE -ne 0) {
        throw ('Fallo Git al ejecutar: ' + ($GitArguments -join ' '))
    }
}

if (-not $SoloPreparar -and [string]::IsNullOrWhiteSpace($Mensaje)) {
    throw 'Indica -Mensaje con el avance realizado o usa -SoloPreparar para revisar sin subir.'
}

$gitRoot = [IO.Path]::GetFullPath([string](Invoke-ProjectGit -GitArguments @('rev-parse', '--show-toplevel'))).TrimEnd('\', '/')
if (-not [string]::Equals($repositoryRoot, $gitRoot, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'El script debe pertenecer a la raiz de este repositorio.'
}
$branchName = [string](Invoke-ProjectGit -GitArguments @('symbolic-ref', '--quiet', '--short', 'HEAD'))
$conflicts = @(Invoke-ProjectGit -GitArguments @('diff', '--name-only', '--diff-filter=U'))
if ($conflicts.Count -gt 0) {
    throw 'Hay conflictos sin resolver. Conservar el trabajo y resolverlos antes de sincronizar.'
}
if (-not $SoloPreparar) {
    Invoke-ProjectGit -GitArguments @('remote', 'get-url', 'origin') | Out-Null
}

$backupPointer = Join-Path $repositoryRoot 'datos/respaldos/ultimo.json'
if (Test-Path -LiteralPath $backupPointer) {
    & python (Join-Path $PSScriptRoot 'base_datos.py') respaldar
    if ($LASTEXITCODE -ne 0) {
        throw 'No se sincronizo: falta completar el respaldo PostgreSQL. Inicia Docker Desktop y revisa el entorno local.'
    }
}

$kubernetesNode = @(& docker ps --filter 'name=^/k3d-inudi-server-0$' --format '{{.ID}}')
if ($kubernetesNode.Count -gt 0) {
    & python -B (Join-Path $PSScriptRoot 'kubernetes_local.py') exportar
    if ($LASTEXITCODE -ne 0) { throw 'No se sincronizo: falta exportar el estado de Kubernetes.' }
}

if ((Test-Path -LiteralPath (Join-Path $repositoryRoot 'config/monitoreo/local.env')) -and -not (Test-Path -LiteralPath (Join-Path $repositoryRoot 'config/cuotas/local.json'))) {
    & python -B (Join-Path $PSScriptRoot 'monitoreo_local.py') exportar
    if ($LASTEXITCODE -ne 0) { throw 'No se sincronizo: falta respaldar el historial de metricas y Grafana.' }
}

if (Test-Path -LiteralPath (Join-Path $repositoryRoot 'config/cuotas/local.json')) {
    & python -B (Join-Path $PSScriptRoot 'cuotas_local.py') respaldar
    if ($LASTEXITCODE -ne 0) { throw 'No se sincronizo: falta archivar los discos con cuotas de forma consistente.' }
}

if (Test-Path -LiteralPath (Join-Path $repositoryRoot 'scripts/imagenes_docker.py')) {
    & python -B (Join-Path $PSScriptRoot 'imagenes_docker.py') verificar
    if ($LASTEXITCODE -ne 0) { throw 'No se sincronizo: faltan referencias Docker o contextos de construccion.' }
}

Invoke-ProjectGit -GitArguments @('add', '-f', '-A', '--', '.')
& (Join-Path $PSScriptRoot 'verificar-versionado.ps1')
Invoke-ProjectGit -GitArguments @('status', '--short')

if ($SoloPreparar) {
    Write-Host 'Preparacion terminada. No se creo commit ni se subieron cambios.'
    return
}

& git -C $repositoryRoot diff --cached --quiet
$diffExit = $LASTEXITCODE
if ($diffExit -eq 1) {
    Invoke-ProjectGit -GitArguments @('commit', '-m', $Mensaje)
} elseif ($diffExit -ne 0) {
    throw 'No se pudieron revisar los cambios preparados.'
}

Invoke-ProjectGit -GitArguments @('push', '-u', 'origin', $branchName)
$localCommit = [string](Invoke-ProjectGit -GitArguments @('rev-parse', 'HEAD'))
$remoteLines = @(Invoke-ProjectGit -GitArguments @('ls-remote', '--exit-code', 'origin', ('refs/heads/' + $branchName)))
if ($remoteLines.Count -ne 1) {
    throw 'No se pudo comprobar una unica referencia remota para esta rama.'
}
$remoteCommit = ($remoteLines[0] -split '\s+')[0]
if ($localCommit -ne $remoteCommit) {
    throw 'El remoto no coincide con el commit local. Revisar antes de cambiar de equipo.'
}
Write-Host ('Sincronizacion verificada: origin/' + $branchName + ' coincide con ' + $localCommit)
if (Test-Path -LiteralPath $backupPointer) {
    Write-Host 'El respaldo PostgreSQL se actualizo y se incluyo antes de crear el commit.'
} else {
    Write-Host 'Todavia no hay una base de datos local inicializada con respaldo registrado.'
}
