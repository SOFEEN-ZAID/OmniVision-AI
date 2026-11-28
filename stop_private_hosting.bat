
@echo off
title OmniVision AI - Stop Hosting

tailscale serve reset
tailscale serve status

echo.
echo Close the OmniVision Guest Backend window.
pause

