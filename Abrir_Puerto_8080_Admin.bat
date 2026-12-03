@echo off
chcp 65001 >nul
echo ========================================================
echo   Habilitando puerto 8080 en el Firewall de Windows...
echo ========================================================
netsh advfirewall firewall delete rule name="FloraAI Server 8080" >nul 2>&1
netsh advfirewall firewall add rule name="FloraAI Server 8080" dir=in action=allow protocol=TCP localport=8080 profile=any
if %errorlevel% equ 0 (
    echo.
    echo [LISTO] El puerto 8080 ya esta permitido para tu celular!
    echo Ahora vuelve a escanear el codigo QR desde tu telefono.
) else (
    echo.
    echo [ERROR] Haz clic derecho sobre este archivo y elige:
    echo         "Ejecutar como administrador"
)
echo.
pause
