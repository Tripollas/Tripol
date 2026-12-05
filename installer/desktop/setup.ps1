param(
 [string]$Destination = (Join-Path $env:LOCALAPPDATA 'Programs\TRIPOL'),
 [ValidateSet('Install','Repair','Uninstall')][string]$Action='Install',
 [switch]$Quiet,[switch]$NoPath,[switch]$NoExamples,[switch]$Editor,
 [switch]$ValidateUI,[string]$ProgressFile,[string]$CancelFile,[string]$PreviewDir
)
$ErrorActionPreference='Stop'
# Windows PowerShell may serialize first-use progress to stderr (CLIXML).
$ProgressPreference='SilentlyContinue'
$root=$PSScriptRoot
$stateName='.tripol-setup.json'
function Progress([int]$n,[string]$message) {
 if($ProgressFile){[IO.File]::WriteAllText($ProgressFile,("$n|$message"),[Text.Encoding]::UTF8)}
 Write-Output "$n% $message"
}
function CheckCancellation {
 if($CancelFile -and (Test-Path -LiteralPath $CancelFile)){throw 'Setup canceled. Managed files and PATH were restored.'}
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
 if($relative -notmatch '\A[A-Za-z0-9._+-]+(?:/[A-Za-z0-9._+-]+)*\z' -or
    $relative -match '\.(?:/|\z)' -or
    $relative -match '(?:\A|/)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:[./]|\z)'){
  throw "Invalid package entry: $relative"
 }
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
 # Serialize updates to managed files and the per-user PATH.
 $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
 $mutex=[Threading.Mutex]::new($false,('Local\TRIPOL.Setup.'+$sid))
 $locked=$false
 try {
  try {$locked=$mutex.WaitOne(0)} catch [Threading.AbandonedMutexException] {$locked=$true}
  if(!$locked){throw 'Another TRIPOL installer is active for this user.'}
  InstallTransaction
 }finally{if($locked){$mutex.ReleaseMutex()};$mutex.Dispose()}
}
function InstallTransaction {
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
  CheckCancellation
  Progress 8 'Checking package and installation'
  if($Action -eq 'Uninstall'){
   foreach($f in $previous.files){
    CheckCancellation
    $target=SafeFile $dir ([string]$f.path)
    if((Test-Path -LiteralPath $target -PathType Leaf) -and (Hash $target) -eq $f.sha256){
     Record $target
     Remove-Item -LiteralPath $target -Force
    }elseif(Test-Path -LiteralPath $target){Write-Warning "Preserved modified file: $($f.path)"}
   }
   CheckCancellation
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
   if($pkg.schema -ne 1 -or $pkg.product -ne 'TRIPOL' -or $pkg.version -ne '0.32.1'){throw 'Invalid package manifest.'}
   $selected=@($pkg.files | Where-Object {$_.component -eq 'compiler' -or ($_.component -eq 'examples' -and !$NoExamples)})
   $seen=@{}
   foreach($f in $pkg.files){
    CheckCancellation
    $rel=[string]$f.path
    if($rel -eq $stateName -or $seen.ContainsKey($rel)){throw 'Duplicate or reserved package path.'};$seen[$rel]=$true
    if($f.sha256 -notmatch '^[a-f0-9]{64}$'){throw 'Invalid package checksum.'}
    $source=SafeFile $stage $rel
    if(!(Test-Path -LiteralPath $source -PathType Leaf) -or (Get-Item -LiteralPath $source).Length -ne $f.size -or (Hash $source) -ne $f.sha256){throw "SHA-256 mismatch: $rel"}
   }
   foreach($required in 'tripc.exe','tripol-net-run.exe'){
    if(!($selected | Where-Object {$_.path -eq $required})){throw "Missing native component: $required"}
   }
   if(@($selected | Where-Object {$_.path -like 'stdlib/*.tri'}).Count -ne 56){throw 'Invalid candidate library count.'}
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
   CheckCancellation
   Progress 28 'Installing verified files'
   New-Item -ItemType Directory -Path $dir -Force | Out-Null
   foreach($f in $selected){
    CheckCancellation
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
   [IO.File]::WriteAllText((Join-Path $test 'hello.tri'),('import tripol.math'+[Environment]::NewLine+'assert math.square(6)==36'+[Environment]::NewLine+'show "TRIPOL setup OK"'+[Environment]::NewLine),[Text.Encoding]::ASCII)
   $exe=Join-Path $dir 'tripc.exe'
   $env:TRIPOL_NO_UPDATE='1'
   $env:TRIPOL_STDLIB=Join-Path $dir 'stdlib'
   $version=InvokeChecked $exe @('--version') $test (Join-Path $work 'version.log')
   if($version.Trim() -ne ('TRIPOL '+$pkg.version)){throw 'Unexpected compiler version response.'}
   $launcher=Join-Path $dir 'tripol-net-run.exe'
   if((InvokeChecked $launcher @('--tripc','--version') $test (Join-Path $work 'launcher.log')).Trim() -ne $version.Trim()){
    throw 'Native launcher and compiler versions disagree.'
   }
   Write-Output $version.Trim()
   InvokeChecked $exe @('build','hello.tri','-o','hello.exe') $test (Join-Path $work 'build.log') | Write-Output
   $out=InvokeChecked -exe (Join-Path $test 'hello.exe') -arguments @() -work $test -log (Join-Path $work 'hello.log')
   if($out.Trim() -ne 'TRIPOL setup OK'){throw 'Compiled program produced unexpected output.'}
   CheckCancellation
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
# The wizard is a WPF window hosted by PowerShell. Give it its own shell
# identity before any HWND is created, instead of grouping under PowerShell.
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class SetupShellIdentity {
    [DllImport("shell32.dll", CharSet=CharSet.Unicode)]
    static extern int SetCurrentProcessExplicitAppUserModelID(string id);
    [DllImport("shell32.dll")]
    static extern int SHGetPropertyStoreForWindow(IntPtr hwnd, ref Guid iid,
        [MarshalAs(UnmanagedType.Interface)] out IPropertyStore store);
    [StructLayout(LayoutKind.Sequential, Pack=4)]
    struct PROPERTYKEY {
        public Guid fmtid;
        public uint pid;
        public PROPERTYKEY(uint id) { fmtid=new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3"); pid=id; }
    }
    // The x64 PROPVARIANT is 24 bytes. All properties here use VT_LPWSTR.
    [StructLayout(LayoutKind.Explicit, Size=24)]
    struct PROPVARIANT {
        [FieldOffset(0)] public ushort vt;
        [FieldOffset(8)] public IntPtr pointer;
    }
    [ComImport, Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IPropertyStore {
        [PreserveSig] int GetCount(out uint count);
        [PreserveSig] int GetAt(uint index,out PROPERTYKEY key);
        [PreserveSig] int GetValue(ref PROPERTYKEY key,out PROPVARIANT value);
        [PreserveSig] int SetValue(ref PROPERTYKEY key,ref PROPVARIANT value);
        [PreserveSig] int Commit();
    }
    const string AppId="TRIPOL.Setup.Windows";
    public static void Initialize() {
        Marshal.ThrowExceptionForHR(SetCurrentProcessExplicitAppUserModelID(AppId));
    }
    static void Set(IPropertyStore store,uint pid,string text) {
        PROPERTYKEY key=new PROPERTYKEY(pid);
        PROPVARIANT value=new PROPVARIANT();
        value.vt=31; value.pointer=Marshal.StringToCoTaskMemUni(text);
        try { Marshal.ThrowExceptionForHR(store.SetValue(ref key,ref value)); }
        finally { Marshal.FreeCoTaskMem(value.pointer); }
    }
    public static void Apply(IntPtr hwnd,string executable) {
        Guid iid=typeof(IPropertyStore).GUID;
        IPropertyStore store;
        Marshal.ThrowExceptionForHR(SHGetPropertyStoreForWindow(hwnd,ref iid,out store));
        try {
            if (!String.IsNullOrEmpty(executable)) {
                Set(store,2,"\""+executable+"\"");
                Set(store,3,executable+",0");
                Set(store,4,"TRIPOL Setup");
            }
            // AppID is written last, after the relaunch metadata.
            Set(store,5,AppId);
            Marshal.ThrowExceptionForHR(store.Commit());
        } finally { Marshal.ReleaseComObject(store); }
    }
}
'@
[SetupShellIdentity]::Initialize()
Add-Type -AssemblyName PresentationFramework,PresentationCore,WindowsBase,System.Windows.Forms
[xml]$markup=Get-Content -LiteralPath (Join-Path $root 'setup.xaml') -Raw -Encoding UTF8
$reader=New-Object System.Xml.XmlNodeReader $markup
$window=[Windows.Markup.XamlReader]::Load($reader)
$reader.Close()
$ui=@{}
foreach($name in 'RootLayout','Footer','MainPanel','WelcomeMotto','CodeCard','WelcomeCode','WelcomeFeatures','PanelWatermark','WelcomePackage','FeatureNative','FeatureNativeDetail','FeatureOffline','FeatureOfflineDetail','Language','Pol','BrandLogo','TitleDrag','Minimize','Maximize','MaximizeGlyph','CloseWindow','BodyScroll','Steps','StepPlate0','StepPlate1','StepPlate2','StepPlate3','Step0','Step1','Step2','Step3','Content','Kicker','Heading','Description','Welcome','Options','FolderLabel','Browse','Destination','Install','Repair','Uninstall','PathOption','Examples','Editor','Review','Summary','Result','Progress','Status','Log','Error','Next','Back','Cancel'){
 $ui[$name]=$window.FindName($name)
 if(!$ui[$name]){throw "Missing UI element: $name"}
}
$image=New-Object Windows.Media.Imaging.BitmapImage
$image.BeginInit();$image.CacheOption='OnLoad';$image.UriSource=[Uri](Join-Path $root 'pol.png');$image.EndInit();$image.Freeze();$ui.Pol.Source=$image
$brand=New-Object Windows.Media.Imaging.BitmapImage
$brand.BeginInit();$brand.CacheOption='OnLoad';$brand.UriSource=[Uri](Join-Path $root 'logo.png');$brand.EndInit();$brand.Freeze();$ui.BrandLogo.Source=$brand;$window.Icon=$brand;$ui.PanelWatermark.Source=$brand
if([Windows.SystemParameters]::HighContrast){
 $ui.PanelWatermark.Visibility='Collapsed'
 $window.Resources['Backdrop']=[Windows.SystemColors]::WindowBrush
 $window.Resources['Surface']=[Windows.SystemColors]::WindowBrush
 $window.Resources['Glass']=[Windows.SystemColors]::ControlBrush
 $window.Resources['Field']=[Windows.SystemColors]::WindowBrush
 $window.Resources['SyntaxKeyword']=[Windows.SystemColors]::WindowTextBrush
 $window.Resources['SyntaxString']=[Windows.SystemColors]::WindowTextBrush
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
$script:displayedStep=-1;$script:step=0;$script:busy=$false;$script:done=$false;$script:success=$false;$script:proc=$null
$strings=@{
 es=@{steps=@('Bienvenida','Configuración','Revisión','Resultado');titles=@('Bienvenido a TRIPOL','Personaliza tu instalación','Revisa los cambios','Instalación');descriptions=@('Un lenguaje de programación libre, nativo y fácil de aprender.','Elige la ubicación y las herramientas que necesitas.','Comprueba la configuración antes de continuar.','El instalador verifica cada archivo y ejecuta un programa de prueba.');folder='Ubicación';browse='Explorar';install='Instalar o actualizar';repair='Reparar archivos del compilador';uninstall='Desinstalar archivos administrados';path='Agregar tripc al PATH de usuario';examples='Incluir ejemplos y documentación';editor='Instalar extensión de VS Code (si está incluida)';next='Siguiente';back='Atrás';cancel='Cancelar';go='Confirmar';finish='Finalizar';retry='Volver';ok='Operación completada';fail='No se completó la operación';busy='Procesando. No cierres el instalador.'}
 en=@{steps=@('Welcome','Configuration','Review','Result');titles=@('Welcome to TRIPOL','Customize your installation','Review changes','Installation');descriptions=@('A free, native programming language designed to be easy to learn.','Choose the location and tools you need.','Review your settings before continuing.','Setup verifies files and runs a test program.');folder='Location';browse='Browse';install='Install or update';repair='Repair compiler files';uninstall='Uninstall managed files';path='Add tripc to user PATH';examples='Include examples and documentation';editor='Install VS Code extension (if bundled)';next='Next';back='Back';cancel='Cancel';go='Confirm';finish='Finish';retry='Back';ok='Operation completed';fail='Operation failed';busy='Working. Keep setup open.'}
}
function Words {if($ui.Language.SelectedIndex -eq 1){return $strings.en};return $strings.es}
function ChosenAction {if($ui.Uninstall.IsChecked){return 'Uninstall'};if($ui.Repair.IsChecked){return 'Repair'};return 'Install'}
# Reflow the layout in DIPs, rather than scaling the entire window.
function AdaptPanel([double]$width,[double]$height){
 $wide=$width -ge 900
 $large=$width -ge 1200
 $pad=if($large){40}elseif($wide){26}else{2}
 $top=if($wide -and $height -ge 540){[Math]::Min(40,[Math]::Max(0,($height-480)/5))}else{0}
 $ui.Content.Margin=[Windows.Thickness]::new($pad,$top,$pad+10,4)
 $bodyFont=if($large){16}elseif($wide){15}else{14}
 [Windows.Documents.TextElement]::SetFontSize($ui.Content,$bodyFont)
 $ui.Heading.FontSize=if($large){36}elseif($wide){32}else{28}
 $ui.Description.FontSize=if($wide){17}else{15}
 $ui.WelcomeMotto.FontSize=if($wide){21}else{18}
 $ui.WelcomeCode.FontSize=if($wide){20}else{15}
 $ui.CodeCard.Padding=if($wide){[Windows.Thickness]::new(24,20,24,20)}else{[Windows.Thickness]::new(14,12,14,12)}
 $ui.WelcomeFeatures.Columns=if($width -lt 440){1}else{2}
 # Preserve the original 320-DIP watermark at the bottom-right of the panel.
}
$ui.BodyScroll.Add_SizeChanged({
 param($sender,$eventArgs)
 AdaptPanel $eventArgs.NewSize.Width $eventArgs.NewSize.Height
})

function MotionEnabled {return ([Windows.SystemParameters]::ClientAreaAnimation -and ![Windows.SystemParameters]::HighContrast)}
function AnimateValue($element,$property,[double]$from,[double]$to,[int]$ms){
 $animation=New-Object Windows.Media.Animation.DoubleAnimation
 $animation.From=$from;$animation.To=$to
 $animation.Duration=[Windows.Duration]::new([TimeSpan]::FromMilliseconds($ms))
 $animation.FillBehavior='Stop'
 $ease=New-Object Windows.Media.Animation.CubicEase
 $ease.EasingMode='EaseOut';$animation.EasingFunction=$ease
 $element.SetValue($property,$to)
 $element.BeginAnimation($property,$animation)
}
function SetProgress([double]$value){
 $old=$ui.Progress.Value
 if($value -eq $old){return}
 if(MotionEnabled){AnimateValue $ui.Progress ([Windows.Controls.Primitives.RangeBase]::ValueProperty) $old $value 190}
 else{$ui.Progress.Value=$value}
}
function ToggleMaximize {
 if($window.WindowState -eq 'Maximized'){[Windows.SystemCommands]::RestoreWindow($window)}
 else{[Windows.SystemCommands]::MaximizeWindow($window)}
}
function DisplayStep {
 $l=Words
 for($i=0;$i -lt 4;$i++){
  $label=$ui["Step$i"]
  $label.Text=($(if($i -lt $script:step){'✓'}elseif($i -eq $script:step){'●'}else{'○'})+'  '+$l.steps[$i])
  $label.FontWeight=if($i -eq $script:step){'SemiBold'}else{'Normal'}
  $ui["StepPlate$i"].Background=if($i -eq $script:step){$window.Resources['Glass']}else{[Windows.Media.Brushes]::Transparent}
 }
 $ui.Kicker.Text=('{0:00} / 04' -f ($script:step+1))
 $ui.Heading.Text=$l.titles[$script:step];$ui.Description.Text=$l.descriptions[$script:step]
 if($ui.Language.SelectedIndex -eq 1){
  $ui.FeatureNative.Text='Native compiler'
  $ui.FeatureNativeDetail.Text='Build Windows executables with tripc.'
  $ui.FeatureOffline.Text='Offline package'
  $ui.FeatureOfflineDetail.Text='Compiler and standard library included.'
  $ui.WelcomePackage.Text='Windows x64  ·  Apache 2.0  ·  Free and open source'
 }else{
  $ui.FeatureNative.Text='Compilador nativo'
  $ui.FeatureNativeDetail.Text='Compila ejecutables de Windows con tripc.'
  $ui.FeatureOffline.Text='Paquete sin conexión'
  $ui.FeatureOfflineDetail.Text='Incluye compilador y biblioteca estándar.'
  $ui.WelcomePackage.Text='Windows x64  ·  Apache 2.0  ·  Libre y gratuito'
 }
 $ui.FolderLabel.Text=$l.folder;$ui.Browse.Content=$l.browse
 $ui.Install.Content=$l.install;$ui.Repair.Content=$l.repair;$ui.Uninstall.Content=$l.uninstall
 $ui.PathOption.Content=$l.path;$ui.Examples.Content=$l.examples;$ui.Editor.Content=$l.editor
 $configure=(ChosenAction) -ne 'Uninstall'
 $ui.PathOption.IsEnabled=$configure;$ui.Examples.IsEnabled=$configure;$ui.Editor.IsEnabled=$configure
 $ui.Back.Content=$l.back;$ui.Cancel.Content=$l.cancel
 for($i=0;$i -lt 4;$i++){$ui[(@('Welcome','Options','Review','Result')[$i])].Visibility=if($i -eq $script:step){'Visible'}else{'Collapsed'}}
 $ui.Back.IsEnabled=(!$script:busy -and $script:step -gt 0 -and !$script:done)
 $ui.Cancel.IsEnabled=!$script:cancelRequested;$ui.CloseWindow.IsEnabled=!$script:busy;$ui.Language.IsEnabled=!$script:busy
 $english=$ui.Language.SelectedIndex -eq 1
 $ui.Minimize.ToolTip=if($english){'Minimize'}else{'Minimizar'}
 $ui.Maximize.ToolTip=if($english){'Maximize or restore'}else{'Maximizar o restaurar'}
 $ui.CloseWindow.ToolTip=if($english){'Close'}else{'Cerrar'}
 foreach($caption in 'Minimize','Maximize','CloseWindow'){[Windows.Automation.AutomationProperties]::SetName($ui[$caption],$ui[$caption].ToolTip)}
 $ui.Next.IsEnabled=!$script:busy
 $ui.Next.Content=if($script:done){if($script:success){$l.finish}else{$l.retry}}elseif($script:step -eq 2){$l.go}else{$l.next}
 if($script:step -eq 2){
  $mode=ChosenAction
  $modeLabel=switch($mode){'Install'{$l.install};'Repair'{$l.repair};'Uninstall'{$l.uninstall}}
  $ui.Summary.Text="$modeLabel"+[Environment]::NewLine+$ui.Destination.Text+[Environment]::NewLine+[Environment]::NewLine
  if($mode -ne 'Uninstall'){$ui.Summary.Text+=($l.path+': '+$ui.PathOption.IsChecked+[Environment]::NewLine+$l.examples+': '+$ui.Examples.IsChecked+[Environment]::NewLine+$l.editor+': '+$ui.Editor.IsChecked)}
 }
 if($script:done){$ui.Heading.Text=if($script:success){$l.ok}else{$l.fail}}
 if($script:displayedStep -ne $script:step){
  $script:displayedStep=$script:step
  $ui.BodyScroll.ScrollToTop()
  if(MotionEnabled){
   AnimateValue $ui.Content ([Windows.UIElement]::OpacityProperty) .45 1 200
   AnimateValue $ui.Content.RenderTransform ([Windows.Media.TranslateTransform]::YProperty) 10 0 230
  }
 }

}
function ShowError([string]$s){$ui.Error.Text=$s;$ui.Error.Visibility='Visible'}
function Literal([string]$s){return "'"+$s.Replace("'","''")+"'"}
# Ignore only an entire, well-formed PowerShell progress-only stream.
# Never discard mixed CLIXML, warnings, actual errors or unparseable output.
function WorkerErrors([string]$raw) {
 if($raw -notmatch '^\s*#< CLIXML\s*'){return $raw}
 try{
  $doc=New-Object System.Xml.XmlDocument
  $doc.XmlResolver=$null
  $doc.LoadXml(($raw -replace '^\s*#< CLIXML\s*',''))
  if($doc.DocumentElement.LocalName -ne 'Objs'){return $raw}
  $elements=@($doc.DocumentElement.ChildNodes | Where-Object {$_.NodeType -eq [System.Xml.XmlNodeType]::Element})
  if($elements.Count -gt 0 -and !(@($elements | Where-Object {$_.GetAttribute('S') -ne 'progress'}).Count)){return ''}
 }catch{}
 return $raw
}
$timer=New-Object Windows.Threading.DispatcherTimer
$timer.Interval=[TimeSpan]::FromMilliseconds(250)
function CompleteSetup {
 $timer.Stop()
 # Use the Process instance that actually started the worker, retaining its
 # handle until exit. Do not infer success from progress or stderr.
 $script:proc.WaitForExit()
 $script:workerExitCode=$script:proc.ExitCode
 $script:success=($null -ne $script:workerExitCode -and $script:workerExitCode -eq 0)
 try{
  $output=$script:workerOutput.GetAwaiter().GetResult()
  $errors=WorkerErrors ($script:workerError.GetAwaiter().GetResult())
  $log=@($output.TrimEnd(),$errors.TrimEnd()) | Where-Object {$_}
  $ui.Log.Text=(@($log)+@("Setup exit code: $($script:workerExitCode)")) -join [Environment]::NewLine
 }catch{
  $ui.Log.Text="Setup exit code: $($script:workerExitCode)"+[Environment]::NewLine+"Could not read diagnostic output: $($_.Exception.Message)"
 }finally{
  $script:proc.Dispose();$script:proc=$null
  $script:busy=$false;$script:done=$true
 }
 if(!$script:success){
  $ui.Status.Text=(Words).fail
  $detail=if($ui.Language.SelectedIndex -eq 1){"Setup exit code: $($script:workerExitCode). See the installation log."}else{"Código de salida: $($script:workerExitCode). Consulta el registro de instalación."}
  ShowError $detail
 }else{SetProgress 100;$ui.Status.Text=(Words).ok}
 DisplayStep
}
$timer.Add_Tick({
 try{
  if(Test-Path -LiteralPath $script:progressFile){
   $line=[IO.File]::ReadAllText($script:progressFile)
   if($line -match '^(\d+)\|(.*)$'){SetProgress ([int]$Matches[1]);$ui.Status.Text=$Matches[2]}
  }
  if($script:proc -and $script:proc.HasExited){CompleteSetup}
 }catch{ShowError $_.Exception.Message}
})
function BeginSetup {
 $script:step=3;$script:busy=$true;$script:done=$false;$script:success=$false;$script:workerExitCode=$null
 $ui.Progress.Value=0;$ui.Status.Text=(Words).busy;$ui.Log.Text='';$ui.Error.Visibility='Collapsed'
 $script:cancelRequested=$false;$script:cancelFile=Join-Path $root 'cancel.txt';Remove-Item -LiteralPath $script:cancelFile -ErrorAction SilentlyContinue
 $script:progressFile=Join-Path $root 'progress.txt'
 Remove-Item -LiteralPath $script:progressFile -ErrorAction SilentlyContinue
 $command='$ProgressPreference=''SilentlyContinue''; [Console]::OutputEncoding=[Text.Encoding]::UTF8; $global:LASTEXITCODE=1; & '+(Literal (Join-Path $root 'setup.ps1'))+' -Quiet -Destination '+(Literal $ui.Destination.Text)+' -Action '+(ChosenAction)+' -ProgressFile '+(Literal $script:progressFile)+' -CancelFile '+(Literal $script:cancelFile)
 if(!$ui.PathOption.IsChecked){$command+=' -NoPath'};if(!$ui.Examples.IsChecked){$command+=' -NoExamples'};if($ui.Editor.IsChecked){$command+=' -Editor'}
 # -EncodedCommand otherwise maps the last command's success to 0/1.
 $command+='; exit $LASTEXITCODE'
 $encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($command))
 DisplayStep
 try{
  $info=New-Object System.Diagnostics.ProcessStartInfo
  $info.FileName=Join-Path $PSHOME 'powershell.exe'
  $info.Arguments='-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand '+$encoded
  $info.UseShellExecute=$false;$info.CreateNoWindow=$true
  $info.RedirectStandardOutput=$true;$info.RedirectStandardError=$true;$info.RedirectStandardInput=$true
  $info.StandardOutputEncoding=[Text.Encoding]::UTF8;$info.StandardErrorEncoding=[Text.Encoding]::UTF8
  $script:proc=New-Object System.Diagnostics.Process
  $script:proc.StartInfo=$info
  if(!$script:proc.Start()){throw 'Could not start setup worker.'}
  $script:workerOutput=$script:proc.StandardOutput.ReadToEndAsync()
  $script:workerError=$script:proc.StandardError.ReadToEndAsync()
  $script:proc.StandardInput.Close()
  $timer.Start()
 }catch{
  if($script:proc){$script:proc.Dispose();$script:proc=$null}
  $script:busy=$false;$script:done=$true;$script:success=$false;ShowError $_.Exception.Message;DisplayStep
 }
}
$ui.Language.Add_SelectionChanged({DisplayStep})
foreach($radio in 'Install','Repair','Uninstall'){$ui[$radio].Add_Checked({DisplayStep})}
$ui.Browse.Add_Click({
 $dialog=New-Object Windows.Forms.FolderBrowserDialog
 try{$dialog.SelectedPath=$ui.Destination.Text;if($dialog.ShowDialog() -eq 'OK'){$ui.Destination.Text=$dialog.SelectedPath}}finally{$dialog.Dispose()}
})
$ui.Cancel.Add_Click({
 if(!$script:busy){$window.Close();return}
 [IO.File]::WriteAllText($script:cancelFile,'cancel',[Text.Encoding]::ASCII)
 $script:cancelRequested=$true
 $ui.Cancel.IsEnabled=$false
})
$ui.CloseWindow.Add_Click({$window.Close()})
$ui.Minimize.Add_Click({[Windows.SystemCommands]::MinimizeWindow($window)})
$ui.Maximize.Add_Click({ToggleMaximize})
$ui.TitleDrag.Add_MouseLeftButtonDown({
 param($sender,$e)
 if($e.ClickCount -eq 2){ToggleMaximize;$e.Handled=$true;return}
 if($window.WindowState -eq 'Maximized'){
  $point=$window.PointToScreen($e.GetPosition($window))
  [Windows.SystemCommands]::RestoreWindow($window)
  $source=[Windows.PresentationSource]::FromVisual($window)
  if($source -and $source.CompositionTarget){$point=$source.CompositionTarget.TransformFromDevice.Transform($point)}
  $window.Left=$point.X-($window.ActualWidth/2);$window.Top=$point.Y-18
 }
 try{$window.DragMove()}catch [InvalidOperationException]{}
})
# WindowChrome may expose the invisible resize frame beyond the monitor work
# area while maximized. Measure the actual HWND and reserve that overlap in DIPs.
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class SetupWorkArea {
    [StructLayout(LayoutKind.Sequential)]
    struct RECT { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)]
    struct MONITORINFO { public int Size; public RECT Monitor, Work; public uint Flags; }
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr hwnd, out RECT rect);
    [DllImport("user32.dll")] static extern IntPtr MonitorFromWindow(IntPtr hwnd, uint flags);
    [DllImport("user32.dll", CharSet=CharSet.Auto)] static extern bool GetMonitorInfo(IntPtr monitor, ref MONITORINFO info);
    public static int[] Insets(IntPtr hwnd) {
        RECT r; MONITORINFO i = new MONITORINFO();
        i.Size=Marshal.SizeOf(typeof(MONITORINFO));
        if (!GetWindowRect(hwnd,out r) || !GetMonitorInfo(MonitorFromWindow(hwnd,2),ref i)) return new int[4];
        return new int[] { Math.Max(0,i.Work.Left-r.Left), Math.Max(0,i.Work.Top-r.Top),
                           Math.Max(0,r.Right-i.Work.Right), Math.Max(0,r.Bottom-i.Work.Bottom) };
    }
}
'@
function WorkAreaMargin([int[]]$insets,[double]$scaleX,[double]$scaleY){
 return [Windows.Thickness]::new(18+$insets[0]*$scaleX,18+$insets[1]*$scaleY,18+$insets[2]*$scaleX,18+$insets[3]*$scaleY)
}
function FitWorkArea {
 $margin=[Windows.Thickness]::new(18)
 if($window.WindowState -eq 'Maximized'){
  $source=[Windows.PresentationSource]::FromVisual($window)
  if($source -and $source.CompositionTarget){
   $transform=$source.CompositionTarget.TransformFromDevice
   $margin=WorkAreaMargin ([SetupWorkArea]::Insets($source.Handle)) $transform.M11 $transform.M22
  }
 }
 if(!$ui.RootLayout.Margin.Equals($margin)){$ui.RootLayout.Margin=$margin}
}
$boundsTimer=New-Object Windows.Threading.DispatcherTimer
$boundsTimer.Interval=[TimeSpan]::FromMilliseconds(60)
$boundsTimer.Add_Tick({$boundsTimer.Stop();FitWorkArea})
function ScheduleWorkArea {FitWorkArea;$boundsTimer.Stop();$boundsTimer.Start()}
$window.Add_SourceInitialized({
 $handle=([Windows.Interop.WindowInteropHelper]::new($window)).Handle
 try{[SetupShellIdentity]::Apply($handle,$env:TRIPOL_SETUP_EXE)}
 catch{Write-Warning "Taskbar identity: $($_.Exception.Message)"}
 ScheduleWorkArea
})
$window.Add_SizeChanged({ScheduleWorkArea})
$window.Add_LocationChanged({ScheduleWorkArea})
$window.Add_Closed({$boundsTimer.Stop()})

$window.Add_StateChanged({
 ScheduleWorkArea
 $geometry=if($window.WindowState -eq 'Maximized'){'M 3,0 H12 V9 M0,3 H9 V12 H0 Z'}else{'M0,0 H11 V11 H0 Z'}
 $ui.MaximizeGlyph.Data=[Windows.Media.Geometry]::Parse($geometry)
})
# Animate opacity only, never transform the bounds of a hit target.
foreach($name in 'Next','Back','Cancel','Browse','Minimize','Maximize','CloseWindow','Language','Install','Repair','Uninstall','PathOption','Examples','Editor'){
 $control=$ui[$name]
 $control.Add_MouseEnter({param($sender,$e);if((MotionEnabled) -and $sender.IsEnabled){AnimateValue $sender ([Windows.UIElement]::OpacityProperty) $sender.Opacity .94 130}})
 $control.Add_MouseLeave({param($sender,$e);if(MotionEnabled){AnimateValue $sender ([Windows.UIElement]::OpacityProperty) $sender.Opacity 1 150}})
}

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
 if($ui.Language.SelectedIndex -ne 1 -or $ui.Heading.Text -ne 'Welcome to TRIPOL'){throw 'English default language failed'}
 $margin=WorkAreaMargin @(8,8,8,48) .8 .8
 if([Math]::Abs($margin.Bottom-56.4) -gt .01 -or [Math]::Abs($margin.Left-24.4) -gt .01){throw 'Work area DPI inset calculation failed'}
 foreach($i in 0..3){
  $script:step=$i;DisplayStep
  foreach($size in @(@{W=900;H=680},@{W=740;H=570},@{W=1600;H=900})){
   # A Window without an HWND does not reliably arrange its ContentPresenter.
   # Arrange the actual wizard root at the requested client size instead.
   # Keep the tree attached so its Window resources and implicit styles resolve.
   $ui.RootLayout.Margin=if($size.W -eq 1600){$margin}else{[Windows.Thickness]::new(18)}
   $ui.RootLayout.InvalidateMeasure()
   $ui.RootLayout.Measure([Windows.Size]::new($size.W,$size.H))
   $ui.RootLayout.Arrange([Windows.Rect]::new(0,0,$size.W,$size.H))
   $inset=$ui.RootLayout.Margin
   $availableW=$size.W-$inset.Left-$inset.Right
   $availableH=$size.H-$inset.Top-$inset.Bottom
   if($ui.RootLayout.ActualHeight -gt $availableH+1 -or $ui.RootLayout.ActualWidth -gt $availableW+1){throw "Root exceeded available client area: step=$i size=$($size.W)x$($size.H) actual=$($ui.RootLayout.ActualWidth)x$($ui.RootLayout.ActualHeight) available=$availableW x $availableH"}
   foreach($name in 'Footer','Cancel','Back','Next'){
    $element=$ui[$name]
    $point=$element.TranslatePoint([Windows.Point]::new(0,0),$ui.RootLayout)
    $right=$point.X+$element.ActualWidth
    $bottom=$point.Y+$element.ActualHeight
    if($element.ActualHeight -le 0 -or $element.ActualWidth -le 0 -or $point.X -lt -1 -or $point.Y -lt -1 -or $right -gt $availableW+1 -or $bottom -gt $availableH+1){throw "Navigation outside client layout: $name step=$i size=$($size.W)x$($size.H) rect=$($point.X),$($point.Y),$right,$bottom available=$availableW x $availableH"}
   }
   if($ui.BodyScroll.ActualWidth -gt 0){
    AdaptPanel $ui.BodyScroll.ActualWidth $ui.BodyScroll.ActualHeight
    $ui.RootLayout.Measure([Windows.Size]::new($size.W,$size.H))
    $ui.RootLayout.Arrange([Windows.Rect]::new(0,0,$size.W,$size.H))
    if($ui.Content.ActualWidth -gt $ui.BodyScroll.ActualWidth+1){throw 'Main content exceeds scroll viewport'}
    if($size.W -eq 1600 -and ($ui.Content.ActualWidth -lt 900 -or $ui.Heading.FontSize -lt 32)){throw 'Wide panel did not expand'}
   }
   if($PreviewDir -and $i -eq 0){
    New-Item -ItemType Directory -Path $PreviewDir -Force | Out-Null
    # Include the window background and the root's outer margins. Rendering
    # only ActualWidth/ActualHeight cuts off the positioned visual at the edges.
    $client=[Windows.Rect]::new(0,0,$size.W,$size.H)
    $background=[Windows.Media.DrawingVisual]::new()
    $drawing=$background.RenderOpen()
    try{$drawing.DrawRectangle($window.Background,$null,$client)}finally{$drawing.Close()}
    $bitmap=[Windows.Media.Imaging.RenderTargetBitmap]::new($size.W,$size.H,96,96,[Windows.Media.PixelFormats]::Pbgra32)
    $bitmap.Render($background)
    $bitmap.Render($ui.RootLayout)
    $pixel=[byte[]]::new(4)
    $bitmap.CopyPixels([Windows.Int32Rect]::new($size.W-1,$size.H-1,1,1),$pixel,4,0)
    if($pixel[3] -ne 255){throw 'Preview is missing the window background'}
    $encoder=[Windows.Media.Imaging.PngBitmapEncoder]::new()
    $encoder.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($bitmap))
    $stream=[IO.File]::Create((Join-Path $PreviewDir "setup-$($size.W)x$($size.H).png"))
    try{$encoder.Save($stream)}finally{$stream.Dispose()}
   }
   Write-Output "Layout OK: step=$i size=$($size.W)x$($size.H) footer=$($ui.Footer.ActualHeight) content=$($ui.Content.ActualWidth)"
  }
 }
 foreach($name in 'Language','Install','PathOption','Destination','Progress','Next','CloseWindow'){
  [void]$ui[$name].ApplyTemplate()
  if(!$ui[$name].Template){throw "Missing control template: $name"}
 }
 $ui.RootLayout.Margin=[Windows.Thickness]::new(18)
 $ui.Language.SelectedIndex=0;DisplayStep
 if($ui.Heading.Text -ne 'Instalación'){throw 'Spanish wizard state failed'}
 $ui.Language.SelectedIndex=1;DisplayStep
 if($ui.Heading.Text -ne 'Installation'){throw 'English wizard state failed'}
 if(!$window.Icon -or !$ui.BrandLogo.Source -or !$ui.Pol.Source){throw 'Brand assets did not load'}
 if(!$env:TRIPOL_SETUP_EXE -or !(Test-Path -LiteralPath $env:TRIPOL_SETUP_EXE -PathType Leaf)){throw 'Launcher shell icon source missing'}
 $runs=@($ui.WelcomeCode.Inlines)
 if($runs.Count -ne 3 -or (($runs | ForEach-Object {$_.Text}) -join '') -ne 'show "Hello, TRIPOL!"'){throw 'Welcome syntax sample mismatch'}
 # Exercise the real wizard worker and completion path, not just quiet setup.
 $fixture=Join-Path ([IO.Path]::GetTempPath()) ('tripol-wizard-'+[Guid]::NewGuid().ToString('N'))
 $ui.Destination.Text=$fixture;$ui.PathOption.IsChecked=$false;$ui.Examples.IsChecked=$false;$ui.Editor.IsChecked=$false
 function CheckWizardWorker([string]$action,[bool]$expected){
  $ui[$action].IsChecked=$true
  BeginSetup
  if(!$script:proc){throw "Wizard worker failed to start: $action"}
  # CI can run without a visible desktop. Use the same completion handler
  # as the dispatcher timer after the real child process exits.
  if(!$script:proc.WaitForExit(120000)){
   try{$script:proc.Kill();$script:proc.WaitForExit()}catch{}
   throw "Wizard worker timed out: $action"
  }
  CompleteSetup
  if(!$script:done -or $script:busy -or $script:success -ne $expected){throw "Wizard completion mismatch: $action | $($ui.Log.Text)"}
  if($null -eq $script:workerExitCode -or (($script:workerExitCode -eq 0) -ne $expected)){throw "Wizard exit code mismatch: $action"}
  $words=Words
  $heading=if($expected){$words.ok}else{$words.fail}
  if($ui.Heading.Text -ne $heading){throw "Wizard heading mismatch: $action"}
  if($expected -and $ui.Error.Visibility -ne 'Collapsed'){throw "Wizard showed an error after success: $action"}
  if(!$expected -and $ui.Error.Visibility -ne 'Visible'){throw "Wizard hid a genuine failure: $action"}
  if($ui.Log.Text -notmatch 'Setup exit code: \d+'){throw 'Wizard exit code missing from diagnostics'}
 }
 try{
  $progressOnly="#< CLIXML"+[Environment]::NewLine+'<Objs xmlns="http://schemas.microsoft.com/powershell/2004/04"><Obj S="progress"/></Objs>'
  $mixed=$progressOnly.Replace('</Objs>','<S S="Error">real failure</S></Objs>')
  if((WorkerErrors $progressOnly) -ne '' -or (WorkerErrors $mixed) -cne $mixed -or (WorkerErrors 'real failure') -ne 'real failure'){throw 'Worker diagnostic filtering failed'}
  CheckWizardWorker 'Repair' $false
  if($ui.Log.Text -notmatch 'No managed installation'){throw 'Wizard lost the genuine repair error'}
  CheckWizardWorker 'Install' $true
  if(!(Test-Path -LiteralPath (Join-Path $fixture '.tripol-setup.json') -PathType Leaf) -or $ui.Log.Text -notmatch '100% Installation verified'){throw 'Wizard install verification missing'}
  CheckWizardWorker 'Uninstall' $true
  if(Test-Path -LiteralPath (Join-Path $fixture 'tripc.exe')){throw 'Wizard uninstall left compiler installed'}
 }finally{
  if($script:proc){$timer.Stop();$script:proc.Dispose();$script:proc=$null}
  Remove-Item -LiteralPath $fixture -Recurse -Force -ErrorAction SilentlyContinue
 }
 Write-Output 'WPF worker success, genuine failure, uninstall and CLIXML filtering checked'
 Write-Output 'WPF custom controls, branding, both languages, wizard states, work-area insets and footer bounds checked';exit 0
}
[void]$window.ShowDialog()
if($script:done -and !$script:success){exit 1}
exit 0
