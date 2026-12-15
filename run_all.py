"""Run everything: python run_all.py  (reads the three CSVs directly from the course repo)."""
import runpy
for f in ["q1_q2.py", "q3.py", "q4.py"]:
    runpy.run_path(f, run_name="__main__")
