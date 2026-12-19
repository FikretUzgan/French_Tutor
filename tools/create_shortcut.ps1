# Creates the "French Tutor" desktop shortcut: double-click starts the app
# (tools/launch.py with the venv's pythonw.exe) and opens it in the browser.
# Usage: powershell -ExecutionPolicy Bypass -File tools\create_shortcut.ps1
$root = Split-Path -Parent $PSScriptRoot
$pythonw = Join-Path $root '.venv\Scripts\pythonw.exe'
if (-not (Test-Path $pythonw)) {
    Write-Error "Missing $pythonw - create the virtual environment first (see README)."
    exit 1
}
$desktop = [Environment]::GetFolderPath('Desktop')
$path = Join-Path $desktop 'French Tutor.lnk'
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($path)
$link.TargetPath = $pythonw
$link.Arguments = '"' + (Join-Path $root 'tools\launch.py') + '"'
$link.WorkingDirectory = $root
$link.IconLocation = Join-Path $root 'static\icons\french_tutor.ico'
$link.Description = 'French Tutor: start the app and open it in the browser'
$link.Save()
Write-Output "Shortcut created: $path"
