# Export the final deck and report to PDF with the locally installed Microsoft Office.
# Usage (project root): powershell -ExecutionPolicy Bypass -File docs\final\export_pdf.ps1
$final = Split-Path -Parent $MyInvocation.MyCommand.Path
$deck = Join-Path $final 'SecretGuard_Final_Sunumu.pptx'
$report = Join-Path $final 'SecretGuard_Final_Rapor.docx'
if (Test-Path $deck) {
    $pp = New-Object -ComObject PowerPoint.Application
    try { $p = $pp.Presentations.Open($deck, $true, $false, $false); $p.SaveAs(($deck -replace '\.pptx$', '.pdf'), 32); "Deck slides: " + $p.Slides.Count; $p.Close() } finally { $pp.Quit() }
}
if (Test-Path $report) {
    $word = New-Object -ComObject Word.Application
    try { $d = $word.Documents.Open($report, $false, $true); $d.ExportAsFixedFormat(($report -replace '\.docx$', '.pdf'), 17); "Report pages: " + $d.ComputeStatistics(2); $d.Close($false) } finally { $word.Quit() }
}
