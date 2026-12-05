$ErrorActionPreference = 'Stop'
if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'TRIPOL requires Windows x64 PowerShell.' }
$name = 'TRIPOL-v0.32.1-Setup-x64.exe'
$expected = '7329adfe64c0dee5982752154684fdbefa5a3d51ac0a5439743946098d237852'
$temp = Join-Path ([IO.Path]::GetTempPath()) ('tripol-' + [Guid]::NewGuid())
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    $exe = Join-Path $temp $name
    Invoke-WebRequest -UseBasicParsing -Uri ('https://github.com/tripollang/Tripol/releases/download/v0.32.1/' + $name) -OutFile $exe
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $exe).Hash.ToLowerInvariant() -ne $expected) { throw 'SHA-256 mismatch; no installation performed.' }
    $process = Start-Process -FilePath $exe -ArgumentList '--quiet' -Wait -PassThru
    if ($process.ExitCode -ne 0) { throw "Installer failed: $($process.ExitCode)" }
    Write-Host 'Open a new terminal and run tripc --version.'
} finally { Remove-Item -LiteralPath $temp -Recurse -Force }
