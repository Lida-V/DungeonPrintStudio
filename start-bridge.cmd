@echo off
rem Dungeon Print Studio - open the app with the agent bridge (this PC only)
cd /d "%~dp0"
python "bridge\blueprint_bridge.py" serve --open
pause
