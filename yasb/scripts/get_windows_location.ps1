$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

try {
    # Respect the current Windows privacy/service settings; never enable them here.
    if ((Get-Service -Name lfsvc).StartType -eq 'Disabled') {
        throw 'Windows location service is disabled'
    }
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    [Windows.Devices.Geolocation.Geolocator, Windows.Devices.Geolocation, ContentType=WindowsRuntime] > $null
    [Windows.Devices.Geolocation.Geoposition, Windows.Devices.Geolocation, ContentType=WindowsRuntime] > $null
    $locator = New-Object Windows.Devices.Geolocation.Geolocator
    $operation = $locator.GetGeopositionAsync([TimeSpan]::FromMinutes(5), [TimeSpan]::FromSeconds(10))
    $asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and
        $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
    } | Select-Object -First 1
    $task = $asTask.MakeGenericMethod([Windows.Devices.Geolocation.Geoposition]).Invoke($null, @($operation))
    if (-not $task.Wait(12000)) {
        $operation.Cancel()
        throw 'Windows location request timed out'
    }
    $position = $task.Result
    $coordinate = $position.Coordinate
    [ordered]@{
        available = $true
        latitude = $coordinate.Point.Position.Latitude
        longitude = $coordinate.Point.Position.Longitude
        accuracy = $coordinate.Accuracy
        source = $coordinate.PositionSource.ToString()
        timestamp = $coordinate.Timestamp.ToUniversalTime().ToString('o')
        city = $position.CivicAddress.City
        region = $position.CivicAddress.State
        country = $position.CivicAddress.Country
    } | ConvertTo-Json -Compress
} catch {
    @{ available = $false; error = $_.Exception.Message } | ConvertTo-Json -Compress
}
