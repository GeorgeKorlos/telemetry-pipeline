import sys
import pathlib
import cProfile
import pstats
import runpy

root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

reports = root / "reports"
reports.mkdir(parents=True, exist_ok=True)
prof_path = reports / "pipeline.prof"
txt_path = reports / "profile_cprofile.txt"


def main():
    runpy.run_module("src.telemetry.pipeline.main", run_name="__main__")


cProfile.run("main()", str(prof_path))

with open(txt_path, "w") as f:
    ps = pstats.Stats(str(prof_path), stream=f)
    ps.sort_stats("tottime").print_stats(25)

print(f"Profile written to {prof_path}")
print(f"Summary written to {txt_path}")
