# TokenQuest: one-line installer for WINDOWS 10/11.
# Paste this line in CMD or PowerShell (no need to open Ubuntu first):
#
#   powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.ps1 | iex"
#
# What it does:
#   1. Installs WSL and Ubuntu if they are missing (Microsoft's free, built-in way to run Linux on Windows).
#   2. Makes your Ubuntu user (asks for a name and password) and switches on WSL's background services.
#   3. Runs the normal installer inside Ubuntu (it asks for your free keys; Enter skips any).
#   4. Adds claude-free, claude-local, claude-launcher, claude-search ... as Windows commands, so they work in
#      any CMD or PowerShell window and folder.
#   5. Puts a "TokenQuest" shortcut on your Desktop and in the Start menu.
# Run the same line again any time to update. To remove the Windows commands and shortcuts, run it with
# FCC_REMOVE=1 set first (in CMD:  set FCC_REMOVE=1 ).

function Install-FreeClaude {
    $ErrorActionPreference = 'Continue'      # native programs write progress to stderr; we check exit codes instead
    $Raw     = 'https://raw.githubusercontent.com/iamnippon/tokenquest/main'
    $AppDir  = Join-Path $env:LOCALAPPDATA 'FreeClaudeCode'
    $BinDir  = Join-Path $AppDir 'bin'
    $Test    = $env:FCC_TEST -eq '1'          # automatic tests: no WSL changes, only the Windows parts
    $env:WSL_UTF8 = '1'                       # wsl.exe would print UTF-16 otherwise
    $Desktop = [Environment]::GetFolderPath('Desktop')
    $Programs = [Environment]::GetFolderPath('Programs')
    $Links   = @((Join-Path $Desktop 'TokenQuest.lnk'), (Join-Path $Programs 'TokenQuest.lnk'))
    $OldLinks = @((Join-Path $Desktop 'Claude Launcher.lnk'), (Join-Path $Programs 'Claude Launcher.lnk'))   # names before v3.0
    # Windows (WSLg) also copies Linux apps into the Start menu by itself, e.g. Programs\Ubuntu\Claude Launcher (Ubuntu).lnk
    $OldLinks += @(Get-ChildItem -LiteralPath $Programs -Recurse -Depth 1 -Filter 'Claude Launcher*.lnk' -ErrorAction SilentlyContinue |
                   ForEach-Object { $_.FullName })

    function Say($t)  { Write-Host ''; Write-Host "==> $t" -ForegroundColor Cyan }
    function Warn($t) { Write-Host "!! $t" -ForegroundColor Yellow }
    function Ok($t)   { Write-Host "OK $t" -ForegroundColor Green }

    # ------------------------------------------------------------------ remove (Windows parts only)
    if ($env:FCC_REMOVE -eq '1') {
        foreach ($l in $Links + $OldLinks) { Remove-Item -LiteralPath $l -ErrorAction SilentlyContinue }
        Remove-Item -LiteralPath $AppDir -Recurse -Force -ErrorAction SilentlyContinue
        $p = [Environment]::GetEnvironmentVariable('Path', 'User')
        if ($p) { [Environment]::SetEnvironmentVariable('Path', (($p -split ';') | Where-Object { $_ -and $_ -ne $BinDir }) -join ';', 'User') }
        Ok 'Removed the Windows commands and the TokenQuest shortcuts.'
        Write-Host 'Ubuntu and everything inside it are unchanged. To remove those too, open Ubuntu and run:  ~/tokenquest/uninstall.sh  (older installs: ~/free-claude-code-setup/uninstall.sh)'
        return
    }

    # ------------------------------------------------------------------ 1. Windows version
    $build = [Environment]::OSVersion.Version.Build
    if (-not [Environment]::Is64BitOperatingSystem -or $build -lt 19044) {
        Warn "This needs 64-bit Windows 11, or Windows 10 version 21H2 or newer (yours: build $build)."
        Write-Host 'Update Windows (Settings > Windows Update), then run the same line again.'
        return
    }

    function Get-Distros {
        $out = & wsl.exe -l -q 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $out) { return @() }
        return @($out | ForEach-Object { ($_ -replace "`0", '').Trim() } | Where-Object { $_ })
    }
    function Invoke-Root($Distro, $Mode, $Stdin) {
        # Runs a small root script inside Ubuntu (no password needed for wsl -u root). The script is a file,
        # so nothing has to survive Windows' quoting rules; a password only ever goes through stdin.
        $script = @'
#!/bin/bash
set -e
ensure_conf() {  # section key=value : set one value in /etc/wsl.conf, keeping everything else
  local sec=$1 kv=$2 key=${2%%=*} f=/etc/wsl.conf
  touch "$f"
  if grep -q "^\[$sec\]" "$f"; then
    sed -i "/^\[$sec\]/,/^\[/{/^$key *=/d}" "$f"
    sed -i "/^\[$sec\]/a $kv" "$f"
  else
    printf '\n[%s]\n%s\n' "$sec" "$kv" >> "$f"
  fi
}
case "$1" in
  user)
    IFS= read -r cred; cred=${cred%$'\r'}
    u=${cred%%:*}
    id "$u" >/dev/null 2>&1 || useradd -m -G sudo -s /bin/bash "$u"
    chpasswd <<< "$cred"
    ensure_conf user "default=$u"
    echo "Ubuntu user $u is ready." ;;
  systemd)
    ensure_conf boot systemd=true
    echo "Background services (systemd) switched on." ;;
