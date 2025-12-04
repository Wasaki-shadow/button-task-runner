# open_discord.ps1 - Opens Discord
# Triggered by Button 2

# Discord default install location
$discordPath = "$env:LOCALAPPDATA\Discord\Update.exe"

if (Test-Path $discordPath) {
    Start-Process $discordPath -ArgumentList "--processStart Discord.exe"
    Write-Host "Discord opened"
} else {
    # Fallback: try to open via Start Menu shortcut
    Start-Process "discord"
    Write-Host "Discord opened via shortcut"
}
