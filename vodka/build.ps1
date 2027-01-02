# Windows x64, Git, Rustup and Visual Studio C++ with Windows SDK.
[CmdletBinding()]
param([switch]$Test)
$ErrorActionPreference = 'Stop'
$pin = 'c978c8851fe659db5a63454476f54d959ac47920'
$patch = Join-Path $PSScriptRoot 'g14.patch'
$root = Join-Path (Split-Path $PSScriptRoot) 'target'
$fix = '9772dd05ffe06e9f8d0b27c6fce45f849c30483a' # WildBarrel, Continued PR 1083
$hash = $fix.Substring(0,7) + '-' + $pin.Substring(0,7) + '-' + (Get-FileHash $patch).Hash.Substring(0,12).ToLowerInvariant()
$source = Join-Path $root "vodka-$hash"
$outDir = Join-Path $root "ViceCitadel-$hash"
function Invoke-Checked([string]$program, [string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "$program $arguments failed ($LASTEXITCODE)" }
}
New-Item -ItemType Directory -Force -Path $root | Out-Null
if (!(Test-Path $source)) {
    Invoke-Checked git @('init','--quiet',$source)
    Invoke-Checked git @('-C',$source,'-c','core.autocrlf=false','fetch','--depth=1','https://git.gtahub.st/ClemEsBot1/vodka-continued.git','refs/tags/vodka-continued-1.1.5')
    Invoke-Checked git @('-C',$source,'-c','core.autocrlf=false','checkout','--detach','FETCH_HEAD')
}
Invoke-Checked git @('-C',$source,'config','core.autocrlf','false')
Push-Location $source
$keys = 'RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','VODKA_BUILD_ID','CARGO_TARGET_DIR'
$previous = @{}
foreach ($k in $keys) { $previous[$k] = [Environment]::GetEnvironmentVariable($k) }
try {
    if ((git rev-parse HEAD) -ne $pin) { throw 'Wrong Vodka checkout' }
    $owned = Join-Path $root "owned-$fix.patch"
    git cat-file -e "$fix^" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Invoke-Checked git @('fetch','--depth=2','https://git.gtahub.st/ClemEsBot1/vodka-continued.git','refs/pull/1083/head')
    }
    Invoke-Checked git @('diff',"--output=$owned","$fix^",$fix,'--','apps/larp/src/mips.rs','crates/larp-gpu/src/texevents.rs')
    if (!(git status --porcelain --untracked-files=no)) {
        Invoke-Checked git @('apply','--check','--index',$owned,$patch)
        Invoke-Checked git @('apply','--verbose','--index','--whitespace=error',$owned,$patch)
    }
    Invoke-Checked git @('apply','--reverse','--check','--index',$owned,$patch)
    $env:CARGO_TARGET_DIR = Join-Path $source 'target'
    $env:RUSTFLAGS = '-C target-cpu=x86-64-v3'
    $env:CARGO_ENCODED_RUSTFLAGS = $null
    $env:VODKA_BUILD_ID = $hash + '-' + [datetime]::UtcNow.ToString('yyyyMMddHHmmss')
    $triple = 'x86_64-pc-windows-msvc'
    Invoke-Checked cargo @('build','--release','--locked','-p','larp','--target',$triple)
    if ($Test) {
        function Test-Selection([string]$package, [string[]]$filters) {
            $lines = & cargo test --release --locked -p $package --target $triple --lib -- @filters
            $result = $LASTEXITCODE
            $lines | Write-Host
            if ($result -ne 0 -or !($lines -match 'test result: ok. [1-9]')) { throw "Tests failed or empty for $package" }
        }
        Invoke-Checked cargo @('test','--release','--locked','-p','larp','--bin','vodka','--target',$triple,'--','mips::')
        Test-Selection 'larp-gpu' @('a_released_texture_that_owned_its_memory_lets_its_host_texture_go')
        Test-Selection 'larp-shader' @('vicecitadel_', 'join_tests::', 'opt::values::', 'kills_go_on_is_off_on_rdna2')
        Test-Selection 'larp-hle' @('pressure_wakes_a_worker_', 'pressure_frees_the_buffers_', 'pressure_releases_cache_ownership_')
        Test-Selection 'larp-gpu' @('input_copy_pool_', 'fg_headroom_', 'fg_margin_streak_', 'fg_reserve_holds_', 'fg_emergencies_', 'every_packing_order_', 'ram_pressure_requires_', 'two_growths_between_samples_',
            'only_plain_read_only_title_', 'a_title_texture_is_placed_', 'heap_growth_check_counts_', 'present_max_inflight_', 'vicecitadel_', 'ram_idle_tests::', 'only_split_depth_formats_', 'scratch_best_fit_', 'scratch_pool_', 'join_edges_overrides_', 'tool_and_runtime_publish_same_settings', 'memory_saver::', 'residency_priority::',
            'vram8::', 'effective_budget_controls_detile', 'predictions_obey_', 'predictions_need_both',
            'lazy_replay_can_select', 'lazy_transition_uses', 'release_burst_needs_', 'release_windows_expire_',
            'release_counter_wrap_', 'live_slab_reserve_', 'active_snapshots_and_recovery_', 'slab_sweep_skips_')
    }
    $exe = "target/$triple/release/vodka.exe"
    $shaders = @(Get-ChildItem 'target/shader-replace' -File)
    if (!$shaders.Count -or !($shaders | Where-Object Extension -eq '.dxil')) { throw 'Missing shader output' }
    $stage = Join-Path $outDir 'shader-replace'
    New-Item -ItemType Directory -Path $stage -Force | Out-Null
    Copy-Item $exe $outDir -Force
    foreach ($item in $shaders) { Copy-Item -LiteralPath $item.FullName -Destination $stage -Force }
    Copy-Item $patch $outDir
    Copy-Item $owned $outDir
    Copy-Item (Join-Path $PSScriptRoot 'inspect_log.py') $outDir
    Copy-Item (Join-Path $PSScriptRoot 'build.ps1') $outDir
    $licenses = Join-Path $outDir 'licenses'
    New-Item -ItemType Directory -Force -Path $licenses | Out-Null
    Copy-Item 'crates/larp-gpu/d3d12ma/LICENSE.txt' "$licenses/D3D12MA-LICENSE.txt"
    Copy-Item 'crates/larp-gpu/d3d12ma/NOTICES.txt' "$licenses/D3D12MA-NOTICES.txt"
    Copy-Item 'crates/larp-ultrawide/CREDITS.txt' "$licenses/VI-Ultrawide-CREDITS.txt"
    Get-ChildItem -File -Filter 'LICENSE*' | Copy-Item -Destination $outDir
    "ViceCitadel $env:VODKA_BUILD_ID based on https://git.gtahub.st/ClemEsBot1/vodka-continued/src/commit/$pin plus WildBarrel PR 1083 $fix" | Set-Content "$outDir/BUILD.txt"
    Write-Host "Built $outDir"
} finally {
    foreach ($k in $keys) { [Environment]::SetEnvironmentVariable($k,$previous[$k]) }
    Pop-Location
}