esac
'@
        $tmp = Join-Path $env:TEMP ("fcc-root-{0}.sh" -f [Guid]::NewGuid().ToString('N'))
        [IO.File]::WriteAllText($tmp, ($script -replace "`r`n", "`n"))
        try {
            $lin = (& wsl.exe -d $Distro -e wslpath -a $tmp | Select-Object -First 1).Trim()
            if ($Stdin) { $Stdin | & wsl.exe -d $Distro -u root -e bash $lin $Mode }
            else { & wsl.exe -d $Distro -u root -e bash $lin $Mode }
            return ($LASTEXITCODE -eq 0)
        } finally { Remove-Item -LiteralPath $tmp -ErrorAction SilentlyContinue }
    }

    $Distro = if ($env:FCC_DISTRO) { $env:FCC_DISTRO } else { 'Ubuntu' }
    if (-not $Test) {
        if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) {
            Warn 'WSL is not available on this Windows. Update Windows, then run the same line again.'
            return
        }
        # ------------------------------------------------------------------ 2. Ubuntu
        $have = Get-Distros
        $ubuntu = @($have | Where-Object { $_ -like 'Ubuntu*' }) | Select-Object -First 1
        if ($env:FCC_DISTRO) { $ubuntu = @($have | Where-Object { $_ -eq $env:FCC_DISTRO }) | Select-Object -First 1 }
        if ($ubuntu) {
            $Distro = $ubuntu
            Ok "Ubuntu is installed ($Distro)."
        } else {
            Say 'Installing Ubuntu (free, from Microsoft; about 500 MB)'
            Write-Host 'Windows may ask for permission. If it asks you to restart, restart and run the same line again.'
            & wsl.exe --update --web-download 2>$null | Out-Null
            & wsl.exe --install -d $Distro --web-download --no-launch
            if (-not (Get-Distros | Where-Object { $_ -eq $Distro })) {
                Warn 'Ubuntu is not ready yet. Usually Windows needs a RESTART after switching on WSL.'
                Write-Host 'Restart your computer, then paste the same install line again. It continues from here.'
                Write-Host 'If it still fails: switch on virtualization in your computer''s BIOS/UEFI (Intel VT-x or AMD-V).'
                return
            }
            Ok 'Ubuntu installed.'
        }

        # ------------------------------------------------------------------ 3. Ubuntu user (not root)
        $who = (& wsl.exe -d $Distro -e whoami | Select-Object -First 1)
        if ($who) { $who = $who.Trim() }
        if (-not $who -or $who -eq 'root') {
            Say 'Create your Ubuntu user'
            Write-Host 'This is a separate login for Ubuntu (it can differ from your Windows one).'
            Write-Host 'You need its password when installing things. Nothing shows while you type the password.'
            do { $name = (Read-Host 'User name (small letters, e.g. sam)').Trim().ToLower() }
            until ($name -match '^[a-z_][a-z0-9_-]{0,30}$' -and $name -ne 'root')
            while ($true) {
                $p1 = Read-Host 'Password' -AsSecureString
                $p2 = Read-Host 'Same password again' -AsSecureString
                $b1 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($p1)
                $b2 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($p2)
                $s1 = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b1)
                $s2 = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b2)
                [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b1); [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b2)
                if ($s1 -and $s1 -eq $s2 -and $s1 -notmatch "[\r\n:]") { break }
                Warn 'The passwords were empty or different (or had a colon). Try again.'
            }
            $okUser = Invoke-Root $Distro 'user' "${name}:$s1"
            $s1 = $null; $s2 = $null
            if (-not $okUser) { Warn 'Could not create the Ubuntu user. Open Ubuntu from the Start menu once, then run this again.'; return }
            & wsl.exe --terminate $Distro | Out-Null
        } else {
            Ok "Ubuntu user: $who"
        }

        # ------------------------------------------------------------------ 4. background services (systemd)
        $pid1 = (& wsl.exe -d $Distro -u root -e ps -p 1 -o comm= | Select-Object -First 1)
        if (-not $pid1 -or $pid1.Trim() -ne 'systemd') {
            Say "Switching on WSL's background services (systemd)"
            if (Invoke-Root $Distro 'systemd' $null) {
                & wsl.exe --terminate $Distro | Out-Null
                Start-Sleep -Seconds 3
            } else { Warn 'Could not switch on systemd; the installer inside Ubuntu will explain what to do.' }
        }

        # ------------------------------------------------------------------ 5. the normal installer, inside Ubuntu
        Say 'Running the installer inside Ubuntu'
        Write-Host 'It asks for your UBUNTU password (for system packages), then your free keys (Enter skips any).'
        & wsl.exe -d $Distro --cd '~' -e /bin/bash -lc 'curl -fsSL https://raw.githubusercontent.com/iamnippon/tokenquest/main/setup.sh | bash'
        if ($LASTEXITCODE -ne 0) {
            Warn 'The installer inside Ubuntu stopped early. Run the same line again to continue (it keeps what is done).'
        }
    }

    # ------------------------------------------------------------------ 6. Windows commands (CMD and PowerShell)
    Say 'Adding the commands to Windows (CMD and PowerShell)'
    New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
    # Each command runs inside Ubuntu, in the same folder you are in on Windows. bash -i loads the
    # claude-free functions; "$@" passes your words through unchanged.
    $cmds = 'claude-free', 'claude-free-direct', 'claude-local', 'claude-local-big', 'claude-continue', 'claude-free-keys',
            'claude-free-setup', 'claude-free-usage', 'claude-free-service', 'claude-search', 'claude-write',
            'claude-make', 'claude-peek', 'claude-free-models'
    $shim = @'
