@echo off
cd /d "%~dp0"
if not exist "%~dp0launch.py" (
  echo Please extract the entire ZIP first, then run Start_Practice.cmd from the extracted folder.
  pause
  exit /b 1
)
where py >nul 2>&1
if not errorlevel 1 (
  py -3 launch.py
) else (
  where python >nul 2>&1
  if errorlevel 1 (
    echo Python 3 is required. Install it from python.org or use the existing HTML with Windows voice typing.
  ) else (
    python launch.py
  )
)
pause
