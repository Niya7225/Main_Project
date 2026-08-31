from __future__ import annotations

from pathlib import Path

from app.sandbox.docker_manager import DockerSandboxManager
from app.sandbox.executor import run_script


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]

    target_path = project_root / "demo_targets" / "vulnerable_flask_app"
    script_path = project_root / "tests" / "integration" / "check_greet.py"

    manager = DockerSandboxManager()
    container = None

    try:
        image_tag = manager.build_image(
            target_path=target_path,
            tag="devsecops-demo-target:latest",
        )

        container = manager.start_container(image_tag)
        base_url = manager.get_base_url(container)

        print(f"Sandbox URL: {base_url}")

        is_healthy = manager.wait_until_healthy(base_url)
        if not is_healthy:
            logs = manager.collect_logs(container)
            raise RuntimeError(f"Sandbox did not become healthy.\n\nLogs:\n{logs}")

        result = run_script(
            script_path=script_path,
            target_url=base_url,
        )

        print("\n--- Script stdout ---")
        print(result.stdout)

        print("\n--- Script stderr ---")
        print(result.stderr)

        print(f"\nExit code: {result.exit_code}")
        print(f"Timed out: {result.timed_out}")

        print("\n--- Container logs ---")
        print(manager.collect_logs(container))

    finally:
        if container is not None:
            manager.cleanup(container)


if __name__ == "__main__":
    main()