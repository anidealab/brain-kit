# Sets up the PC runner for this brain, or sets it up again: GitHub's Actions runner, registered with
# this brain's repo under the label my-pc (and gpu with an NVIDIA card), started hidden each time you
# sign in to Windows, under your own account, so AI agents can run jobs on this PC while you're signed in
# (a locked screen is fine).
#   powershell -ExecutionPolicy Bypass -File skills\my-pc\setup-runner.ps1 [-Repo owner/name] [-Root folder]
# The runner goes in the brain's folder on this PC, which this finds by itself (Find-Root, below). It needs no password and no admin rights. Only on a PC set up before, with the runner as a Windows
# service, it asks for admin rights once, to take that service off. Safe to run again.
#   ... setup-runner.ps1 -StartupOnly
# changes only how a runner that's already set up starts (the sign-in task below), and nothing else: for a
# PC whose runner was set up by an earlier kit. It needs no GitHub sign-in.
# How agents use the runner: skills/my-pc/SKILL.md. Works in Windows PowerShell 5.1.
param([string]$Repo = '', [string]$Root = '', [switch]$StartupOnly)
$ErrorActionPreference = 'Stop'

function Find-First($paths) { foreach ($p in $paths) { if ($p -and (Test-Path $p)) { return $p } }; return $null }
function Find-Gh {
  $c = Get-Command gh -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { return $c.Source }
  return Find-First @("$env:ProgramFiles\GitHub CLI\gh.exe", "$env:LOCALAPPDATA\Programs\GitHub CLI\gh.exe")
}
# Runs a program without Windows PowerShell 5.1 turning what it writes to stderr into errors.
function Native([scriptblock]$Block) {
  $old = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  try { & $Block } finally { $ErrorActionPreference = $old }
}
function Yes($q) { $a = Read-Host "$q [Y/n]"; return -not ($a -match '^\s*[Nn]') }
# Adds a folder to your own PATH (no admin needed), which the runner reads each time it starts, and to this window's.
function Add-UserPath($dir) {
  $all = @(([Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')) -split ';' | ForEach-Object { $_.TrimEnd('\') })
  if ($all -contains $dir.TrimEnd('\')) { return $false }
  $p = [Environment]::GetEnvironmentVariable('Path', 'User')
  [Environment]::SetEnvironmentVariable('Path', ((@($p.TrimEnd(';'), $dir) | Where-Object { $_ }) -join ';'), 'User')
  $env:Path = "$env:Path;$dir"
  return $true
}
function Quote($s) { "'" + "$s".Replace("'", "''") + "'" }
# The brain's folder on this PC, which holds the runner, the logs, the tools and the brain's copy. Its
# name isn't fixed: the installer makes C:\ai-link-ail, and a PC set up by an earlier kit has
# C:\AI-Brain-Link and keeps it. So it's found: the folder this copy of the brain is in, when that's one
# the kit made; else one the kit made on any fixed drive, the one with a runner in it first; else the
# new name, to be made.
function Find-Root {
  $names = 'ai-link-ail', 'AI-Brain-Link'
  $own = Split-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) -Parent
  if ($own -and (($names -contains (Split-Path $own -Leaf)) -or (Test-Path (Join-Path $own '_runner')))) { return $own }
  $drives = @('C:') + @(Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' -ErrorAction SilentlyContinue | ForEach-Object { $_.DeviceID } | Where-Object { $_ -ne 'C:' })
  $found = @(foreach ($d in $drives) { foreach ($n in $names) { if (Test-Path "$d\$n") { "$d\$n" } } })
  $withRunner = $found | Where-Object { Test-Path (Join-Path $_ '_runner\.runner') } | Select-Object -First 1
  if ($withRunner) { return $withRunner }
  if ($found) { return $found[0] }
  return 'C:\ai-link-ail'
}
if (-not $Root) { $Root = Find-Root }

$runner = Join-Path $Root '_runner'
# A runner that's set up knows its own repo and name (its .runner file), which -StartupOnly goes by.
$registered = $null
try { if (Test-Path (Join-Path $runner '.runner')) { $registered = Get-Content -LiteralPath (Join-Path $runner '.runner') -Raw | ConvertFrom-Json } } catch { }
if ($StartupOnly -and -not $Repo -and "$($registered.gitHubUrl)" -match 'github\.com/([^/\s]+/[^/\s]+?)/?\s*$') { $Repo = $Matches[1] }
if (-not $Repo) {
  $brain = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
  $url = "$(Native { git -C $brain remote get-url origin 2>$null })"
  if ($url -match 'github\.com[/:]([^/\s]+/[^/\s]+?)(\.git)?\s*$') { $Repo = $Matches[1] }
}
if (-not $Repo -and -not $StartupOnly) { $Repo = (Read-Host "Your brain's repo on GitHub, as owner/name").Trim() }

$code = 0
$account = [Security.Principal.WindowsIdentity]::GetCurrent().Name
# One name per runner folder, so a second runner in another folder gets its own.
$taskName = 'AI Brain Link runner - ' + (Split-Path $Root -Leaf)
$runKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$listener = Join-Path $runner 'bin\Runner.Listener.exe'
# What an earlier kit started the runner with: a script for Windows' script host that started a hidden
# PowerShell loop. Stopped and deleted here, since the task below does the same job without them.
$oldStarter = Join-Path $runner 'start-runner.ps1'
$oldLauncher = Join-Path $runner 'start-runner.js'

# Stops this folder's runner if it's going (from an earlier run of this setup), so it can be registered again.
function Stop-ThisRunner {
  # Turned off first, or its every-minute trigger could start the runner again while this works.
  Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue | Disable-ScheduledTask -ErrorAction SilentlyContinue | Out-Null
  Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue | Stop-ScheduledTask -ErrorAction SilentlyContinue
  # The old loop first, or it would start the runner again; then the runner (after it has updated itself
  # it runs from bin.<version>, which bin points at).
  $mine = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
    ("$($_.CommandLine)" -like "*$oldStarter*") -or ("$($_.CommandLine)" -like "*$oldLauncher*") -or ("$($_.ExecutablePath)" -like "$runner\bin*")
  } | Sort-Object { if ("$($_.ExecutablePath)" -like "$runner\bin*") { 1 } else { 0 } })
  foreach ($p in $mine) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
  if ($mine) { Start-Sleep -Seconds 2 }
  Remove-Item -LiteralPath $oldStarter, $oldLauncher -Force -ErrorAction SilentlyContinue
}
function Old-Services { @(Get-CimInstance Win32_Service -Filter "Name LIKE 'actions.runner.%'" -ErrorAction SilentlyContinue | Where-Object { "$($_.PathName)" -like "*$runner\bin\*" }) }

try {
  $gh = Find-Gh
  if ($StartupOnly) {
    if (-not $registered -or -not (Test-Path $listener)) { throw "There's no runner set up in $runner to change. To set one up, run this without -StartupOnly." }
  } elseif (-not $gh) { throw "GitHub's command line tool (gh) isn't installed. Run the brain's installer first, or: winget install --id GitHub.cli -e" }
  foreach ($d in $Root, $runner, (Join-Path $Root '_logs'), (Join-Path $Root 'Tools')) { New-Item -ItemType Directory -Force -Path $d | Out-Null }

  # A PC set up before ran the runner as a Windows service, with the owner's password. Taking the service
  # off needs admin rights, so they're asked for here, once, and only then. If they're refused, nothing
  # has changed and the old runner goes on as it was.
  $old = Old-Services
  if ($old) {
    Write-Host 'This PC runs its runner the older way, as a Windows service with your password. This moves it to starting when you sign in, with no password: Windows asks for admin rights once, to take the old service off.' -ForegroundColor Cyan
    $names = ($old | ForEach-Object { Quote $_.Name }) -join ','
    # The service's files belong to Administrators, so they're given back to the owner: the runner can
    # then update itself, and git doesn't call its checkouts "dubious ownership".
    $cmd = "foreach (`$s in @($names)) { Stop-Service `$s -Force -ErrorAction SilentlyContinue; sc.exe delete `$s | Out-Null }; " +
      "Remove-Item -LiteralPath $(Quote (Join-Path $runner '.service')) -Force -ErrorAction SilentlyContinue; " +
      "icacls $(Quote $runner) /setowner $(Quote $account) /T /C /Q | Out-Null; " +
      "icacls $(Quote $runner) /grant $(Quote ($account + ':(OI)(CI)F')) /T /C /Q | Out-Null"
    $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($cmd))
    try { Start-Process powershell -Verb RunAs -Wait -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -EncodedCommand $enc" }
    catch { throw "Admin rights weren't given, so nothing changed: the runner goes on as it was. Paste the same command again when you're ready." }
    Start-Sleep -Seconds 2
    if (Old-Services) { throw "The old runner service couldn't be taken off, so it goes on as it was. Ask an agent, and say what this window showed." }
    Write-Host 'The old service is off.'
  }
  Stop-ThisRunner

  if (-not $StartupOnly) {
  # Git's installer can leave Git off the PATH (an owner's PC, 22 Oct 2026). Jobs and gh need Git, so
  # it's added to your own PATH, which the runner reads when it starts.
  $gitCmd = Join-Path $env:ProgramFiles 'Git\cmd'
  if (Test-Path (Join-Path $gitCmd 'git.exe')) {
    if (Add-UserPath $gitCmd) { Write-Host "Added Git to your PATH." }
  }

  Write-Host 'Letting your account run scripts (RemoteSigned), which the runner needs...'
  # It saves the setting, then throws "Security error." whenever a narrower scope overrides it, which
  # this script's own -ExecutionPolicy Bypass always does; -ErrorAction can't stop that kind of error,
  # so it's caught, and only the check below counts (an owner's PC, 22 Oct 2026).
  try { Set-ExecutionPolicy RemoteSigned -Scope CurrentUser -Force -ErrorAction Stop } catch { }
  if ((Get-ExecutionPolicy -Scope CurrentUser) -notin 'RemoteSigned', 'Unrestricted', 'Bypass') {
    Write-Host "  It didn't change (a policy on this PC may set it). If jobs fail with a script policy error, tell an agent." -ForegroundColor Yellow
  }

  if (-not (Test-Path (Join-Path $runner 'bin\Runner.Listener.exe'))) {
    $tag = "$(Native { & $gh api repos/actions/runner/releases/latest --jq .tag_name })".Trim()
    if ($tag -notmatch '^v(\d+\.\d+\.\d+)$') { throw "Couldn't find the latest version of GitHub's runner ('$tag'). Check the internet connection and run this again." }
    $ver = $Matches[1]
    $arch = if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { 'arm64' } else { 'x64' }
    $zip = Join-Path $env:TEMP "actions-runner-win-$arch-$ver.zip"
    Write-Host "Downloading GitHub's runner $ver..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $ProgressPreference = 'SilentlyContinue' # the progress bar makes downloads very slow in PowerShell 5.1
    # Through gh first: GitHub's plain release-download links can answer 504 for hours while gh's route, through
    # its API, works (8 Nov 2026). The plain link is the fallback.
    Native { & $gh release download "v$ver" --repo actions/runner --pattern "actions-runner-win-$arch-$ver.zip" --clobber --dir $env:TEMP 2>&1 } | Out-Null
    if ($LASTEXITCODE -ne 0) { Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/actions/runner/releases/download/v$ver/actions-runner-win-$arch-$ver.zip" -OutFile $zip }
    Expand-Archive -Path $zip -DestinationPath $runner -Force
    Remove-Item $zip -Force
  }
  Set-Location $runner
  # Called directly rather than through config.cmd, so cmd.exe can't trip on anything in an argument.

  function Remove-OldRegistration {
    if (-not (Test-Path '.runner')) { return }
    Write-Host 'Removing the old registration first...'
    $rt = "$(Native { & $gh api -X POST "repos/$Repo/actions/runners/remove-token" --jq .token })".Trim()
    if ($rt) { Native { & $listener remove --token $rt } | Out-Host }
    if (Test-Path '.runner') { # GitHub had already forgotten it, or the removal failed: clear it here
      Remove-Item '.runner', '.credentials', '.credentials_rsaparams', '.service' -Force -ErrorAction SilentlyContinue
    }
  }

  $name = $env:COMPUTERNAME
  $labels = 'my-pc'
  if (Get-CimInstance Win32_VideoController | Where-Object { $_.Name -match 'NVIDIA' }) { $labels = 'my-pc,gpu' }
  $ok = $false
  for ($try = 1; $try -le 2 -and -not $ok; $try++) {
    Remove-OldRegistration
    $token = "$(Native { & $gh api -X POST "repos/$Repo/actions/runners/registration-token" --jq .token })".Trim()
    if (-not $token) { throw "GitHub didn't hand over a runner token for $Repo. Check the repo is yours and that gh is signed in (gh auth status)." }
    Native { & $listener configure --unattended --url "https://github.com/$Repo" --token $token --name $name --labels $labels --work _work --replace } | Out-Host
    $ok = ($LASTEXITCODE -eq 0) -and (Test-Path '.runner')
  }
  if (-not $ok) { throw "The runner couldn't be registered. Ask an agent, and say what the window showed." }

  } # the end of what only a full setup does

  # The sign-in task starts GitHub's runner program itself. Windows' own console host, in its windowless
  # mode, is what keeps a console program from opening a window; there's no script in between. The task
  # has two triggers: your sign-in, and every minute, which does nothing while the runner is going
  # (IgnoreNew) and starts it again within a minute whenever it has stopped: after the runner updates
  # itself, or when a job ends it to have the PATH read fresh, since Windows gives each start the PATH as
  # it is then.
  $conhost = Join-Path $env:SystemRoot 'System32\conhost.exe'
  $startArgs = '--headless "' + $listener + '" run'

  Write-Host 'Making it start, hidden, each time you sign in...'
  $how = 'task'
  try {
    $action = New-ScheduledTaskAction -Execute $conhost -Argument $startArgs -WorkingDirectory $runner
    $atSignIn = New-ScheduledTaskTrigger -AtLogOn -User $account
    $everyMinute = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 1)
    $principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
    # On battery too, and at normal priority: a task's default, below normal, would slow every job.
    $settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -Priority 4
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $atSignIn, $everyMinute -Principal $principal -Settings $settings -Description 'Starts the PC runner for your AI brain, hidden, when you sign in, and again if it ever stops. Set up by skills\my-pc\setup-runner.ps1 in your brain.' -Force | Out-Null
    Remove-ItemProperty -Path $runKey -Name $taskName -ErrorAction SilentlyContinue
  } catch {
    # Where Windows won't let an account make a sign-in task without admin rights, its own startup list
    # starts the runner at sign-in the same way. Nothing there starts it again if it stops: signing out
    # and in does.
    Set-ItemProperty -Path $runKey -Name $taskName -Value ('"' + $conhost + '" ' + $startArgs)
    $how = 'startup'
  }
  if ($how -eq 'task') { Start-ScheduledTask -TaskName $taskName } else { Start-Process $conhost -ArgumentList $startArgs -WorkingDirectory $runner }

  if ($StartupOnly) {
    # No GitHub sign-in here, so "going" is the runner's own program still running after a few seconds.
    $going = $null
    for ($i = 0; $i -lt 12 -and -not $going; $i++) {
      Start-Sleep -Seconds 5
      $going = Get-CimInstance Win32_Process -Filter "Name = 'Runner.Listener.exe'" -ErrorAction SilentlyContinue | Where-Object { "$($_.ExecutablePath)" -like "$runner\bin*" }
    }
    if (-not $going) { throw "The runner's start-up was changed, but the runner isn't going. Sign out and in again; if jobs still wait, ask an agent, and say what this window showed." }
    Write-Host ''
    Write-Host "The PC runner '$($registered.agentName)' now starts the newer way, and it's going." -ForegroundColor Green
    Write-Host "It starts by itself, hidden, whenever you sign in to Windows, as before. Nothing else changed."
    exit 0
  }

  Write-Host 'Adding "AnIdeaLab job window" to your Start menu (search for it to watch jobs as they run)...'
  $watch = Join-Path $Root 'Tools\watch-jobs.ps1'
  Copy-Item (Join-Path $PSScriptRoot 'watch-jobs.ps1') $watch -Force
  # In the Start menu, found by searching, not on the desktop (since brain update 14).
  # A runner in another folder (a second one, or a test) gets its own, so the first one's stays.
  $desk = [Environment]::GetFolderPath('Desktop')
  $leaf = Split-Path $Root -Leaf
  $tail = if ('ai-link-ail', 'AI-Brain-Link' -contains $leaf) { '' } else { " ($leaf)" }
  $shell = New-Object -ComObject WScript.Shell
  # An earlier kit's desktop shortcut to this window goes: "AI Link - live jobs", or "AI Brain Link -
  # live jobs" before update 13. One opening another folder's window that's still there stays.
  foreach ($old in "AI Link - live jobs$tail.lnk", "AI Brain Link - live jobs$tail.lnk") {
    $p = Join-Path $desk $old
    if (-not (Test-Path -LiteralPath $p)) { continue }
    $m = [regex]::Match("$($shell.CreateShortcut($p).Arguments)", '-File "([^"]+)"')
    $elsewhere = $m.Success -and ($m.Groups[1].Value -ine $watch) -and (Test-Path -LiteralPath $m.Groups[1].Value)
    if (-not $elsewhere) { Remove-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue }
  }
  $lnk = $shell.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Programs')) "AnIdeaLab job window$tail.lnk"))
  $lnk.TargetPath = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
  $lnk.Arguments = '-NoExit -ExecutionPolicy Bypass -File "' + $watch + '"'
  # AnIdeaLab's mark as its icon (the profile picture's, 24 Nov 2026), not PowerShell's
  $ico = Join-Path $Root 'Tools\anidealab.ico'
  Copy-Item (Join-Path $PSScriptRoot 'anidealab.ico') $ico -Force -ErrorAction SilentlyContinue
  if (Test-Path $ico) { $lnk.IconLocation = "$ico,0" }
  $lnk.Save()

  Write-Host ''
  if (Yes "Keep this PC awake while it's plugged in, so Claude can do what you ask when you're away from it? The screen still turns off as usual.") {
    Native { powercfg /change standby-timeout-ac 0 } | Out-Null
    $awake = $LASTEXITCODE -eq 0
    Native { powercfg /change hibernate-timeout-ac 0 } | Out-Null
    if ($awake -and $LASTEXITCODE -eq 0) { Write-Host 'Done: it no longer sleeps while plugged in.' }
    else { Write-Host "Windows didn't let that change here. To do it, open PowerShell as administrator and paste: powercfg /change standby-timeout-ac 0; powercfg /change hibernate-timeout-ac 0" -ForegroundColor Yellow }
  }

  # Done only once GitHub sees the runner online, so nobody is told it worked when it didn't.
  $state = ''
  for ($i = 0; $i -lt 18 -and $state -ne 'online'; $i++) {
    Start-Sleep -Seconds 5
    try { $list = Native { & $gh api "repos/$Repo/actions/runners" } | Out-String | ConvertFrom-Json } catch { $list = $null }
    $state = "$(($list.runners | Where-Object { $_.name -eq $name } | Select-Object -First 1).status)"
  }
  if ($state -ne 'online') { throw "The runner is installed, but GitHub doesn't see it online yet ($(if ($state) { "it says $state" } else { 'it isn''t listed' })). Run this again, or ask an agent, and say what this window showed." }
  Write-Host ''
  Write-Host "The PC runner '$name' is set up, and GitHub sees it online." -ForegroundColor Green
  Write-Host "It starts by itself, hidden, whenever you sign in to Windows, so agents can run jobs while you're signed in (a locked screen is fine)."
} catch {
  Write-Host ''
  Write-Host "Something went wrong: $($_.Exception.Message)" -ForegroundColor Red
  $code = 1
}
exit $code
