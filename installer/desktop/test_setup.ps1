param([Parameter(Mandatory=$true)][string]$Installer,[Parameter(Mandatory=$true)][string]$Reports)
$ErrorActionPreference='Stop'
$setup=(Resolve-Path -LiteralPath $Installer).Path
New-Item -ItemType Directory -Path $Reports -Force | Out-Null
$destination=Join-Path $env:RUNNER_TEMP 'Tripol setup ñ espacio'
$cancelled=Join-Path $env:RUNNER_TEMP 'tripol-cancelled'
$logs=Join-Path $Reports 'logs'
New-Item -ItemType Directory -Path $logs -Force | Out-Null
function InvokeSetup([string]$name,[string]$arguments,[bool]$success=$true) {
    $log=Join-Path $logs "$name.log"
    $process=Start-Process -FilePath $setup -ArgumentList ($arguments+' --log "'+$log+'"') -Wait -PassThru
    if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log }
    if (($process.ExitCode -eq 0) -ne $success) { throw "$name failed ($($process.ExitCode))" }
}
InvokeSetup 'visual' ('--validate-ui --preview-dir "'+(Join-Path $Reports 'preview')+'"')
if ((Get-Content -LiteralPath (Join-Path $logs 'visual.log') -Raw) -notmatch 'WPF worker success, genuine failure, uninstall and CLIXML filtering checked') { throw 'Wizard worker regression checks missing' }
if (@(Get-ChildItem (Join-Path $Reports 'preview') -Filter '*.png').Count -ne 3) { throw 'WPF captures missing' }
New-Item -ItemType Directory -Path $destination | Out-Null
# Existing v0.30 command and user files must survive migration and uninstall.
Set-Content -LiteralPath (Join-Path $destination 'tripol.exe') 'old installation marker'
Set-Content -LiteralPath (Join-Path $destination 'project.tri') 'show "keep"'
$common=' --dir "'+$destination+'"'
$pathBefore=[Environment]::GetEnvironmentVariable('Path','User')
try {
    Set-Content -LiteralPath $cancelled 'cancel fixture'
    InvokeSetup 'cancelled' ('--quiet'+$common+' --cancel-file "'+$cancelled+'"') $false
    if (Test-Path -LiteralPath (Join-Path $destination 'tripc.exe')) { throw 'Cancelled setup wrote an executable' }
    if ([Environment]::GetEnvironmentVariable('Path','User') -cne $pathBefore) { throw 'Cancelled setup wrote PATH' }
    InvokeSetup 'install' ('--quiet'+$common)
    $compiler=Join-Path $destination 'tripc.exe'
    $launcher=Join-Path $destination 'tripol-net-run.exe'
    $installedPath=[Environment]::GetEnvironmentVariable('Path','User')
    if (($installedPath -split ';') -notcontains $destination) { throw 'Installed PATH is incomplete' }
    if (@(Get-ChildItem -LiteralPath (Join-Path $destination 'stdlib') -Filter '*.tri').Count -ne 56) {
        throw 'Invalid installed library count'
    }
    if (!(Test-Path -LiteralPath (Join-Path $destination 'libstdc++-6.dll') -PathType Leaf)) {
        throw 'Setup omitted the native C++ runtime'
    }
    if (!(Test-Path -LiteralPath (Join-Path $destination 'GO-LICENSE.txt') -PathType Leaf)) {
        throw 'Setup omitted the Go runtime license'
    }
    if ((& $launcher --tripc --version) -ne 'TRIPOL 0.31.0' -or $LASTEXITCODE -ne 0) { throw 'Native launcher failed' }
    InvokeSetup 'reinstall' ('--quiet'+$common)
    if ([Environment]::GetEnvironmentVariable('Path','User') -cne $installedPath) { throw 'Reinstall changed PATH' }
    Set-Content -LiteralPath (Join-Path $destination 'examples/hello.tri') 'show "edited example"'
    Set-Content -LiteralPath $compiler 'modified compiler'
    InvokeSetup 'integrity-rejection' ('--quiet'+$common) $false
    InvokeSetup 'repair' ('--quiet --repair'+$common)
    if ((& $compiler --version) -ne 'TRIPOL 0.31.0' -or $LASTEXITCODE -ne 0) { throw 'Repair failed' }
    InvokeSetup 'uninstall' ('--quiet --uninstall'+$common)
    foreach ($file in 'tripc.exe','tripol-net-run.exe','libstdc++-6.dll','.tripol-setup.json') {
        if (Test-Path -LiteralPath (Join-Path $destination $file)) { throw "Uninstallation did not remove $file" }
    }
    foreach ($file in 'tripol.exe','project.tri','examples/hello.tri') {
        if (!(Test-Path -LiteralPath (Join-Path $destination $file))) { throw "Uninstallation removed $file" }
    }
    if (([Environment]::GetEnvironmentVariable('Path','User') -split ';') -contains $destination) { throw 'Owned PATH left installed' }
} finally {
    [Environment]::SetEnvironmentVariable('Path',$pathBefore,'User')
}
@{installed=$true;reinstalled=$true;modified_rejected=$true;repair=$true;uninstall=$true;
  cancelled=$true;path=$true;user_files_preserved=$true;library_count=56;wpf_captures=3;wpf_worker_results=$true} |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $Reports 'setup-results.json')
