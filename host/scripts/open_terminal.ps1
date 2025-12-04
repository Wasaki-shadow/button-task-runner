# open_terminal.ps1 - Opens Windows Terminal
# Triggered by Button 3

# Try Windows Terminal first, fall back to PowerShell
try {
    Start-Process wt
    Write-Host "Windows Terminal opened"
} catch {
    Start-Process powershell
    Write-Host "PowerShell opened"
}
