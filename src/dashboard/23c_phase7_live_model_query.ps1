# Phase 7 Stage 3: LIVE validation, step 1 of 2. Run only while NigeriaImmunisationEquity.pbip is open in Power BI Desktop
# and the data has been loaded (refreshed). Connects read-only to the local model that Desktop itself runs (like DAX Studio),
# executes DAX/DMV queries and writes the results to CSV for comparison by 23d_phase7_live_model_compare.py.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File 23c_phase7_live_model_query.ps1 <out_dir>
param([Parameter(Mandatory = $true)][string]$OutDir)
$ErrorActionPreference = "Stop"
$loc = (Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop").InstallLocation
$null = [Reflection.Assembly]::LoadFrom("$loc\bin\Microsoft.PowerBI.AdomdClient.dll")
$ws = Join-Path $env:USERPROFILE "Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces"
$ports = @(Get-ChildItem $ws -Recurse -Filter "msmdsrv.port.txt" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending)
if ($ports.Count -eq 0) { throw "No running Power BI Desktop model found. Open the .pbip in Power BI Desktop first." }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$found = $false
foreach ($pf in $ports) {
    $port = ([IO.File]::ReadAllText($pf.FullName, [Text.Encoding]::Unicode)).Trim([char]0, ' ', "`r", "`n")
    try {
        $conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
        $conn.Open()
    } catch { continue }
    $cat = $conn.Database
    $tables = @{}
    $cmd = $conn.CreateCommand(); $cmd.CommandText = "SELECT [Name] FROM `$SYSTEM.TMSCHEMA_TABLES"
    $r = $cmd.ExecuteReader(); while ($r.Read()) { $tables[$r.GetValue(0)] = 1 }; $r.Close()
    if (-not $tables.ContainsKey("FactEstimate")) { $conn.Close(); continue }
    $found = $true
    "Connected to localhost:$port (database $cat)"
    $Q = [ordered]@{
        counts = "EVALUATE ROW(""DimIndicator"", COUNTROWS(DimIndicator), ""DimDomain"", COUNTROWS(DimDomain), ""DimAnalysis"", COUNTROWS(DimAnalysis), ""FactEstimate"", COUNTROWS(FactEstimate), ""FactDTPCategory"", COUNTROWS(FactDTPCategory), ""FactComparison"", COUNTROWS(FactComparison), ""FactUnknownStatus"", COUNTROWS(FactUnknownStatus))"
        estimates = "EVALUATE ADDCOLUMNS(VALUES(FactEstimate[EstimateKey]), ""EstimateValue"", [Estimate Value], ""CILower"", [CI Lower Value], ""CIUpper"", [CI Upper Value], ""EstimateLabel"", [Estimate Label], ""CILabel"", [CI Label], ""DenominatorLabel"", [Denominator Label], ""PrecisionStatus"", [Precision Status], ""WarningText"", [Special Warning Text], ""StatusColour"", [Status Colour], ""RowsInContext"", [Rows In Context])"
        raw = "EVALUATE SELECTCOLUMNS(FactEstimate, ""EstimateKey"", FactEstimate[EstimateKey], ""Estimate"", FactEstimate[Estimate], ""CI95_Lower"", FactEstimate[CI95_Lower], ""CI95_Upper"", FactEstimate[CI95_Upper], ""UnweightedN"", FactEstimate[UnweightedN], ""WeightedDenominator"", FactEstimate[WeightedDenominator], ""IsSuppressed"", FactEstimate[IsSuppressed], ""HasSpecialWarning"", FactEstimate[HasSpecialWarning], ""DisplayStatus"", FactEstimate[DisplayStatus])"
        totals = "EVALUATE ROW(""EstimateAllRows"", [Estimate Value], ""LabelAllRows"", [Estimate Label], ""CILowerAllRows"", [CI Lower Value], ""RowsAll"", [Rows In Context], ""TitleAll"", [Selected Indicator Title], ""Footer"", [Data Source Footer], ""ConclusionAll"", [Comparison Conclusion])"
        by_indicator_analysis = "EVALUATE SUMMARIZECOLUMNS(DimIndicator[IndicatorID], DimAnalysis[AnalysisID], ""Rows"", [Rows In Context], ""Value"", [Estimate Value])"
        by_dimension = "EVALUATE SUMMARIZECOLUMNS(DimDomain[DimensionType], ""Rows"", [Rows In Context], ""Value"", [Estimate Value])"
        comparisons = "EVALUATE ADDCOLUMNS(VALUES(FactComparison[ComparisonKey]), ""Conclusion"", [Comparison Conclusion], ""Short"", [Comparison Short Result], ""DiffLabel"", [Difference Label])"
        titles = "EVALUATE ADDCOLUMNS(VALUES(DimIndicator[IndicatorID]), ""Title"", [Selected Indicator Title])"
        dtp = "EVALUATE SELECTCOLUMNS(FactDTPCategory, ""CategoryKey"", FactDTPCategory[CategoryKey], ""Estimate"", FactDTPCategory[Estimate], ""IsSuppressed"", FactDTPCategory[IsSuppressed])"
        dmv_model = "SELECT * FROM `$SYSTEM.TMSCHEMA_MODEL"
        dmv_tables = "SELECT * FROM `$SYSTEM.TMSCHEMA_TABLES"
        dmv_columns = "SELECT * FROM `$SYSTEM.TMSCHEMA_COLUMNS"
        dmv_relationships = "SELECT * FROM `$SYSTEM.TMSCHEMA_RELATIONSHIPS"
        dmv_partitions = "SELECT * FROM `$SYSTEM.TMSCHEMA_PARTITIONS"
    }
    foreach ($k in $Q.Keys) {
        $cmd = $conn.CreateCommand(); $cmd.CommandText = $Q[$k]
        $da = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdDataAdapter($cmd)
        $dt = New-Object System.Data.DataTable
        [void]$da.Fill($dt)
        $dt | Export-Csv -NoTypeInformation -Encoding UTF8 (Join-Path $OutDir "$k.csv")
        "{0,-24} {1,5} rows" -f $k, $dt.Rows.Count
    }
    $conn.Close()
    break
}
if (-not $found) { throw "A Power BI Desktop model is running, but none contains the FactEstimate table. Open NigeriaImmunisationEquity.pbip and load the data." }
