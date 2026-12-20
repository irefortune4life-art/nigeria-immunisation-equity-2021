# Phase 7 Stage 4: run named DAX queries (from a JSON file: {"name": "EVALUATE ..."}) read-only against the model of the
# open Power BI Desktop, writing each result to <out_dir>/<name>.csv. Same connection method as 23c.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File 24b_phase7_live_dax_query.ps1 <queries.json> <out_dir>
param([Parameter(Mandatory = $true)][string]$QueryFile, [Parameter(Mandatory = $true)][string]$OutDir)
$ErrorActionPreference = "Stop"
$loc = (Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop").InstallLocation
$null = [Reflection.Assembly]::LoadFrom("$loc\bin\Microsoft.PowerBI.AdomdClient.dll")
$ws = Join-Path $env:USERPROFILE "Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces"
$ports = @(Get-ChildItem $ws -Recurse -Filter "msmdsrv.port.txt" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending)
$queries = Get-Content $QueryFile -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Force $OutDir | Out-Null
foreach ($pf in $ports) {
    $port = ([IO.File]::ReadAllText($pf.FullName, [Text.Encoding]::Unicode)).Trim([char]0, ' ', "`r", "`n")
    try { $conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port"); $conn.Open() } catch { continue }
    $cmd = $conn.CreateCommand(); $cmd.CommandText = "SELECT [Name] FROM `$SYSTEM.TMSCHEMA_TABLES"
    $r = $cmd.ExecuteReader(); $names = @(); while ($r.Read()) { $names += $r.GetValue(0) }; $r.Close()
    if ($names -notcontains "FactEstimate") { $conn.Close(); continue }
    "Connected to localhost:$port"
    foreach ($p in $queries.PSObject.Properties) {
        $cmd = $conn.CreateCommand(); $cmd.CommandText = $p.Value
        $da = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdDataAdapter($cmd)
        $dt = New-Object System.Data.DataTable; [void]$da.Fill($dt)
        $dt | Export-Csv -NoTypeInformation -Encoding UTF8 (Join-Path $OutDir "$($p.Name).csv")
        "{0,-28} {1,4} rows" -f $p.Name, $dt.Rows.Count
    }
    $conn.Close(); exit 0
}
throw "No open Power BI Desktop model with FactEstimate found."
