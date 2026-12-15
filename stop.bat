@echo off

taskkill /FI "WINDOWTITLE eq AssetManagement Backend*" /T /F
taskkill /FI "WINDOWTITLE eq AssetManagement Frontend*" /T /F

exit