# src/cli/main.py

# 1. IMPORTS
import asyncio
import argparse
import sys
import logging
from pathlib import Path
from typing import Optional
from datetime import datetime

# Wichtige Imports aus anderen Modulen:
from src.shared.config import Settings
from src.shared.logger import setup_logging
from src.core.objective_parser import ObjectiveParser
from src.core.objective_runner import ObjectiveRunner
from src.core.objective_scheduler import ObjectiveScheduler
from src.shared.models import ObjectiveSpec
from src.reporting.dashboard_generator import DashboardGenerator

# 2. MAIN FUNCTION
async def main():
    """
    Haupteinstiegspunkt der Anwendung

    Workflow:
    1. Argument Parser Setup
    2. Environment & Config laden
    3. Logging initialisieren
    4. Je nach Command:
       - Single Objective: ObjectiveRunner starten
       - run-all: ObjectiveScheduler starten
    5. Ergebnisse zurückgeben
    """

    # 2a. Argument Parser
    parser = argparse.ArgumentParser(
        description="Gemini Ubuntu CLI - Autonomous Objective Executor v2.0",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single objective
  python -m src.cli main objectives/nginx_optimization.md

  # All objectives in queue
  python -m src.cli main run-all

  # Dry-run mode
  python -m src.cli main objectives/test.md --dry-run

  # Custom log level
  python -m src.cli main objectives/test.md --log-level DEBUG
        """
    )

    # 2b. Positional Arguments
    parser.add_argument(
        "command",
        type=str,
        help="Command: 'run-all' OR path to objective file"
    )

    # 2c. Optional Arguments
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate only, don't execute"
    )

    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )

    parser.add_argument(
        "--config-file",
        type=str,
        default=".env",
        help="Config file path"
    )

    # 2d. Parse Arguments
    args = parser.parse_args()

    # 3. Config & Logger laden
    try:
        config = Settings(_env_file=args.config_file)
        config.LOG_LEVEL = args.log_level
        logger = setup_logging()
        logger.info("✅ Configuration loaded")
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("   Create .env file from .env.example")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        sys.exit(1)

    # 4. Start Dashboard Generator (Background)
    dashboard_generator = DashboardGenerator()
    dashboard_task = asyncio.create_task(dashboard_generator.auto_generate_dashboard())
    logger.info("📊 Dashboard generator started")

    # 5. Command Handling
    try:
        if args.command == "run-all":
            # Multi-Objective Execution
            logger.info("🚀 Starting run-all mode")
            await run_all_objectives(config, logger, args.dry_run)
        else:
            # Single Objective Execution
            objective_path = Path(args.command)
            if not objective_path.exists():
                logger.error(f"❌ Objective file not found: {objective_path}")
                sys.exit(1)

            logger.info(f"🚀 Starting objective: {objective_path}")
            await run_single_objective(objective_path, config, logger, args.dry_run)

    except KeyboardInterrupt:
        logger.warning("⚠️  Interrupted by user (Ctrl+C)")
        sys.exit(130)
    except Exception as e:
        logger.error(f"❌ Execution failed: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Cleanup dashboard task
        if dashboard_task:
            dashboard_task.cancel()
            try:
                await dashboard_task
            except asyncio.CancelledError:
                pass
        logger.info("📊 Dashboard generator stopped")

    logger.info("✅ Execution completed successfully")
    sys.exit(0)


# 6. HELPER FUNCTIONS

async def run_single_objective(
    objective_path: Path,
    config: Settings,
    logger: logging.Logger,
    dry_run: bool
):
    """
    Führe ein einzelnes Objective aus

    Args:
        objective_path: Pfad zur Objective Markdown Datei
        config: Config Objekt
        logger: Logger Instanz
        dry_run: True = nur validieren, nicht ausführen
    """

    try:
        # Objective parsen
        parser = ObjectiveParser()
        objective_spec = parser.parse(objective_path)
        logger.info(f"✅ Objective parsed: {objective_spec.title}")

        # Dry-Run Mode?
        if dry_run:
            logger.info("🔍 DRY-RUN MODE - Validating only")

        # ObjectiveRunner initialisieren
        run_id = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        runner = ObjectiveRunner(
            objective_spec=objective_spec,
            settings=config,
            run_id=run_id,
            dry_run=dry_run
        )

        # Execution starten
        logger.info("⏸️  Starting execution...")
        result = await runner.run()

        # Ergebnisse loggen
        if isinstance(result, dict):
            success = result.get('success', False)
            iterations = result.get('iterations', 'N/A')
            error = result.get('error')

            logger.info(f"Success: {success}")
            logger.info(f"Iterations completed: {iterations}")
            if error:
                logger.error(f"Final error: {error}")
        else:
            logger.info(f"Execution finished with an unexpected result type: {result}")

        return result

    except ValueError as e:
        logger.error(f"❌ Invalid objective format: {e}")
        raise
    except Exception as e:
        logger.error(f"❌ Execution error: {e}")
        raise


async def run_all_objectives(
    config: Settings,
    logger: logging.Logger,
    dry_run: bool
):
    """
    Führe alle Objectives der objectives/ Verzeichnis aus

    Args:
        config: Config Objekt
        logger: Logger Instanz
        dry_run: True = nur validieren
    """

    try:
        objectives_dir = Path("objectives")
        if not objectives_dir.exists():
            logger.error("❌ objectives/ directory not found")
            sys.exit(1)

        # Alle .md Dateien laden
        objective_files = list(objectives_dir.glob("*.md"))
        if not objective_files:
            logger.warning("⚠️  No objective files found in objectives/")
            return

        logger.info(f"📋 Found {len(objective_files)} objectives")

        # ObjectiveScheduler initialisieren
        scheduler = ObjectiveScheduler(settings=config, dry_run=dry_run)

        # Alle Objectives zu Scheduler hinzufügen
        for obj_file in objective_files:
            try:
                scheduler.add_objective(obj_file)
                logger.info(f"✅ Added: {obj_file.name}")
            except Exception as e:
                logger.error(f"❌ Failed to add {obj_file.name}: {e}")

        # Execution starten
        logger.info("🚀 Starting scheduler...")
        results = await scheduler.run_all()

        # Summary
        total = len(results)
        successful = sum(1 for r in results if isinstance(r, dict) and r.get('success'))
        failed = total - successful

        logger.info(f"📊 Results: {successful}/{total} successful, {failed} failed")

        return results

    except Exception as e:
        logger.error(f"❌ Scheduler error: {e}")
        raise


# 7. ENTRY POINT

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted")
        sys.exit(130)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
