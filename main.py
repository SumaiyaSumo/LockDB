import argparse

from experiments import run_all
from server import serve


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LockDB experiments")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.benchmark:
        result = run_all()
        print(result["metrics"])
        print(result["report"])
    else:
        serve(not args.no_browser)
