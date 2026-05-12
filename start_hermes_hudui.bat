@echo off 
echo Starting Hermes HUDUI...  
cd hermes-hudui  
echo Starting backend server...  
start python backend/main.py  
timeout /t 2 /nobreak > nul  
echo Starting frontend...  
cd frontend  
call npm run dev  
echo.  
echo Hermes HUDUI started!  
echo Open http://localhost:3001 in your browser 
