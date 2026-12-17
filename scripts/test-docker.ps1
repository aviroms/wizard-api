# Build and test a temporary container without Wizard, n8n or wizard-net.
# Run from a clone of the review branch, only after approving local validation.
$ErrorActionPreference = 'Stop'
function Invoke-Docker {
    & docker @args
    if ($LASTEXITCODE -ne 0) { throw "Docker command failed (exit $LASTEXITCODE)" }
}

$previousSecrets = $env:WIZARD_SECRETS_DIR
$previousConfig = $env:WIZARD_CONFIG_DIR
$id = [Guid]::NewGuid().ToString('N')
$temp = Join-Path ([System.IO.Path]::GetTempPath()) "wizard-api-smoke-$id"
$name = "wizard-api-smoke-$id"
$created = $false
Push-Location (Join-Path $PSScriptRoot '..')
try {
    $secrets = Join-Path $temp 'secrets'
    $config = Join-Path $temp 'config'
    $envFile = Join-Path $temp 'test.env'
    New-Item -ItemType Directory -Path $secrets, $config -Force | Out-Null
    Set-Content -Path (Join-Path $secrets 'fixture.txt') -Value 'synthetic' -Encoding ASCII
    Set-Content -Path (Join-Path $config 'fixture.txt') -Value 'synthetic' -Encoding ASCII
    Set-Content -Path $envFile -Value '# Synthetic test only' -Encoding ASCII
    $env:WIZARD_SECRETS_DIR = $secrets
    $env:WIZARD_CONFIG_DIR = $config

    $composeArgs = @('compose', '--env-file', $envFile, '-p', 'wizard-api-issue3-smoke', '-f', 'compose.yaml')
    Invoke-Docker @composeArgs config --quiet
    $rendered = (Invoke-Docker @composeArgs config --format json | Out-String) | ConvertFrom-Json
    $service = $rendered.services.'wizard-api'
    if ($service.ports -or !$rendered.networks.'wizard-net'.external -or
        $rendered.networks.'wizard-net'.name -ne 'wizard-net' -or
        !$service.read_only -or $service.user -ne '10001:10001') {
        throw 'Unexpected rendered Compose configuration'
    }
    foreach ($target in @('/run/secrets', '/run/config')) {
        $mount = @($service.volumes | Where-Object { $_.target -eq $target })
        if ($mount.Count -ne 1 -or !$mount[0].read_only -or
            $mount[0].bind.create_host_path -eq $true) {
            throw "Unexpected mount: $target"
        }
    }
    Write-Host 'PASS: Compose configuration (no service started)'
    Invoke-Docker @composeArgs build wizard-api

    # Start the image with its actual CMD and HEALTHCHECK, but NO external network.
    Invoke-Docker run --detach --name $name --network none --read-only --init `
        --cap-drop ALL --security-opt 'no-new-privileges:true' `
        --tmpfs '/tmp:rw,noexec,nosuid,nodev,size=16m' `
        --mount "type=bind,source=$secrets,target=/run/secrets,readonly" `
        --mount "type=bind,source=$config,target=/run/config,readonly" `
        wizard-api:issue-3 | Out-Null
    $created = $true
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        $state = Invoke-Docker inspect --format '{{.State.Status}} {{.State.Health.Status}}' $name
        if ($state -eq 'running healthy') { $ready = $true; break }
        if ($state -match '^(exited|dead)' -or $state -match 'unhealthy$') {
            throw "Smoke container state: $state"
        }
        Start-Sleep -Seconds 2
    }
    if (!$ready) { throw 'Healthcheck timeout' }

    $isolation = Invoke-Docker inspect --format '{{.HostConfig.NetworkMode}} {{.HostConfig.ReadonlyRootfs}} {{json .HostConfig.PortBindings}}' $name
    if ($isolation -notmatch '^none true (null|\{\})$') { throw 'Unexpected runtime isolation' }
    Get-Content -Raw (Join-Path $PSScriptRoot '../tests/smoke_container.py') | & docker exec -i $name python -
    if ($LASTEXITCODE -ne 0) { throw 'Container smoke tests failed' }
    Write-Host 'PASS: isolated local build and smoke test. Nothing deployed.'
}
finally {
    if ($created) {
        & docker rm -f $name | Out-Null
        if ($LASTEXITCODE -ne 0) { Write-Warning "Could not remove temporary container $name" }
    }
    $env:WIZARD_SECRETS_DIR = $previousSecrets
    $env:WIZARD_CONFIG_DIR = $previousConfig
    if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp -Recurse -Force }
    Pop-Location
}
