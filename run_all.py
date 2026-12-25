"""Run the whole pipeline in order: generate -> clean -> analyse -> charts -> SQL -> Excel -> estimates."""
import subprocess, sys
steps = ["01_generate_data.py", "02_clean_data.py", "03_analysis.py", "04_dashboard_mockups.py",
         "05_load_sqlite.py", "06_build_excel.py", "07_impact_estimates.py"]
for s in steps:
    print(f"\n=== {s} ===", flush=True)
    subprocess.run([sys.executable, f"python/{s}"], check=True)
print("\nDone. Open excel/NimbleCart_MIS_Report.xlsx in Excel and let it recalculate (or press Ctrl+Alt+F9).")
