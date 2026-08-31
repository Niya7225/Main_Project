from __future__ import annotations

import time
from pathlib import Path

import docker
import httpx
from docker.models.containers import Container


class DockerSandboxManager:
    def __init__(self) -> None:
        self.client = docker.from_env()

    def build_image(self, target_path: Path, tag: str) -> str:
        print(f"Building Docker image: {tag}")
        image, logs = self.client.images.build(
            path=str(target_path),
            tag=tag,
            rm=True,
        )

        for log in logs:
            stream = log.get("stream")
            if stream:
                print(stream.strip())

        return image.tags[0] if image.tags else image.id

    def start_container(self, image_tag: str) -> Container:
        print("Starting sandbox container...")

        container = self.client.containers.run(
            image=image_tag,
            name="devsecops-sandbox-app",
            detach=True,
            ports={"5000/tcp": None},
            mem_limit="512m",
            nano_cpus=1_000_000_000,
            read_only=False,
            environment={
                "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONUNBUFFERED": "1",
            },
        )

        return container

    def get_base_url(self, container: Container) -> str:
        container.reload()

        port_info = container.attrs["NetworkSettings"]["Ports"]["5000/tcp"]
        host_port = port_info[0]["HostPort"]

        return f"http://127.0.0.1:{host_port}"

    def wait_until_healthy(
        self,
        base_url: str,
        timeout_seconds: int = 30,
    ) -> bool:
        deadline = time.time() + timeout_seconds

        while time.time() < deadline:
            try:
                response = httpx.get(f"{base_url}/health", timeout=2.0)
                if response.status_code == 200:
                    return True
            except httpx.RequestError:
                pass

            time.sleep(1)

        return False

    def collect_logs(self, container: Container) -> str:
        return container.logs(stdout=True, stderr=True).decode(
            "utf-8",
            errors="replace",
        )

    def cleanup(self, container: Container) -> None:
        print("Cleaning up sandbox container...")

        try:
            container.stop(timeout=5)
        except docker.errors.APIError:
            pass

        try:
            container.remove(force=True)
        except docker.errors.APIError:
            pass