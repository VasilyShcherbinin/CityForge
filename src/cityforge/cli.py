import argparse
import json
import sys

from cityforge.runtime import StageFailure, execute


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cityforge")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build")
    build.add_argument("--fixture", required=True)
    build.add_argument("--out", dest="run", required=True)
    for name in ["verify", "render"]:
        commands.add_parser(name).add_argument("--run", required=True)
    compile_cmd = commands.add_parser("compile")
    compile_cmd.add_argument("--fixture", required=True)
    compile_cmd.add_argument("--out", dest="run", required=True)
    commands.add_parser("inspect").add_argument("--run", required=True)
    draft = commands.add_parser("reconstruct")
    draft.add_argument("--site", required=True, choices=["st_marys", "bargate"])
    draft.add_argument("--out", dest="run", required=True)
    draft.add_argument("--grid-dir", default="runs")
    study = commands.add_parser("architecture")
    study.add_argument("--site", required=True, choices=["st_marys", "bargate"])
    study.add_argument("--out", dest="run", required=True)
    study.add_argument("--controls")
    args = parser.parse_args(argv)
    try:
        if args.command == "architecture":
            from cityforge.architecture import compile_study

            print(json.dumps(compile_study(args.site, args.run, args.controls)))
            return 0
        if args.command == "reconstruct":
            from cityforge.reconstruction.export import build as reconstruct_site

            print(json.dumps(reconstruct_site(args.site, args.run, args.grid_dir)))
            return 0
        if args.command in ("compile", "inspect"):
            from cityforge.scene import compile_scene, inspect_scene

            result = (
                compile_scene(args.run, args.fixture)
                if args.command == "compile"
                else inspect_scene(args.run)
            )
            print(json.dumps(result))
            return 0
        report = execute(args.command, args.run, getattr(args, "fixture", None))
    except Exception as exc:  # noqa: BLE001 - CLI diagnostic boundary
        code = (
            exc.code
            if isinstance(exc, StageFailure)
            else 2
            if isinstance(exc, (BlockingIOError, ValueError, FileNotFoundError))
            else 1
        )
        print(
            json.dumps({"command": args.command, "error": str(exc), "exit": code}),
            file=sys.stderr,
        )
        return code
    print(
        json.dumps(
            {
                "stage": args.command,
                "status": report.status,
                "attempt": report.attempt_id,
                "metrics": {m.id: m.value for m in getattr(report, "metrics", ())},
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
