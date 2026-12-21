
@echo off
setlocal

cd /d "%~dp0"

echo ========================================
echo CIVICPULSE PIPELINE REBUILD
echo ========================================

echo.
echo STEP 1: Loading monthly data...
python load_data.py

if errorlevel 1 (
    echo ERROR: Data loading failed.
    exit /b 1
)

echo.
echo STEP 2: Running automated tests...
python -m pytest tests -v

if errorlevel 1 (
    echo ERROR: Tests failed.
    exit /b 1
)

echo.
echo STEP 3: Verifying database privacy...
python -c "import duckdb; c=duckdb.connect('database/analytics.duckdb', read_only=True); cols=[r[1] for r in c.execute('PRAGMA table_info(monthly_data)').fetchall()]; bad={'RESIDENT','MOBILE','FLAT'} & set(cols); print('Privacy check:', 'PASSED' if not bad else 'FAILED'); c.close(); raise SystemExit(1 if bad else 0)"

if errorlevel 1 (
    echo ERROR: Privacy verification failed.
    exit /b 1
)

echo.
echo ========================================
echo PIPELINE REBUILD SUCCESSFUL
echo ========================================

exit /b 0
