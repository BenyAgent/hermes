@echo off
REM RTK - Rust Token Killer wrapper
REM Usage: use_rtk.bat command [args]
REM Example: use_rtk.bat cargo test

if " %1\==\\ (
 echo Usage: use_rtk.bat command [args]
 echo Example: use_rtk.bat cargo test
 exit /b 1
)

cd c:/Users/Beny/.codebuddy/hermes/rtk_setup
rtk.exe -- %*
cd c:/Users/Beny/.codebuddy/hermes
