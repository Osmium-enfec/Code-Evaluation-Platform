"""Docker sandbox execution utilities."""
import docker
import logging
import subprocess
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class SandboxRunner:
    """
    Executes code in isolated Docker containers.

    Provides resource limits, timeouts, and secure isolation.
    """

    def __init__(
        self,
        image: str,
        timeout: int = 300,
        memory_limit_mb: int = 1024,
    ):
        """
        Initialize sandbox runner.

        Args:
            image: Docker image to use for sandbox
            timeout: Execution timeout in seconds
            memory_limit_mb: Memory limit in MB
        """
        self.image = image
        self.timeout = timeout
        self.memory_limit_mb = memory_limit_mb
        self.client = None

        try:
            self.client = docker.from_env()
        except Exception as e:
            logger.warning(f"Docker client initialization failed: {e}")

    def run(
        self,
        repo_path: str,
        test_command: str,
    ) -> dict:
        """
        Run tests in sandboxed container.

        Mounts the repository as read-only and executes the test command
        with resource constraints.

        Args:
            repo_path: Path to cloned repository
            test_command: Test command to execute

        Returns:
            Dictionary with stdout, stderr, exit_code, and execution time
        """
        if not self.client:
            # Fallback to local execution for development
            logger.warning("Using local execution (Docker not available)")
            return self._run_local(repo_path, test_command)

        try:
            container = self.client.containers.run(
                self.image,
                test_command,
                volumes={
                    repo_path: {
                        "bind": "/submission",
                        "mode": "ro",  # Read-only
                    },
                },
                working_dir="/submission",
                mem_limit=f"{self.memory_limit_mb}m",
                cpu_quota=100000,  # Limit CPU
                detach=True,
                remove=True,
                timeout=self.timeout,
            )

            # Wait for container completion
            exit_code = container.wait()
            logs = container.logs(stdout=True, stderr=True).decode()

            return {
                "stdout": logs,
                "stderr": "",
                "exit_code": str(exit_code),
                "duration": self.timeout,
                "test_output": logs,
            }

        except docker.errors.ContainerError as e:
            logger.error(f"Container execution failed: {e}")
            return {
                "stdout": e.stderr.decode() if e.stderr else "",
                "stderr": e.stderr.decode() if e.stderr else "",
                "exit_code": "1",
                "duration": self.timeout,
                "test_output": "{}",
            }
        except Exception as e:
            logger.error(f"Sandbox execution error: {e}")
            return {
                "stdout": "",
                "stderr": str(e),
                "exit_code": "1",
                "duration": self.timeout,
                "test_output": "{}",
            }

    def _run_local(self, repo_path: str, test_command: str) -> dict:
        """
        Fallback: Run tests locally (for development without Docker).

        Args:
            repo_path: Repository path
            test_command: Test command

        Returns:
            Execution result
        """
        try:
            result = subprocess.run(
                test_command,
                shell=True,
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": str(result.returncode),
                "duration": self.timeout,
                "test_output": result.stdout,
            }
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": "Test execution timeout",
                "exit_code": "124",
                "duration": self.timeout,
                "test_output": "{}",
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "exit_code": "1",
                "duration": self.timeout,
                "test_output": "{}",
            }
