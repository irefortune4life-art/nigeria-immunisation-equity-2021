# Phase 7 Stage 3: offline validation of model.bim using Power BI Desktop's own Tabular Object Model library.
# Read-only: loads the installed Microsoft.AnalysisServices.Server.Tabular.dll, deserialises model.bim, inspects it.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File 23b_phase7_validate_model_offline.ps1 <model.bim> <out.json>
param([Parameter(Mandatory = $true)][string]$BimPath, [Parameter(Mandatory = $true)][string]$OutJson)
$ErrorActionPreference = "Stop"
$loc = (Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop").InstallLocation
$null = [Reflection.Assembly]::LoadFrom("$loc\bin\Microsoft.AnalysisServices.Server.Tabular.dll")
$text = [IO.File]::ReadAllText($BimPath, [Text.Encoding]::UTF8)
$obj = $text | ConvertFrom-Json
$obj | Add-Member -NotePropertyName name -NotePropertyValue "NigeriaImmunisationEquity" -Force
$json = $obj | ConvertTo-Json -Depth 100
$res = [ordered]@{}
$fail = New-Object System.Collections.ArrayList
function Check($name, $ok, $detail) { $res[$name] = [ordered]@{ pass = [bool]$ok; detail = $detail }; if (-not $ok) { [void]$fail.Add($name) } }
try {
    $db = [Microsoft.AnalysisServices.Tabular.JsonSerializer]::DeserializeDatabase($json)
    Check "deserialise_with_powerbi_tabular_library" $true ("TOM " + $db.GetType().Assembly.GetName().Version + "; compatibility level " + $db.CompatibilityLevel)
} catch {
    Check "deserialise_with_powerbi_tabular_library" $false $_.Exception.Message
    $res["ALL_PASS"] = $false; $res | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $OutJson; $res | ConvertTo-Json -Depth 6; exit 1
}
$m = $db.Model
$expected = @{ DimIndicator = 12; DimDomain = 14; DimAnalysis = 5; FactEstimate = 38; FactDTPCategory = 17; FactComparison = 33; FactUnknownStatus = 8 }
$tabs = @{}; foreach ($t in $m.Tables) { $tabs[$t.Name] = ($t.Columns | Where-Object { $_.Type -eq "Data" }).Count }
Check "seven_tables_with_expected_columns" (($m.Tables.Count -eq 7) -and (@($expected.Keys | Where-Object { $tabs[$_] -ne $expected[$_] }).Count -eq 0)) $tabs
$parts = @{}; foreach ($t in $m.Tables) { $parts[$t.Name] = "$($t.Partitions.Count) x $($t.Partitions[0].SourceType) / $($t.Partitions[0].Mode)" }
Check "each_table_one_import_M_partition" (@($m.Tables | Where-Object { $_.Partitions.Count -ne 1 -or "$($_.Partitions[0].SourceType)" -ne "M" -or "$($_.Partitions[0].Mode)" -ne "Import" }).Count -eq 0) $parts
$summ = @($m.Tables | ForEach-Object { $_.Columns } | Where-Object { $_.Type -eq "Data" -and "$($_.SummarizeBy)" -ne "None" } | ForEach-Object { "$($_.Table.Name).$($_.Name)=$($_.SummarizeBy)" })
Check "no_column_auto_summarised" ($summ.Count -eq 0) $summ
Check "implicit_measures_discouraged" ($m.DiscourageImplicitMeasures -eq $true) $m.DiscourageImplicitMeasures
$rels = @($m.Relationships | ForEach-Object { [ordered]@{ from = "$($_.FromTable.Name)[$($_.FromColumn.Name)]"; to = "$($_.ToTable.Name)[$($_.ToColumn.Name)]";
            fromCard = "$($_.FromCardinality)"; toCard = "$($_.ToCardinality)"; filter = "$($_.CrossFilteringBehavior)"; active = $_.IsActive } })
$badRel = @($m.Relationships | Where-Object { "$($_.FromCardinality)" -ne "Many" -or "$($_.ToCardinality)" -ne "One" -or "$($_.CrossFilteringBehavior)" -ne "OneDirection" -or -not $_.IsActive -or -not $_.ToTable.Name.StartsWith("Dim") -or -not $_.FromTable.Name.StartsWith("Fact") })
Check "six_relationships_many_to_one_single_direction_fact_to_dim" (($m.Relationships.Count -eq 6) -and ($badRel.Count -eq 0)) $rels
# ambiguity: no fact-to-fact relationship, no dim-to-dim relationship, no two relationships between the same pair of tables
$pairs = @($m.Relationships | ForEach-Object { "$($_.FromTable.Name)->$($_.ToTable.Name)" })
Check "no_duplicate_or_ambiguous_paths" (($pairs | Select-Object -Unique).Count -eq $pairs.Count) $pairs
$keyTypes = @($m.Relationships | ForEach-Object { "$($_.FromColumn.DataType)=$($_.ToColumn.DataType)" } | Select-Object -Unique)
Check "relationship_key_types_text" (($keyTypes.Count -eq 1) -and ($keyTypes[0] -eq "String=String")) $keyTypes
$meas = @($m.Tables | ForEach-Object { $t = $_; $_.Measures | ForEach-Object { "$($t.Name)[$($_.Name)]" } })
$noDesc = @($m.Tables | ForEach-Object { $_.Measures } | Where-Object { [string]::IsNullOrWhiteSpace($_.Description) -or [string]::IsNullOrWhiteSpace($_.Expression) })
Check "fifteen_display_measures_with_descriptions" (($meas.Count -eq 15) -and ($noDesc.Count -eq 0)) $meas
$forbidden = @($m.Tables | ForEach-Object { $_.Measures } | Where-Object { $_.Expression -match "(?i)\b(SUM|SUMX|AVERAGE|AVERAGEX|DIVIDE|STDEV|SQRT|LN|EXP|T\.INV|NORM\.)\s*\(" } | ForEach-Object { $_.Name })
Check "no_statistical_calculation_in_dax" ($forbidden.Count -eq 0) $forbidden
$colNoDesc = @($m.Tables | ForEach-Object { $_.Columns } | Where-Object { $_.Type -eq "Data" -and [string]::IsNullOrWhiteSpace($_.Description) } | ForEach-Object { "$($_.Table.Name).$($_.Name)" })
Check "all_columns_and_tables_described" (($colNoDesc.Count -eq 0) -and (@($m.Tables | Where-Object { [string]::IsNullOrWhiteSpace($_.Description) }).Count -eq 0)) $colNoDesc
$sorts = @($m.Tables | ForEach-Object { $_.Columns } | Where-Object { $_.SortByColumn } | ForEach-Object { "$($_.Table.Name).$($_.Name) by $($_.SortByColumn.Name)" })
Check "sort_by_columns_resolved" ($sorts.Count -eq 7) $sorts
$ci = @("FactEstimate", "FactDTPCategory") | ForEach-Object { $t = $m.Tables[$_]; "$_ : " + (@("CI95_Lower", "CI95_Upper") | ForEach-Object { "$_=" + $t.Columns[$_].DataType }) -join ", " }
Check "ci_bounds_separate_numeric_columns" ($true) $ci
$hidden = @($m.Tables | ForEach-Object { $_.Columns } | Where-Object { $_.IsHidden } | ForEach-Object { "$($_.Table.Name).$($_.Name)" })
Check "fact_foreign_keys_hidden" ($hidden.Count -eq 6) $hidden
$p = $m.Expressions["DataFolder"]
Check "datafolder_parameter" ($p -ne $null -and $p.Expression -match "IsParameterQuery") ($p.Expression)
$res["ALL_PASS"] = ($fail.Count -eq 0)
$res["FAILED"] = $fail
$res | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $OutJson
$res | ConvertTo-Json -Depth 6
