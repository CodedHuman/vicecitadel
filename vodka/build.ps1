# Windows x64, Git, Rustup and Visual Studio C++ with Windows SDK.
[CmdletBinding()]
param([switch]$Test)
$ErrorActionPreference = 'Stop'
$pin = '0f331e0875b1fec4acfb663a098a4d4bd7bc0fdc'
$patch = Join-Path $PSScriptRoot 'g14.patch'
$root = Join-Path (Split-Path $PSScriptRoot) 'target'
$hash = (Get-FileHash $patch).Hash.Substring(0,12).ToLowerInvariant()
$source = Join-Path $root "vodka-$hash"
$outDir = Join-Path $root "ViceCitadel-$hash"
function Invoke-Checked([string]$program, [string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "$program $arguments failed ($LASTEXITCODE)" }
}
New-Item -ItemType Directory -Force -Path $root | Out-Null
if (!(Test-Path $source)) {
    Invoke-Checked git @('init','--quiet',$source)
    Invoke-Checked git @('-C',$source,'-c','core.autocrlf=false','fetch','--depth=1','https://github.com/skuza-oss/vodka.git',$pin)
    Invoke-Checked git @('-C',$source,'-c','core.autocrlf=false','checkout','--detach',$pin)
}
Invoke-Checked git @('-C',$source,'config','core.autocrlf','false')
Push-Location $source
$keys = 'RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','VODKA_BUILD_ID','CARGO_TARGET_DIR'
$previous = @{}
foreach ($k in $keys) { $previous[$k] = [Environment]::GetEnvironmentVariable($k) }
try {
    if ((git rev-parse HEAD) -ne $pin) { throw 'Wrong Vodka checkout' }
    if (!(git status --porcelain --untracked-files=no)) {
        Invoke-Checked git @('apply','--index','--whitespace=error',$patch)
    }
    Invoke-Checked git @('apply','--reverse','--check','--index',$patch)
    $env:CARGO_TARGET_DIR = Join-Path $source 'target'
    $env:RUSTFLAGS = '-C target-cpu=x86-64-v3'
    $env:CARGO_ENCODED_RUSTFLAGS = $null
    $env:VODKA_BUILD_ID = $hash + '-' + [datetime]::UtcNow.ToString('yyyyMMddHHmmss')
    $triple = 'x86_64-pc-windows-msvc'
    Invoke-Checked cargo @('build','--release','--locked','-p','larp','--target',$triple)
    if ($Test) {
        foreach ($pattern in 'vicecitadel_', 'short_lived_copies_need_few_heaps', 'tight_cards_keep_a_wider_target_margin_and_smaller_reserve', 'an_eight_gb_card_keeps_room', 'capped_card_overrun', 'staggered_lifetimes_stay_within_the_bound',
            'geometry_chunks_have_4_mib', 'geometry_spares_and_put_back', 'trim_idle_card_spare_quotas',
            'kinds_lock_independently', 'fixed_chunks_have_small_card', 'lazy_replay_can_select', 'lazy_transition_uses',
            'predictions_need_both_ram_limits', 'heap_names_distinguish_kinds') {
            Invoke-Checked cargo @('test','--release','--locked','-p','larp-gpu','--target',$triple,'--lib',$pattern)
        }
    }
    $exe = "target/$triple/release/vodka.exe"
    $shaders = @(Get-ChildItem 'target/shader-replace' -File)
    if (!$shaders.Count -or !($shaders | Where-Object Extension -eq '.dxil')) { throw 'Missing shader output' }
    $stage = Join-Path $outDir 'shader-replace'
    New-Item -ItemType Directory -Path $stage -Force | Out-Null
    Copy-Item $exe $outDir -Force
    foreach ($item in $shaders) { Copy-Item -LiteralPath $item.FullName -Destination $stage -Force }
    Copy-Item $patch $outDir
    Copy-Item (Join-Path $PSScriptRoot 'inspect_log.py') $outDir
    Copy-Item (Join-Path $PSScriptRoot 'build.ps1') $outDir
    $licenses = Join-Path $outDir 'licenses'
    New-Item -ItemType Directory -Force -Path $licenses | Out-Null
    Copy-Item 'crates/larp-gpu/d3d12ma/LICENSE.txt' "$licenses/D3D12MA-LICENSE.txt"
    Copy-Item 'crates/larp-gpu/d3d12ma/NOTICES.txt' "$licenses/D3D12MA-NOTICES.txt"
    Copy-Item 'crates/larp-ultrawide/CREDITS.txt' "$licenses/VI-Ultrawide-CREDITS.txt"
    Get-ChildItem -File -Filter 'LICENSE*' | Copy-Item -Destination $outDir
    "ViceCitadel $env:VODKA_BUILD_ID based on https://github.com/skuza-oss/vodka/commit/$pin" | Set-Content "$outDir/BUILD.txt"
    Write-Host "Built $outDir"
} finally {
    foreach ($k in $keys) { [Environment]::SetEnvironmentVariable($k,$previous[$k]) }
    Pop-Location
}
