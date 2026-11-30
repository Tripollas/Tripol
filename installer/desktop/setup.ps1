param(
 [string]$Destination = (Join-Path $env:LOCALAPPDATA 'Programs\TRIPOL'),
 [ValidateSet('Install','Repair','Uninstall')][string]$Action='Install',
 [switch]$Quiet,[switch]$NoPath,[switch]$NoExamples,[switch]$Editor,
 [switch]$ValidateUI,[string]$ProgressFile
)
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$stateName='.tripol-setup.json'
function Progress([int]$n,[string]$message) {
 if($ProgressFile){[IO.File]::WriteAllText($ProgressFile,("$n|$message"),[Text.Encoding]::UTF8)}
 Write-Output "$n% $message"
}
function Hash([string]$p){ (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function SafeRoot([string]$p) {
 if([string]::IsNullOrWhiteSpace($p) -or $p -notmatch '^[A-Za-z]:[\\/]'){throw 'Choose an absolute local drive path.'}
 $full=[IO.Path]::GetFullPath($p).TrimEnd('\')
 if($full.Length -le 3 -or $full -match '[;]'){throw 'Choose a dedicated installation directory, not a drive root or a path containing semicolons.'}
 $win=[IO.Path]::GetFullPath($env:SystemRoot).TrimEnd('\')
 if($full -ieq $win -or $full.StartsWith($win+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'The Windows system directory is not an installation destination.'}
 $parent=$full
 while($parent){
  if(Test-Path -LiteralPath $parent){
   $item=Get-Item -LiteralPath $parent -Force
   if(-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "Unsafe installation directory: $parent"}
  }
  $next=Split-Path -Parent $parent
  if(!$next -or $next -eq $parent){break}
  $parent=$next
 }
 return $full
}
function SafeFile([string]$base,[string]$relative) {
 if($relative -notmatch '^[A-Za-z0-9._/-]+$' -or $relative -match '(^|/)\.\.?(/|$)' -or $relative.StartsWith('/')){throw "Invalid package entry: $relative"}
 $target=[IO.Path]::GetFullPath((Join-Path $base ($relative.Replace('/','\'))))
 if(-not $target.StartsWith($base+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Package path escaped destination.'}
 $p=$target
 while($p -and $p -ine $base){
  if(Test-Path -LiteralPath $p){
   $i=Get-Item -LiteralPath $p -Force
   if($i.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Unsafe linked path: $p"}
  }
  $next=Split-Path -Parent $p
  if(!$next -or $next -eq $p){break}
  $p=$next
 }
 return $target
}
function ExtractBundle([string]$archive,[string]$stage) {
 # Use the .NET Framework ZIP API directly, not an autoloaded PS7 module.
 Add-Type -AssemblyName System.IO.Compression,System.IO.Compression.FileSystem
 New-Item -ItemType Directory -Path $stage -ErrorAction Stop | Out-Null
 $zip=[IO.Compression.ZipFile]::OpenRead($archive)
 $seen=@{}
 $total=[long]0
 try {
  if($zip.Entries.Count -gt 10000){throw 'Package contains too many entries.'}
  foreach($entry in $zip.Entries){
   $relative=$entry.FullName
   if($relative.EndsWith('/')){throw "Unexpected directory entry: $relative"}
   if($seen.ContainsKey($relative)){throw "Duplicate package entry: $relative"}
   $seen[$relative]=$true
   $total+=$entry.Length
   if($total -gt 536870912){throw 'Package exceeds the 512 MiB extraction limit.'}
   $target=SafeFile $stage $relative
   New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
   $inputStream=$entry.Open()
   try{
    $outputStream=[IO.File]::Open($target,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try{$inputStream.CopyTo($outputStream)}finally{$outputStream.Dispose()}
   }finally{$inputStream.Dispose()}
   if((Get-Item -LiteralPath $target).Length -ne $entry.Length){throw "Extracted size mismatch: $relative"}
  }
 }finally{$zip.Dispose()}
}
function ReadUserPath {
 $key=[Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment')
 try{
  if(!$key){return @{Exists=$false;Value='';Kind='ExpandString'}}
  $exists=$key.GetValueNames() -contains 'Path'
  if(!$exists){return @{Exists=$false;Value='';Kind='ExpandString'}}
  $kind=$key.GetValueKind('Path').ToString()
  if($kind -notin @('String','ExpandString')){throw 'Unsupported user PATH registry type.'}
  return @{Exists=$true;Value=[string]$key.GetValue('Path','',[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames);Kind=$kind}
 }finally{if($key){$key.Dispose()}}
}
function WriteUserPath($old,[string]$value,[bool]$exists) {
 $key=[Microsoft.Win32.Registry]::CurrentUser.CreateSubKey('Environment')
 try{
  if($exists){$key.SetValue('Path',$value,[Microsoft.Win32.RegistryValueKind]$old.Kind)}
  else{$key.DeleteValue('Path',$false)}
 }finally{$key.Dispose()}
}
function SamePath([string]$a,[string]$b) {
 return ([Environment]::ExpandEnvironmentVariables($a.Trim().Trim('"')).TrimEnd('\') -ieq $b.TrimEnd('\'))
}
function BroadcastPath {
 try {
  if(-not ('SetupBroadcast' -as [type])){
   Add-Type 'using System;using System.Runtime.InteropServices; public static class SetupBroadcast { [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr SendMessageTimeout(IntPtr h,uint m,UIntPtr w,string l,uint f,uint t,out UIntPtr result); }'
  }
  $out=[UIntPtr]::Zero
  [void][SetupBroadcast]::SendMessageTimeout([IntPtr]65535,26,[UIntPtr]::Zero,'Environment',2,1000,[ref]$out)
 }catch{Write-Warning 'Open a new sign-in session if PATH changes are not visible.'}
}
function InvokeChecked([string]$exe,[string[]]$arguments,[string]$work,[string]$log,[int]$seconds=45) {
 # Argument tokens used by this helper are fixed, relative names. The executable
 # and working directory are passed separately, preserving paths with spaces.
 $info=New-Object System.Diagnostics.ProcessStartInfo
 $info.FileName=$exe
 $info.Arguments=($arguments -join ' ')
 $info.WorkingDirectory=$work
 $info.UseShellExecute=$false
 $info.CreateNoWindow=$true
 $info.RedirectStandardOutput=$true
 $info.RedirectStandardError=$true
 $info.RedirectStandardInput=$true
 $info.StandardOutputEncoding=[Text.Encoding]::UTF8
 $info.StandardErrorEncoding=[Text.Encoding]::UTF8
 $proc=New-Object System.Diagnostics.Process
 $proc.StartInfo=$info
 try {
  if(!$proc.Start()){throw "Could not start $exe"}
  $proc.StandardInput.Close()
  $stdout=$proc.StandardOutput.ReadToEndAsync()
  $stderr=$proc.StandardError.ReadToEndAsync()
  if(!$proc.WaitForExit($seconds*1000)){try{$proc.Kill();$proc.WaitForExit()}catch{};throw "Verification timed out: $exe"}
  $output=$stdout.GetAwaiter().GetResult()
  $errors=$stderr.GetAwaiter().GetResult()
  [IO.File]::WriteAllText($log,$output,[Text.Encoding]::UTF8)
  [IO.File]::WriteAllText($log+'.err',$errors,[Text.Encoding]::UTF8)
  if($proc.ExitCode -ne 0){throw "Verification failed ($($proc.ExitCode)): $exe $($info.Arguments) | $output | $errors"}
  return $output
 }finally{$proc.Dispose()}
}
function RunSetup {
 $dir=SafeRoot $Destination
 $state=SafeFile $dir $stateName
 $previous=$null
 if(Test-Path -LiteralPath $state -PathType Leaf){
  $previous=Get-Content -LiteralPath $state -Raw | ConvertFrom-Json
  if($previous.schema -ne 1 -or $previous.product -ne 'TRIPOL'){throw 'Installation manifest is not recognized.'}
 }
 if($Action -in @('Repair','Uninstall') -and !$previous){throw 'No managed installation found in this directory.'}
 $work=Join-Path ([IO.Path]::GetTempPath()) ('tripol-work-'+[Guid]::NewGuid().ToString('N'))
 New-Item -ItemType Directory -Path $work | Out-Null
 $journal=New-Object 'System.Collections.Generic.List[object]'
 $pathBefore=ReadUserPath
 $pathChanged=$false
 $owned=@{}
 if($previous){foreach($f in $previous.files){$owned[[string]$f.path]=[string]$f.sha256}}
 $manifest=New-Object 'System.Collections.Generic.List[object]'
 $script:pathOwned=($previous -and $previous.pathOwned)
 function Record([string]$target){
  $backup=$null
  if(Test-Path -LiteralPath $target -PathType Leaf){
   $backup=Join-Path $work ('backup-'+$journal.Count)
   Copy-Item -LiteralPath $target -Destination $backup
  }
  $journal.Add(@{Target=$target;Backup=$backup})
 }
 try{
  Progress 8 'Checking package and installation'
  if($Action -eq 'Uninstall'){
   foreach($f in $previous.files){
    $target=SafeFile $dir ([string]$f.path)
    if((Test-Path -LiteralPath $target -PathType Leaf) -and (Hash $target) -eq $f.sha256){
     Record $target
     Remove-Item -LiteralPath $target -Force
    }elseif(Test-Path -LiteralPath $target){Write-Warning "Preserved modified file: $($f.path)"}
   }
   if($script:pathOwned){
    $new=(@($pathBefore.Value -split ';' | Where-Object { -not (SamePath $_ $dir) })) -join ';'
    if($new -cne $pathBefore.Value){$pathChanged=$true;WriteUserPath $pathBefore $new $true}
   }
   Record $state
   Remove-Item -LiteralPath $state -Force
   Progress 100 'Uninstalled; modified files and user projects preserved'
  }else{
   $stage=Join-Path $work 'package'
   ExtractBundle (Join-Path $root 'bundle.zip') $stage
   $pkg=Get-Content -LiteralPath (Join-Path $stage 'manifest.json') -Raw | ConvertFrom-Json
   if($pkg.schema -ne 1 -or $pkg.product -ne 'TRIPOL'){throw 'Invalid package manifest.'}
   $selected=@($pkg.files | Where-Object {$_.component -eq 'compiler' -or ($_.component -eq 'examples' -and !$NoExamples)})
   $seen=@{}
   foreach($f in $pkg.files){
    $rel=[string]$f.path
    if($rel -eq $stateName -or $seen.ContainsKey($rel)){throw 'Duplicate or reserved package path.'};$seen[$rel]=$true
    if($f.sha256 -notmatch '^[a-f0-9]{64}$'){throw 'Invalid package checksum.'}
    $source=SafeFile $stage $rel
    if(!(Test-Path -LiteralPath $source -PathType Leaf) -or (Hash $source) -ne $f.sha256){throw "SHA-256 mismatch: $rel"}
   }
   if(!($selected | Where-Object {$_.path -eq 'tripc.exe'})){throw 'Compiler missing in package.'}
   $skip=@{}
   foreach($f in $selected){
    $rel=[string]$f.path;$target=SafeFile $dir $rel
    if(Test-Path -LiteralPath $target){
     if(!(Test-Path -LiteralPath $target -PathType Leaf)){throw "File conflicts with directory: $rel"}
     $actual=Hash $target
     if(!$owned.ContainsKey($rel)){
      if($f.component -eq 'examples'){$skip[$rel]=$true;continue}
      throw "An unmanaged file already exists: $rel. Choose another directory or back up the existing installation."
     }
     if($actual -ne $owned[$rel]){
      if($f.component -eq 'examples'){$skip[$rel]=$true;continue}
      if($Action -ne 'Repair'){throw "Managed compiler file was modified: $rel. Choose Repair to restore it."}
     }
    }
   }
   Progress 28 'Installing verified files'
   New-Item -ItemType Directory -Path $dir -Force | Out-Null
   foreach($f in $selected){
    $rel=[string]$f.path
    if($skip.ContainsKey($rel)){continue}
    $target=SafeFile $dir $rel
    $source=SafeFile $stage $rel
    New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
    Record $target
    Copy-Item -LiteralPath $source -Destination $target -Force
    if((Hash $target) -ne $f.sha256){throw "Installed file failed verification: $rel"}
    $manifest.Add(@{path=$rel;sha256=[string]$f.sha256})
   }
   # Keep ownership of existing unchanged optional files even if not selected this time.
   foreach($rel in $owned.Keys){
    if($manifest | Where-Object {$_.path -ieq $rel}){continue}
    $target=SafeFile $dir $rel
    if((Test-Path -LiteralPath $target -PathType Leaf) -and (Hash $target) -eq $owned[$rel]){$manifest.Add(@{path=$rel;sha256=$owned[$rel]})}
   }
   Progress 65 'Compiling and running a test program'
   $test=Join-Path $work 'smoke'
   New-Item -ItemType Directory -Path $test | Out-Null
   [IO.File]::WriteAllText((Join-Path $test 'hello.tri'),('show "TRIPOL setup OK"'+[Environment]::NewLine),[Text.Encoding]::ASCII)
   $exe=Join-Path $dir 'tripc.exe'
   $env:TRIPOL_NO_UPDATE='1'
   $env:TRIPOL_STDLIB=Join-Path $dir 'stdlib'
   $version=InvokeChecked $exe @('--version') $test (Join-Path $work 'version.log')
   if($version -notmatch 'TRIPOL'){throw 'Unexpected compiler version response.'}
   Write-Output $version.Trim()
   InvokeChecked $exe @('build','hello.tri','-o','hello.exe') $test (Join-Path $work 'build.log') | Write-Output
   $out=InvokeChecked -exe (Join-Path $test 'hello.exe') -arguments @() -work $test -log (Join-Path $work 'hello.log')
   if($out.Trim() -ne 'TRIPOL setup OK'){throw 'Compiled program produced unexpected output.'}
   Progress 84 'Configuring user PATH'
   if(!$NoPath -and !(@($pathBefore.Value -split ';' | Where-Object {SamePath $_ $dir}).Count)){
    $new=if($pathBefore.Value){$dir+';'+$pathBefore.Value}else{$dir}
    $pathChanged=$true;WriteUserPath $pathBefore $new $true;$script:pathOwned=$true
   }elseif($NoPath -and $script:pathOwned){
    $new=(@($pathBefore.Value -split ';' | Where-Object {-not (SamePath $_ $dir)})) -join ';'
    if($new -cne $pathBefore.Value){$pathChanged=$true;WriteUserPath $pathBefore $new $true}
    $script:pathOwned=$false
   }
   Record $state
   @{schema=1;product='TRIPOL';version=$version.Trim();pathOwned=[bool]$script:pathOwned;files=@($manifest.ToArray())} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $state -Encoding UTF8
   if($Editor){
    # An optional editor installation never invalidates the verified compiler.
    try{
     $vsix=Join-Path $stage 'editor/tripol.vsix'
     $code=Get-Command code.cmd -ErrorAction Stop
     if(!(Test-Path -LiteralPath $vsix -PathType Leaf) -or !($pkg.files | Where-Object {$_.path -eq 'editor/tripol.vsix'})){throw 'No verified editor package bundled.'}
     & $code.Source --install-extension $vsix
     if($LASTEXITCODE -ne 0){throw 'VS Code extension installation failed.'}
    }catch{Write-Warning "Compiler installed; editor not installed: $_"}
   }
   Progress 100 'Installation verified. Open a new terminal and run tripc --version.'
  }
  if($pathChanged){BroadcastPath}
 }catch{
  $original=$_
  $rollbackErrors=@()
  for($i=$journal.Count-1;$i -ge 0;$i--){
   $entry=$journal[$i]
   try{
    if($entry.Backup){Copy-Item -LiteralPath $entry.Backup -Destination $entry.Target -Force}
    elseif(Test-Path -LiteralPath $entry.Target -PathType Leaf){Remove-Item -LiteralPath $entry.Target -Force}
   }catch{$rollbackErrors+= $_.Exception.Message}
  }
  if($pathChanged){try{WriteUserPath $pathBefore $pathBefore.Value $pathBefore.Exists;BroadcastPath}catch{$rollbackErrors+=$_.Exception.Message}}
  if($rollbackErrors.Count){throw "$original. Rollback incomplete: $($rollbackErrors -join '; '). Backups retained at $work"}
  throw $original
 }finally{
  if(!$rollbackErrors -or !$rollbackErrors.Count){Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue}
 }
}
if($Quiet){
 try{RunSetup;exit 0}catch{[Console]::Error.WriteLine(($_ | Out-String));[Console]::Error.WriteLine($_.ScriptStackTrace);exit 1}
}
Add-Type -AssemblyName PresentationFramework,PresentationCore,WindowsBase,System.Windows.Forms
[xml]$markup=Get-Content -LiteralPath (Join-Path $root 'setup.xaml') -Raw -Encoding UTF8
$reader=New-Object System.Xml.XmlNodeReader $markup
$window=[Windows.Markup.XamlReader]::Load($reader)
$reader.Close()
$ui=@{}
foreach($name in 'Language','Pol','Steps','Step0','Step1','Step2','Step3','Content','Kicker','Heading','Description','Welcome','WelcomeDetail','Options','FolderLabel','Browse','Destination','Install','Repair','Uninstall','PathOption','Examples','Editor','Review','Summary','Result','Progress','Status','Log','Error','Next','Back','Cancel'){
 $ui[$name]=$window.FindName($name)
 if(!$ui[$name]){throw "Missing UI element: $name"}
}
$image=New-Object Windows.Media.Imaging.BitmapImage
$image.BeginInit();$image.CacheOption='OnLoad';$image.UriSource=[Uri](Join-Path $root 'pol.png');$image.EndInit();$image.Freeze();$ui.Pol.Source=$image
if([Windows.SystemParameters]::HighContrast){
 $window.Resources['Backdrop']=[Windows.SystemColors]::WindowBrush
 $window.Resources['Surface']=[Windows.SystemColors]::WindowBrush
 $window.Resources['Glass']=[Windows.SystemColors]::ControlBrush
 $window.Resources['Field']=[Windows.SystemColors]::WindowBrush
 $window.Resources['Ink']=[Windows.SystemColors]::WindowTextBrush
 $window.Resources['Muted']=[Windows.SystemColors]::WindowTextBrush
 $window.Resources['Edge']=[Windows.SystemColors]::WindowTextBrush
 $window.Resources['Primary']=[Windows.SystemColors]::HighlightBrush
 $window.Resources['ActionInk']=[Windows.SystemColors]::HighlightTextBrush
}
$ui.Destination.Text=$Destination
$ui[$Action].IsChecked=$true
$ui.PathOption.IsChecked=!$NoPath
$ui.Examples.IsChecked=!$NoExamples
$ui.Editor.IsChecked=$Editor
$script:step=0;$script:busy=$false;$script:done=$false;$script:success=$false;$script:proc=$null
$strings=@{
 es=@{steps=@('Bienvenida','Configuración','Revisión','Resultado');titles=@('Bienvenido a TRIPOL','Personaliza tu instalación','Revisa los cambios','Instalación');descriptions=@('Un lenguaje de programación libre, nativo y fácil de aprender.','Elige la ubicación y las herramientas que necesitas.','Comprueba la configuración antes de continuar.','El instalador verifica cada archivo y ejecuta un programa de prueba.');detail='Instala el compilador y su biblioteca estándar sin conexión, sin navegador y sin permisos de administrador en la ubicación predeterminada.';folder='Ubicación';browse='Explorar';install='Instalar o actualizar';repair='Reparar archivos del compilador';uninstall='Desinstalar archivos administrados';path='Agregar tripc al PATH de usuario';examples='Incluir ejemplos y documentación';editor='Instalar extensión de VS Code (si está incluida)';next='Siguiente';back='Atrás';cancel='Cancelar';go='Confirmar';finish='Finalizar';retry='Volver';ok='Operación completada';fail='No se completó la operación';busy='Procesando. No cierres el instalador.'}
 en=@{steps=@('Welcome','Configuration','Review','Result');titles=@('Welcome to TRIPOL','Customize your installation','Review changes','Installation');descriptions=@('A free, native programming language designed to be easy to learn.','Choose the location and tools you need.','Review your settings before continuing.','Setup verifies files and runs a test program.');detail='Install the compiler and standard library offline, without a browser or administrator permissions at the default location.';folder='Location';browse='Browse';install='Install or update';repair='Repair compiler files';uninstall='Uninstall managed files';path='Add tripc to user PATH';examples='Include examples and documentation';editor='Install VS Code extension (if bundled)';next='Next';back='Back';cancel='Cancel';go='Confirm';finish='Finish';retry='Back';ok='Operation completed';fail='Operation failed';busy='Working. Keep setup open.'}
}
function Words {if($ui.Language.SelectedIndex -eq 1){return $strings.en};return $strings.es}
function ChosenAction {if($ui.Uninstall.IsChecked){return 'Uninstall'};if($ui.Repair.IsChecked){return 'Repair'};return 'Install'}
function DisplayStep {
 $l=Words
 for($i=0;$i -lt 4;$i++){
  $label=$ui["Step$i"]
  $label.Text=($(if($i -lt $script:step){'✓'}elseif($i -eq $script:step){'●'}else{'○'})+'  '+$l.steps[$i])
  $label.FontWeight=if($i -eq $script:step){'SemiBold'}else{'Normal'}
 }
 $ui.Kicker.Text=('{0:00} / 04' -f ($script:step+1))
 $ui.Heading.Text=$l.titles[$script:step];$ui.Description.Text=$l.descriptions[$script:step]
 $ui.WelcomeDetail.Text=$l.detail
 $ui.FolderLabel.Text=$l.folder;$ui.Browse.Content=$l.browse
 $ui.Install.Content=$l.install;$ui.Repair.Content=$l.repair;$ui.Uninstall.Content=$l.uninstall
 $ui.PathOption.Content=$l.path;$ui.Examples.Content=$l.examples;$ui.Editor.Content=$l.editor
 $configure=(ChosenAction) -ne 'Uninstall'
 $ui.PathOption.IsEnabled=$configure;$ui.Examples.IsEnabled=$configure;$ui.Editor.IsEnabled=$configure
 $ui.Back.Content=$l.back;$ui.Cancel.Content=$l.cancel
 for($i=0;$i -lt 4;$i++){$ui[(@('Welcome','Options','Review','Result')[$i])].Visibility=if($i -eq $script:step){'Visible'}else{'Collapsed'}}
 $ui.Back.IsEnabled=(!$script:busy -and $script:step -gt 0 -and !$script:done)
 $ui.Cancel.IsEnabled=!$script:busy;$ui.Language.IsEnabled=!$script:busy
 $ui.Next.IsEnabled=!$script:busy
 $ui.Next.Content=if($script:done){if($script:success){$l.finish}else{$l.retry}}elseif($script:step -eq 2){$l.go}else{$l.next}
 if($script:step -eq 2){
  $mode=ChosenAction
  $modeLabel=switch($mode){'Install'{$l.install};'Repair'{$l.repair};'Uninstall'{$l.uninstall}}
  $ui.Summary.Text="$modeLabel"+[Environment]::NewLine+$ui.Destination.Text+[Environment]::NewLine+[Environment]::NewLine
  if($mode -ne 'Uninstall'){$ui.Summary.Text+=($l.path+': '+$ui.PathOption.IsChecked+[Environment]::NewLine+$l.examples+': '+$ui.Examples.IsChecked+[Environment]::NewLine+$l.editor+': '+$ui.Editor.IsChecked)}
 }
 if($script:done){$ui.Heading.Text=if($script:success){$l.ok}else{$l.fail}}
 if([Windows.SystemParameters]::ClientAreaAnimation -and ![Windows.SystemParameters]::HighContrast -and !$script:busy){
  $a=New-Object Windows.Media.Animation.DoubleAnimation
  $a.From=.75;$a.To=1;$a.Duration=[Windows.Duration]::new([TimeSpan]::FromMilliseconds(160))
  $ui.Content.BeginAnimation([Windows.UIElement]::OpacityProperty,$a)
 }
}
function ShowError([string]$s){$ui.Error.Text=$s;$ui.Error.Visibility='Visible'}
function Literal([string]$s){return "'"+$s.Replace("'","''")+"'"}
$timer=New-Object Windows.Threading.DispatcherTimer
$timer.Interval=[TimeSpan]::FromMilliseconds(250)
$timer.Add_Tick({
 try{
  if(Test-Path -LiteralPath $script:progressFile){
   $line=[IO.File]::ReadAllText($script:progressFile)
   if($line -match '^(\d+)\|(.*)$'){$ui.Progress.Value=[int]$Matches[1];$ui.Status.Text=$Matches[2]}
  }
  if($script:proc.HasExited){
   $timer.Stop();$script:busy=$false;$script:done=$true;$script:success=($script:proc.ExitCode -eq 0)
   $log=@(Get-Content -LiteralPath $script:outFile -ErrorAction SilentlyContinue)+@(Get-Content -LiteralPath $script:errFile -ErrorAction SilentlyContinue)
   $ui.Log.Text=$log -join [Environment]::NewLine
   if(!$script:success){$ui.Status.Text=(Words).fail;ShowError 'See the installation log for details. You can go back and retry.'}
   else{$ui.Progress.Value=100;$ui.Status.Text=(Words).ok}
   DisplayStep
  }
 }catch{ShowError $_.Exception.Message}
})
function BeginSetup {
 $script:step=3;$script:busy=$true;$script:done=$false;$ui.Progress.Value=0;$ui.Status.Text=(Words).busy;$ui.Log.Text=''
 $script:progressFile=Join-Path $root 'progress.txt';$script:outFile=Join-Path $root 'output.txt';$script:errFile=Join-Path $root 'error.txt'
 Remove-Item -LiteralPath $script:progressFile -ErrorAction SilentlyContinue
 $command='& '+(Literal (Join-Path $root 'setup.ps1'))+' -Quiet -Destination '+(Literal $ui.Destination.Text)+' -Action '+(ChosenAction)+' -ProgressFile '+(Literal $script:progressFile)
 if(!$ui.PathOption.IsChecked){$command+=' -NoPath'};if(!$ui.Examples.IsChecked){$command+=' -NoExamples'};if($ui.Editor.IsChecked){$command+=' -Editor'}
 $encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($command))
 DisplayStep
 try{
  $script:proc=Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -ArgumentList @('-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-EncodedCommand',$encoded) -WindowStyle Hidden -RedirectStandardOutput $script:outFile -RedirectStandardError $script:errFile -PassThru
  $timer.Start()
 }catch{$script:busy=$false;$script:done=$true;$script:success=$false;ShowError $_.Exception.Message;DisplayStep}
}
$ui.Language.Add_SelectionChanged({DisplayStep})
foreach($radio in 'Install','Repair','Uninstall'){$ui[$radio].Add_Checked({DisplayStep})}
$ui.Browse.Add_Click({
 $dialog=New-Object Windows.Forms.FolderBrowserDialog
 try{$dialog.SelectedPath=$ui.Destination.Text;if($dialog.ShowDialog() -eq 'OK'){$ui.Destination.Text=$dialog.SelectedPath}}finally{$dialog.Dispose()}
})
$ui.Cancel.Add_Click({$window.Close()})
$ui.Back.Add_Click({if($script:step -gt 0){$script:step--; $ui.Error.Visibility='Collapsed';DisplayStep}})
$ui.Next.Add_Click({
 $ui.Error.Visibility='Collapsed'
 if($script:done){if($script:success){$window.Close();return};$script:done=$false;$script:step=1;DisplayStep;return}
 if($script:step -eq 1){
  try{$ui.Destination.Text=SafeRoot $ui.Destination.Text}catch{ShowError $_.Exception.Message;return}
 }
 if($script:step -eq 2){BeginSetup;return}
 $script:step++;DisplayStep
})
$window.Add_Closing({param($sender,$e);if($script:busy){$e.Cancel=$true}})
DisplayStep
if($ValidateUI){
 $script:step=1;DisplayStep
 $script:step=2;DisplayStep
 $script:step=3;DisplayStep
 Write-Output 'WPF layout, mascot and wizard states loaded';exit 0
}
[void]$window.ShowDialog()
if($script:done -and !$script:success){exit 1}
exit 0
