# Determinism Test for World Generation
# Ensures seeded world generation produces identical results

param(
    [int]$Port = 8010,
    [string]$ServerHost = "127.0.0.1",
    [int]$TestRuns = 3
)

Write-Host "🔄 World Generation Determinism Test" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Yellow

$baseUrl = "http://$ServerHost`:$Port"

# Function to create a world and return its bundle hash
function New-WorldBundleHash {
    param([string]$worldName, [int]$seed)

    $worldData = @{
        name = $worldName
        description = "Determinism test world"
        center_chunk = "C_0_0"
        seed = $seed
    } | ConvertTo-Json

    try {
        $response = Invoke-WebRequest -Uri "$baseUrl/api/worlds/" -Method POST -Body $worldData -ContentType "application/json" -TimeoutSec 30
        if ($response.StatusCode -eq 200) {
            $world = $response.Content | ConvertFrom-Json

            # Create a stable hash of the bundle data
            $bundleJson = $world.bundle | ConvertTo-Json -Depth 10 -Compress
            $hash = [System.BitConverter]::ToString([System.Security.Cryptography.SHA256]::Create().ComputeHash([System.Text.Encoding]::UTF8.GetBytes($bundleJson))).Replace("-", "").ToLower()

            return @{
                Hash = $hash
                WorldId = $world.id
                Biome = $world.biome
                Chunks = $world.chunks
            }
        }
    } catch {
        Write-Host "❌ Failed to create world: $_" -ForegroundColor Red
        return $null
    }
}

# Test determinism across multiple runs
$hashes = @()
$results = @()

Write-Host "Running $TestRuns determinism tests..." -ForegroundColor Blue

for ($i = 1; $i -le $TestRuns; $i++) {
    Write-Host "  Test run $i..." -ForegroundColor Cyan

    $result = New-WorldBundleHash -worldName "DeterminismTest_$i" -seed 12345
    if ($result) {
        $hashes += $result.Hash
        $results += $result
        Write-Host "    ✅ Hash: $($result.Hash.Substring(0, 16))..." -ForegroundColor Green
        Write-Host "    📊 Biome: $($result.Biome), Chunks: $($result.Chunks)" -ForegroundColor Gray
    } else {
        Write-Host "    ❌ Test run $i failed" -ForegroundColor Red
        exit 1
    }

    # Small delay between tests
    Start-Sleep -Seconds 1
}

# Check if all hashes are identical
$uniqueHashes = $hashes | Select-Object -Unique
if ($uniqueHashes.Count -eq 1) {
    Write-Host "" -ForegroundColor White
    Write-Host "🎯 DETERMINISM TEST PASSED!" -ForegroundColor Green
    Write-Host "All $TestRuns world generations produced identical results." -ForegroundColor Green
    Write-Host "Hash: $($uniqueHashes[0])" -ForegroundColor Cyan
} else {
    Write-Host "" -ForegroundColor White
    Write-Host "❌ DETERMINISM TEST FAILED!" -ForegroundColor Red
    Write-Host "World generation is not deterministic. Found $($uniqueHashes.Count) different hashes:" -ForegroundColor Red

    for ($i = 0; $i -lt $hashes.Count; $i++) {
        $status = if ($hashes[$i] -eq $hashes[0]) { "✅" } else { "❌" }
        Write-Host "  Run $($i+1): ${status} $($hashes[$i].Substring(0, 16))..." -ForegroundColor (if ($hashes[$i] -eq $hashes[0]) { "Green" } else { "Red" })
    }

    Write-Host "" -ForegroundColor White
    Write-Host "💡 This indicates:" -ForegroundColor Yellow
    Write-Host "  • RNG not properly seeded" -ForegroundColor White
    Write-Host "  • Non-deterministic operations in worldgen" -ForegroundColor White
    Write-Host "  • Time-based or external entropy sources" -ForegroundColor White

    exit 1
}

# Additional validation: Check that worlds have expected properties
Write-Host "" -ForegroundColor White
Write-Host "🔍 Additional Validation:" -ForegroundColor Blue

$firstResult = $results[0]
$validationPassed = $true

if ($firstResult.Chunks -ne 9) {
    Write-Host "❌ Expected 9 chunks, got $($firstResult.Chunks)" -ForegroundColor Red
    $validationPassed = $false
}

if (-not $firstResult.Biome) {
    Write-Host "❌ Missing biome information" -ForegroundColor Red
    $validationPassed = $false
}

if ($validationPassed) {
    Write-Host "✅ All validation checks passed" -ForegroundColor Green
} else {
    Write-Host "❌ Some validation checks failed" -ForegroundColor Red
    exit 1
}

Write-Host "" -ForegroundColor White
Write-Host "🎉 DETERMINISM VERIFICATION COMPLETE" -ForegroundColor Green
Write-Host "World generation is properly seeded and reproducible." -ForegroundColor Green