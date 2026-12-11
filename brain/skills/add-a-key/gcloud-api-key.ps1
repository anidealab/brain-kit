# Makes a Google Cloud API key (Maps, Map Tiles, YouTube and the like) with gcloud and puts it where it lives,
# never shown: this brain's GitHub Actions secrets, and with -OnPc a user environment variable on the PC too.
# It enables the API, makes a key limited to it (or reuses one with the same display name), then checks it once.
# Nothing to paste: gcloud makes the key. The owner runs it once from PowerShell (it installs gcloud and signs in
# the first time); once gcloud is signed in, a PC runner job can run it too. The project needs billing linked first.
#   powershell -ExecutionPolicy Bypass -File "<brain's folder>\<repo name>\skills\add-a-key\gcloud-api-key.ps1" -Project my-project-123 -Service tile.googleapis.com -Name "Map Tiles" -Secret GOOGLE_MAP_TILES_KEY -Check "https://tile.googleapis.com/v1/3dtiles/root.json?key={KEY}"
# -Check is a URL with {KEY} where the key goes, expected to answer 200. Safe to run again.
# Plain ASCII, for Windows PowerShell 5.1 (the windows-powershell skill).
param(
    [string]$Project = '', [string]$Service = '', [string]$Name = '', [string]$Secret = '',
    [string]$Check = '', [string]$Repo = '', [switch]$OnPc
)

$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
$inJob = [bool]$env:GITHUB_ACTIONS

function G { $out = & gcloud.cmd @args 2>&1 | ForEach-Object { "$_" }; return ,$out }

function Main {
    if (-not $Project -or -not $Service -or -not $Secret) { Write-Host 'Say -Project, -Service and -Secret (and -Name for the key).'; return 1 }
    if (-not $Name) { $Name = $Secret }

    $repo = $Repo
    if (-not $repo -and $PSScriptRoot) {
        $brain = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
        $url = "$(git -C $brain remote get-url origin 2>$null)"
        if ($url -match 'github\.com[/:]([^/\s]+/[^/\s]+?)(\.git)?\s*$') { $repo = $Matches[1] }
    }
    if (-not $repo) { Write-Host 'Could not tell which repo this brain is: add -Repo owner/name.'; return 1 }

    # gcloud, installed and signed in
    if (-not (Get-Command gcloud.cmd -ErrorAction SilentlyContinue)) {
        if ($inJob) { Write-Host 'gcloud is not installed on this PC: the owner runs this once from PowerShell first.'; return 1 }
        winget install -e --id Google.CloudSDK --accept-package-agreements --accept-source-agreements | Out-Null
        $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
        if (-not (Get-Command gcloud.cmd -ErrorAction SilentlyContinue)) { Write-Host 'gcloud did not install. Run: winget install -e --id Google.CloudSDK'; return 1 }
    }
    $account = ((G auth list '--filter=status:ACTIVE' '--format=value(account)') | Where-Object { $_ -match '@' } | Select-Object -First 1)
    if (-not $account) {
        if ($inJob) { Write-Host 'gcloud is not signed in on this PC: the owner runs this once from PowerShell first.'; return 1 }
        Write-Host 'Signing gcloud in: pick the Google account that owns the project in the browser.'
        & gcloud.cmd auth login 2>&1 | Out-Host
        $account = ((G auth list '--filter=status:ACTIVE' '--format=value(account)') | Where-Object { $_ -match '@' } | Select-Object -First 1)
        if (-not $account) { Write-Host 'gcloud is still not signed in.'; return 1 }
    }
    Write-Host "gcloud is signed in as $account"

    $billing = (G billing projects describe $Project '--format=value(billingEnabled)') -join ''
    if ($billing -notmatch 'True') {
        Write-Host "The project $Project has no billing linked (or $account can't see it). Link a billing account here, then run this again:"
        Write-Host "  https://console.cloud.google.com/billing/linkedaccount?project=$Project"
        return 1
    }

    Write-Host "Turning on $Service"
    G services enable $Service apikeys.googleapis.com --project $Project | Out-Null
    if ($LASTEXITCODE -ne 0) { Write-Host 'Turning the API on failed.'; return 1 }

    $find = { (G services api-keys list --project $Project "--filter=displayName='$Name'" '--format=value(name)') | Where-Object { $_ -match '^projects/' } | Select-Object -First 1 }
    $keyName = & $find
    if ($keyName) { Write-Host "Using the key already named '$Name'" } else {
        Write-Host "Making a key named '$Name', limited to $Service"
        $made = G services api-keys create --project $Project "--display-name=$Name" "--api-target=service=$Service"
        if ($LASTEXITCODE -ne 0) { $made | Where-Object { $_ -notmatch 'keyString' } | ForEach-Object { Write-Host $_ }; return 1 }
        Remove-Variable made
        Start-Sleep -Seconds 5
        $keyName = & $find
    }
    if (-not $keyName) { Write-Host 'Could not find the key after making it.'; return 1 }

    $key = ((G services api-keys get-key-string $keyName '--format=value(keyString)') -join '').Trim()
    if ($key -notmatch '^AIza[0-9A-Za-z_-]{30,}$') { Write-Host "The key string didn't look like a Google API key: stopped."; return 1 }

    if ($OnPc) {
        [Environment]::SetEnvironmentVariable($Secret, $key, 'User')
        Write-Host "Saved on this PC as the user environment variable $Secret"
    }
    & gh secret set $Secret --repo $repo --body $key 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { Write-Host "gh couldn't set the secret on $repo (is gh signed in as its owner?)."; $key = $null; return 1 }
    Write-Host "Saved as the GitHub secret $Secret on $repo"

    if ($Check) {
        $u = $Check.Replace('{KEY}', $key)
        for ($i = 1; $i -le 6; $i++) {
            try {
                $r = Invoke-WebRequest -UseBasicParsing -Uri $u -TimeoutSec 30
                Write-Host "Check: $($r.StatusCode), it works."; break
            } catch {
                $code = 0; $body = ''
                if ($_.Exception.Response) {
                    $code = [int]$_.Exception.Response.StatusCode
                    try { $body = (New-Object IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd() } catch {}
                }
                $body = $body.Replace($key, '***')
                Write-Host "Check try ${i}: $code $($body.Substring(0, [Math]::Min(400, $body.Length)))"
                if ($code -ne 403 -or $i -eq 6) { break }
                Start-Sleep -Seconds 30   # a new key or API can take a minute to work
            }
        }
        $u = $null
    }
    $key = $null
    Write-Host "Done. Tell the agent: $Secret is in."
    return 0
}

& {
    $code = Main
    exit ([int]($code | Select-Object -Last 1))
}
