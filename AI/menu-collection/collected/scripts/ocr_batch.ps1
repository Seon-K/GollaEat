$collectionRoot = Split-Path -Parent $PSScriptRoot
$jobs=Get-Content -LiteralPath "$PSScriptRoot\..\intermediate\ocr_jobs.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$i=0
foreach($job in $jobs){
 foreach($field in @("input", "output")){ if(-not [System.IO.Path]::IsPathRooted($job.$field)){ $relative = $job.$field -replace "^collected[/\\]", ""; $job.$field = Join-Path $collectionRoot $relative } }
 if(Test-Path -LiteralPath $job.output){continue}; & "$PSScriptRoot\ocr_image.ps1" -InputPath $job.input -OutputPath $job.output
 $i++;if($i % 5 -eq 0){Write-Output "OCR $i / $($jobs.Count)"}
}

