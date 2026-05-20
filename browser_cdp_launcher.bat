@echo off
chcp 65001 >nul
echo ================================================
echo   天团全真上网·浏览器CDP启动器 v1.0
echo ================================================
echo.
echo 启动选项:
echo   [1] Edge (国内站点·直连)
echo   [2] Chrome (海外站点·Ghelper代理)
echo   [3] 双浏览器同时启动
echo   [0] 退出
echo.
set /p choice=请选择 (0-3):

if "%choice%"=="1" goto edge
if "%choice%"=="2" goto chrome
if "%choice%"=="3" goto both
if "%choice%"=="0" goto end

:edge
echo.
echo 正在启动 Edge (CDP端口: 9222)...
start "" "msedge" "--remote-debugging-port=9222" "--user-data-dir=C:\Users\Beny\AppData\Local\Microsoft\Edge\User Data"
echo ✅ Edge已启动，CDP端口9222
echo.
echo 验证地址: http://127.0.0.1:9222/json
goto end

:chrome
echo.
echo 正在启动 Chrome (CDP端口: 9222)...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "--remote-debugging-port=9222" "--user-data-dir=C:\Users\Beny\AppData\Local\Google\Chrome\User Data"
echo ✅ Chrome已启动，CDP端口9222
echo.
echo 验证地址: http://127.0.0.1:9222/json
goto end

:both
echo.
echo 正在启动 Edge (CDP端口: 9222)...
start "" "msedge" "--remote-debugging-port=9222" "--user-data-dir=C:\Users\Beny\AppData\Local\Microsoft\Edge\User Data"
echo.
echo 正在启动 Chrome (CDP端口: 9222)...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "--remote-debugging-port=9222" "--user-data-dir=C:\Users\Beny\AppData\Local\Google\Chrome\User Data"
echo ✅ 双浏览器已启动，CDP端口9222
echo.
echo 验证地址: http://127.0.0.1:9222/json
goto end

:end
echo.
echo ================================================
echo   按任意键退出...
pause >nul
