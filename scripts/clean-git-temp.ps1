#Requires -Version 5.1
<#
.SYNOPSIS
Preview or delete old Git tmp_obj_* files; never prune Git objects or history.
.EXAMPLE
.\scripts\clean-git-temp.ps1
.EXAMPLE
.\scripts\clean-git-temp.ps1 -Delete -MinAgeHours 1
.EXAMPLE
.\scripts\clean-git-temp.ps1 -Delete -WhatIf
#>
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [string]$RepoPath = (Split-Path -Parent $PSScriptRoot),
    [switch]$Delete,
    [ValidateRange(0, 876000)]
    [double]$MinAgeHours = 24
)

$ErrorActionPreference = 'Stop'

function Assert-PlainDirectory([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force
    if (-not $item.PSIsContainer -or
        ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "Expected a real directory without a symlink/junction: $Path"
    }
}

try {
    $repoRoot = (Resolve-Path -LiteralPath $RepoPath).ProviderPath
    Assert-PlainDirectory $repoRoot
    $gitRoot = Join-Path $repoRoot '.git'
    Assert-PlainDirectory $gitRoot
    if (-not (Test-Path -LiteralPath (Join-Path $gitRoot 'HEAD') -PathType Leaf)) {
        throw "Not a supported Git checkout: missing .git/HEAD."
    }
    $objectsRoot = Join-Path $gitRoot 'objects'
    Assert-PlainDirectory $objectsRoot
    $objectsRoot = (Resolve-Path -LiteralPath $objectsRoot).ProviderPath

    # Be conservative: even Git running in another checkout blocks deletion.
    $gitProcesses = @(Get-Process | Where-Object { $_.ProcessName -match '^git($|-)' })
    $lockPaths = @('index.lock', 'HEAD.lock', 'packed-refs.lock', 'shallow.lock') |
        ForEach-Object { Join-Path $gitRoot $_ } |
        Where-Object { Test-Path -LiteralPath $_ }
    if ($Delete -and ($gitProcesses.Count -gt 0 -or @($lockPaths).Count -gt 0)) {
        throw "Deletion blocked: Git processes or Git lock files exist. Finish Git operations first; do not blindly delete lock files."
    }

    $cutoff = [DateTime]::UtcNow.AddHours(-$MinAgeHours)
    $candidates = @()
    $recentCount = 0
    # Enumerate ONLY objects/<two hex digits>/tmp_obj_*; do not recurse into packs,
    # linked worktrees, junctions, or arbitrary subdirectories.
    foreach ($directory in Get-ChildItem -LiteralPath $objectsRoot -Directory -Force) {
        if ($directory.Name -notmatch '^[0-9a-fA-F]{2}$' -or
            ($directory.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            continue
        }
        foreach ($file in Get-ChildItem -LiteralPath $directory.FullName -File -Force -Filter 'tmp_obj_*') {
            if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
            if ($file.LastWriteTimeUtc -gt $cutoff) { $recentCount++; continue }
            $candidates += $file
        }
    }
    $bytes = [long](($candidates | Measure-Object -Property Length -Sum).Sum)
    Write-Host "Repository: $repoRoot"
    Write-Host "Mode: $(if ($Delete) { 'DELETE' } else { 'PREVIEW (no changes)' })"
    Write-Host "Minimum age: $MinAgeHours hours; skipped recent files: $recentCount"
    Write-Host ('Candidates: {0}; total: {1:N3} GiB ({2:N0} bytes)' -f
        $candidates.Count, ($bytes / 1GB), $bytes)
    $candidates | Select-Object FullName, Length, LastWriteTimeUtc | Format-List | Out-Host

    if (-not $Delete) {
        Write-Host 'Preview only. Finish Git/snapshot operations, then pass -Delete to remove listed files.'
        return
    }

    $removedCount = 0
    $removedBytes = 0L
    $skippedCount = 0
    foreach ($candidate in $candidates) {
        try {
            # Recheck both path and age just before touching the file.
            Assert-PlainDirectory $repoRoot
            Assert-PlainDirectory $gitRoot
            Assert-PlainDirectory $objectsRoot
            Assert-PlainDirectory $candidate.DirectoryName
            $current = Get-Item -LiteralPath $candidate.FullName -Force
            $relative = $current.FullName.Substring($objectsRoot.Length)
            if (-not $current.FullName.StartsWith($objectsRoot + [IO.Path]::DirectorySeparatorChar,
                                                  [StringComparison]::OrdinalIgnoreCase) -or
                $relative -notmatch '^[\\/][0-9a-fA-F]{2}[\\/]tmp_obj_[^\\/]+$' -or
                ($current.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
                $current.LastWriteTimeUtc -gt $cutoff) {
                throw 'Path, attributes or age changed; skipping.'
            }
            if (@(Get-Process | Where-Object { $_.ProcessName -match '^git($|-)' }).Count -gt 0) {
                throw 'Git process detected; stop cleanup and finish Git operations first.'
            }
            if ($PSCmdlet.ShouldProcess($current.FullName, 'Delete old Git temporary object')) {
                # Detect open handles that disallow exclusive access. Release before Remove-Item.
                $handle = $null
                try {
                    $handle = [IO.File]::Open($current.FullName, [IO.FileMode]::Open,
                                              [IO.FileAccess]::Read, [IO.FileShare]::None)
                }
                finally {
                    if ($null -ne $handle) { $handle.Dispose() }
                }
                $fileBytes = $current.Length
                Remove-Item -LiteralPath $current.FullName -Force -ErrorAction Stop
                $removedCount++
                $removedBytes += $fileBytes
                Write-Host "Deleted: $($current.FullName)"
            }
        }
        catch {
            $skippedCount++
            Write-Warning "Skipped $($candidate.FullName): $($_.Exception.Message)"
        }
    }
    Write-Host ('Removed: {0}; freed: {1:N3} GiB; skipped/errors: {2}' -f
        $removedCount, ($removedBytes / 1GB), $skippedCount)
    Write-Host 'Check repository afterwards: git count-objects -vH; git fsck --full'
    if ($skippedCount -gt 0) { exit 1 }
}
catch {
    Write-Error -Message $_.Exception.Message -ErrorAction Continue
    exit 1
}
