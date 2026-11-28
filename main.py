import sys
from interface.display import run_web
from interface.terminal import run_cli

if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_cli()
    else:
        run_web()
