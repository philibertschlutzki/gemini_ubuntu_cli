import argparse
import asyncio
import sys
from pathlib import Path
from src.core.objective_parser import ObjectiveParser
from src.core.objective_runner import ObjectiveRunner
from src.core.objective_scheduler import ObjectiveScheduler
from src.shared.logger import logger

async def run_single(file_path: Path):
    try:
        logger.info(f"Loading objective from {file_path}")
        spec = ObjectiveParser.parse(file_path)

        runner = ObjectiveRunner(spec)
        status = await runner.run()

        logger.info(f"Objective finished with status: {status.status.value}")

    except Exception as e:
        logger.exception(f"Fatal error running objective: {e}")
        sys.exit(1)

async def run_all(objectives_dir: Path):
    try:
        logger.info(f"Scanning objectives in {objectives_dir}...")
        scheduler = ObjectiveScheduler()

        if not objectives_dir.exists():
            logger.error(f"Directory not found: {objectives_dir}")
            return

        count = 0
        for f in objectives_dir.glob("*.md"):
            if f.name.lower() in ["readme.md", "template.md"]:
                continue

            try:
                spec = ObjectiveParser.parse(f)
                scheduler.add_objective(spec)
                count += 1
            except Exception as e:
                logger.error(f"Failed to parse {f}: {e}")

        logger.info(f"Found {count} objectives. Starting scheduler...")
        await scheduler.run_all()

    except Exception as e:
        logger.exception(f"Fatal error in scheduler: {e}")
        sys.exit(1)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "run-all":
        # Run all objectives in 'objectives' folder by default
        # Or parse a second arg if provided
        obj_dir = Path("objectives")
        asyncio.run(run_all(obj_dir))
        return

    parser = argparse.ArgumentParser(description="Gemini Ubuntu CLI")
    parser.add_argument("objective_file", type=str, help="Path to the markdown objective file or 'run-all'")

    args = parser.parse_args()

    if args.objective_file == "run-all":
        # Should have been caught above, but just in case
        asyncio.run(run_all(Path("objectives")))
    else:
        file_path = Path(args.objective_file)
        if not file_path.exists():
            print(f"Error: File not found: {file_path}")
            sys.exit(1)
        asyncio.run(run_single(file_path))

if __name__ == "__main__":
    main()
