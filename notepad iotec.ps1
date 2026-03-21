param(
    [Parameter(Mandatory=$true)]
    [string]$ModuleName
)

$BasePath = "$PSScriptRoot"
$PythonPath = (Get-Command python).Source

$Folders = @(
    "modules",
    "modules_extra",
    "marketplace",
    "backend",
    "core",
    "nucleo"
)

$Found = $false

foreach ($Folder in $Folders) {
    $FullPath = Join-Path $BasePath "$Folder\$ModuleName.py"
    if (Test-Path $FullPath) {
        Write-Host "Executando módulo em $Folder..."
        & $PythonPath $FullPath
        $Found = $true
        break
    }
}

if (-Not $Found) {
    Write-Host "❌ Módulo não encontrado no núcleo."
}