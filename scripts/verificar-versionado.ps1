param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$repositoryRoot = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot)).TrimEnd('\', '/')
$gitRootOutput = & git -C $repositoryRoot rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) {
    throw 'No se pudo localizar el repositorio Git.'
}
$gitRoot = [IO.Path]::GetFullPath([string]$gitRootOutput).TrimEnd('\', '/')
if (-not [string]::Equals($repositoryRoot, $gitRoot, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'El script debe pertenecer a la raiz de este repositorio.'
}

$gitExecutable = (Get-Command git -CommandType Application | Select-Object -First 1).Source
$processInfo = [Diagnostics.ProcessStartInfo]::new()
$processInfo.FileName = $gitExecutable
$processInfo.WorkingDirectory = $repositoryRoot
$processInfo.Arguments = '-c core.quotePath=false ls-files --cached --full-name -z'
$processInfo.UseShellExecute = $false
$processInfo.CreateNoWindow = $true
$processInfo.RedirectStandardOutput = $true
$processInfo.RedirectStandardError = $true
$processInfo.StandardOutputEncoding = [Text.UTF8Encoding]::new($false)
$processInfo.StandardErrorEncoding = [Text.UTF8Encoding]::new($false)
$gitProcess = [Diagnostics.Process]::Start($processInfo)
try {
    $outputTask = $gitProcess.StandardOutput.ReadToEndAsync()
    $errorTask = $gitProcess.StandardError.ReadToEndAsync()
    $gitProcess.WaitForExit()
    $trackedOutput = $outputTask.GetAwaiter().GetResult()
    $gitError = $errorTask.GetAwaiter().GetResult()
    if ($gitProcess.ExitCode -ne 0) {
        throw ('No se pudo leer el indice de Git. ' + $gitError)
    }
} finally {
    $gitProcess.Dispose()
}
$trackedPaths = @($trackedOutput -split [char]0 | Where-Object { $_.Length -gt 0 })
$trackedSet = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($trackedPath in $trackedPaths) {
    [void]$trackedSet.Add([string]$trackedPath)
}

$metadataPath = Join-Path $repositoryRoot '.git'
$allFiles = @(Get-ChildItem -LiteralPath $repositoryRoot -Recurse -Force -File | Where-Object {
    -not [string]::Equals($_.FullName, $metadataPath, [StringComparison]::OrdinalIgnoreCase) -and
    -not $_.FullName.StartsWith($metadataPath + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)
})

$missingPaths = @()
foreach ($file in $allFiles) {
    $relativePath = $file.FullName.Substring($repositoryRoot.Length + 1).Replace('\', '/')
    if (-not $trackedSet.Contains($relativePath)) {
        $missingPaths += $relativePath
    }
}

$missingLocalPaths = @()
foreach ($trackedPath in $trackedPaths) {
    if (-not (Test-Path -LiteralPath (Join-Path $repositoryRoot $trackedPath))) {
        $missingLocalPaths += $trackedPath
    }
}

$totalBytes = 0L
foreach ($file in $allFiles) {
    $totalBytes += $file.Length
}
Write-Host ('Archivos locales del proyecto: ' + $allFiles.Count)
Write-Host ('Archivos incluidos en el indice Git: ' + $trackedPaths.Count)
Write-Host ('Tamano local total: {0:N2} MiB' -f ($totalBytes / 1MB))

if ($missingPaths.Count -gt 0) {
    Write-Host 'Archivos locales que faltan en Git:'
    $missingPaths | ForEach-Object { Write-Host ('  ' + $_) }
}
if ($missingLocalPaths.Count -gt 0) {
    Write-Host 'Archivos del indice ausentes en el equipo:'
    $missingLocalPaths | ForEach-Object { Write-Host ('  ' + $_) }
}
if ($missingPaths.Count -gt 0 -or $missingLocalPaths.Count -gt 0) {
    throw 'La cobertura esta incompleta. Revisar y ejecutar git add -f -A -- . desde la raiz.'
}

Write-Host 'Correcto: todos los archivos locales estan incluidos en Git. Falta commit/push si hay cambios pendientes.'
