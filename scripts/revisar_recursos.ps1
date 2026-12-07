param([ValidateRange(2, 10)][int]$Muestras = 5)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$evidenceDirectory = Join-Path $repositoryRoot 'evidencias/local'
New-Item -ItemType Directory -Force -Path $evidenceDirectory | Out-Null
$cpu = Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
$computer = Get-CimInstance Win32_ComputerSystem
$os = Get-CimInstance Win32_OperatingSystem
$disks = @(Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | Select-Object DeviceID, Size, FreeSpace)
$dockerInfo = (& docker info --format '{{json .}}') | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Inicia Docker Desktop antes de medir.' }
$compose = @('compose', '--env-file', (Join-Path $repositoryRoot 'config/local.env'), '-f', (Join-Path $repositoryRoot 'infraestructura/local/compose.yaml'))
$containerIds = @(& docker @compose ps --quiet)
$kubernetesIds = @(& docker ps --filter 'name=^/k3d-inudi-server-0$' --format '{{.ID}}')
$mode = 'compose'
if ($kubernetesIds.Count -gt 0) {
    $mode = 'kubernetes'
    $evidenceDirectory = Join-Path $repositoryRoot 'evidencias/kubernetes'
    New-Item -ItemType Directory -Force -Path $evidenceDirectory | Out-Null
    $containerIds = @(& docker @compose ps --quiet postgres) + $kubernetesIds + @(& docker ps --filter 'name=^/k3d-inudi-serverlb$' --format '{{.ID}}')
} elseif ($LASTEXITCODE -ne 0 -or $containerIds.Count -ne 2) { throw 'Inicia API/PostgreSQL o Kubernetes/PostgreSQL antes de medir.' }
$inspected = @((& docker inspect @containerIds) | ConvertFrom-Json)
if ($LASTEXITCODE -ne 0) { throw 'No se pudieron inspeccionar los servicios.' }
$containers = @($inspected | ForEach-Object {
    $serviceName = $_.Name.TrimStart('/')
    if ($_.Config.Labels.PSObject.Properties.Name -contains 'com.docker.compose.service') { $serviceName = $_.Config.Labels.'com.docker.compose.service' }
    [ordered]@{
        servicio = $serviceName
        id = $_.Id
        imagen = $_.Config.Image
        memoria_limite_bytes = $_.HostConfig.Memory
        cpu_limite = $_.HostConfig.NanoCpus / 1000000000
        pids_limite = $_.HostConfig.PidsLimit
        puertos = $_.NetworkSettings.Ports
        redes = @($_.NetworkSettings.Networks.PSObject.Properties.Name)
        volumenes = @($_.Mounts | Select-Object Type, Name, Source, Destination)
    }
})
$samples = @()
for ($index = 0; $index -lt $Muestras; $index++) {
    $currentOs = Get-CimInstance Win32_OperatingSystem
    $stats = @(& docker stats --no-stream --format '{{json .}}' @containerIds | ForEach-Object { $_ | ConvertFrom-Json })
    if ($LASTEXITCODE -ne 0) { throw 'Fallo docker stats.' }
    $samples += [ordered]@{fecha_utc = [DateTime]::UtcNow.ToString('o'); memoria_windows_libre_bytes = [long]$currentOs.FreePhysicalMemory * 1024; contenedores = $stats}
    if ($index -lt ($Muestras - 1)) { Start-Sleep -Seconds 1 }
}
$cgroupPython = @'
import json
from pathlib import Path
result = {}
for name in ('memory.max', 'memory.current', 'cpu.max', 'pids.max', 'io.max'):
    path = Path('/sys/fs/cgroup') / name
    result[name] = path.read_text().strip() if path.exists() else None
result['meminfo_linux'] = [line for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemTotal:', 'MemAvailable:'))]
print(json.dumps(result))
'@
if ($mode -eq 'kubernetes') {
    $pods = (& docker exec k3d-inudi-server-0 kubectl get pods -n inudi -l app=matriculas -o json) | ConvertFrom-Json
    $podName = $pods.items[0].metadata.name
    $cgroup = (& docker exec k3d-inudi-server-0 kubectl exec -n inudi $podName -- python -c $cgroupPython) | ConvertFrom-Json
} else {
    $cgroup = (& docker @compose exec -T api python -c $cgroupPython) | ConvertFrom-Json
}
if ($LASTEXITCODE -ne 0) { throw 'No se pudo leer cgroup de la API.' }
$diskUsage = @(& docker system df)
if ($LASTEXITCODE -ne 0) { throw 'Fallo inventario de almacenamiento Docker.' }
$report = [ordered]@{
    fecha_utc = [DateTime]::UtcNow.ToString('o')
    modo = $mode
    zona_documentacion = 'America/Lima'
    cpu = $cpu
    memoria_fisica_bytes = [long]$computer.TotalPhysicalMemory
    memoria_windows_visible_bytes = [long]$os.TotalVisibleMemorySize * 1024
    sistema = [ordered]@{nombre = $os.Caption; version = $os.Version}
    discos = $disks
    unidad_repositorio = [IO.Path]::GetPathRoot($repositoryRoot)
    docker = [ordered]@{version = $dockerInfo.ServerVersion; cpu_logicos = $dockerInfo.NCPU; memoria_bytes = $dockerInfo.MemTotal; cgroup = $dockerInfo.CgroupVersion; almacenamiento = $dockerInfo.Driver; kernel = $dockerInfo.KernelVersion; uso_disco = $diskUsage}
    contenedores = $containers
    muestras = $samples
    cgroup_api = $cgroup
    limites = @('Sin generador de carga; la actividad habitual de Windows puede influir.', 'No se han configurado cuotas de espacio o ancho de banda por servicio; no se afirma que el runtime las soporte o impida.', 'La medicion actual no demuestra capacidad para Kubernetes, Spark y monitoreo simultaneos.')
}
$timestamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')
$content = $report | ConvertTo-Json -Depth 15
$encoding = [Text.UTF8Encoding]::new($false)
$filePrefix = 'etapa-04-recursos'
if ($mode -eq 'kubernetes') { $filePrefix = 'recursos' }
[IO.File]::WriteAllText((Join-Path $evidenceDirectory ($filePrefix + '-' + $timestamp + '.json')), $content + "`n", $encoding)
[IO.File]::WriteAllText((Join-Path $evidenceDirectory ($filePrefix + '.json')), $content + "`n", $encoding)
Write-Host ('Medicion conservada: ' + $Muestras + ' muestras. RAM fisica: {0:N2} GiB; Docker: {1:N2} GiB.' -f ($report.memoria_fisica_bytes / 1GB), ($report.docker.memoria_bytes / 1GB))