@echo off
setlocal
set "D=%CD%"
if "%D:~-1%"=="\" set "D=%D%."
wsl.exe -d {DISTRO} --cd "%D%" -e /bin/bash -ic "{CMD} \"$@\"" {CMD} %*
'@
    foreach ($c in $cmds) {
        $text = $shim.Replace('{DISTRO}', $Distro).Replace('{CMD}', $c) -replace "`r?`n", "`r`n"
        [IO.File]::WriteAllText((Join-Path $BinDir "$c.cmd"), $text, [Text.Encoding]::ASCII)
    }
    # Claude Pro inside Ubuntu (named claude-pro so a Windows "claude" you may have is not hidden)
    [IO.File]::WriteAllText((Join-Path $BinDir 'claude-pro.cmd'),
        ($shim.Replace('{DISTRO}', $Distro).Replace('{CMD}', 'claude') -replace "`r?`n", "`r`n"), [Text.Encoding]::ASCII)
    $launch = "@echo off`r`nstart `"`" wsl.exe -d $Distro --cd ~ -e /bin/bash -lc `"exec ~/.local/bin/claude-launcher`"`r`n"
    [IO.File]::WriteAllText((Join-Path $BinDir 'claude-launcher.cmd'), $launch, [Text.Encoding]::ASCII)
    [IO.File]::WriteAllText((Join-Path $BinDir 'tokenquest.cmd'), $launch, [Text.Encoding]::ASCII)
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    if (-not (($userPath -split ';') -contains $BinDir)) {
        $new = if ($userPath) { "$userPath;$BinDir" } else { $BinDir }
        [Environment]::SetEnvironmentVariable('Path', $new, 'User')
    }
    $env:Path = "$env:Path;$BinDir"
    Ok "Commands added: $($cmds -join ', '), claude-pro, claude-launcher, tokenquest"

    # ------------------------------------------------------------------ 7. Desktop and Start menu shortcut
    Say 'Adding the TokenQuest shortcut (Desktop and Start menu)'
    foreach ($l in $OldLinks) { Remove-Item -LiteralPath $l -ErrorAction SilentlyContinue }
    $ico = Join-Path $AppDir 'claude-launcher.ico'
    $localIco = if ($PSScriptRoot) { Join-Path $PSScriptRoot 'assets\claude-launcher.ico' } else { '' }
    try {
        if ($localIco -and (Test-Path $localIco)) { Copy-Item $localIco $ico -Force }
        else { Invoke-WebRequest -UseBasicParsing -Uri "$Raw/assets/claude-launcher.ico" -OutFile $ico }
    } catch { Warn 'Could not download the icon; the shortcut uses the default one.' }
    # wslg.exe opens Linux windows without an extra black console window (newer WSL); wsl.exe is the fallback.
    $wslg = Join-Path $env:ProgramFiles 'WSL\wslg.exe'
    $target = if (Test-Path $wslg) { $wslg } else { Join-Path $env:SystemRoot 'System32\wsl.exe' }
    # wslg.exe does NOT accept -e/--exec (it shows a usage box); "--" works for both wslg.exe and wsl.exe
    # (tested on Windows 11, WSL 3.0.5 / WSLg 1.0.79).
    $shell = New-Object -ComObject WScript.Shell
    foreach ($l in $Links) {
        New-Item -ItemType Directory -Force -Path (Split-Path $l) | Out-Null
        $s = $shell.CreateShortcut($l)
        $s.TargetPath = $target
        $s.Arguments = "-d $Distro --cd ~ -- /bin/bash -lc `"exec ~/.local/bin/claude-launcher`""
        $s.WorkingDirectory = $env:USERPROFILE
        $s.Description = 'TokenQuest: free AI coding with Claude Code (Free, Pro and Offline)'
        $s.WindowStyle = 7          # minimized: only the launcher window shows
        if (Test-Path $ico) { $s.IconLocation = "$ico,0" }
        $s.Save()
    }
    Ok 'Shortcut added: double-click "TokenQuest" on your Desktop (or find it in the Start menu).'

    if (-not $Test) {
        $ver = (& wsl.exe -d $Distro --cd '~' -e cat .config/claude-free/version 2>$null | Select-Object -First 1)
        if ($ver) { Ok "TokenQuest version $($ver.Trim()) is installed." }
        Write-Host 'If TokenQuest was open during the update, close it and open it again to see the new version.'
    }

    Say 'Done!'
    Write-Host 'Open a NEW CMD or PowerShell window (the old ones don''t know the new commands yet), go to any folder and type:'
    Write-Host '    claude-free' -ForegroundColor Green
    Write-Host 'Or double-click  TokenQuest  on your Desktop (or type  tokenquest ).'
    Write-Host 'Tip: projects inside Ubuntu (\\wsl$\' + $Distro + '\home\...) are much faster than folders on C:.'
}

Install-FreeClaude
