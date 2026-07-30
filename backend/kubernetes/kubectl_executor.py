import json
import shutil
import subprocess
from dataclasses import dataclass
from typing import Any

from loguru import logger

from core.config import settings


@dataclass
class KubectlResult:
    command: list[str]
    stdout: str
    stderr: str
    returncode: int
    success: bool

    @property
    def output(self) -> str:
        return self.stdout.strip()


class KubectlExecutor:
    """Safely execute kubectl commands via subprocess."""

    def __init__(self, kubeconfig_path: str | None = None) -> None:
        self.kubeconfig_path = kubeconfig_path or settings.kubeconfig_path or None

    def _build_command(self, args: list[str]) -> list[str]:
        kubectl_bin = shutil.which("kubectl")
        if not kubectl_bin:
            raise FileNotFoundError(
                "kubectl not found in PATH. Install kubectl and ensure it is available."
            )

        command = [kubectl_bin]
        if self.kubeconfig_path:
            command.extend(["--kubeconfig", self.kubeconfig_path])
        command.extend(args)
        return command

    def run(self, args: list[str], *, timeout: int = 60) -> KubectlResult:
        command = self._build_command(args)
        logger.info("Running kubectl command: {}", " ".join(command))

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            logger.error("kubectl command timed out: {}", " ".join(command))
            return KubectlResult(
                command=command,
                stdout=exc.stdout or "",
                stderr=exc.stderr or f"Command timed out after {timeout}s",
                returncode=-1,
                success=False,
            )
        except FileNotFoundError:
            raise
        except OSError as exc:
            logger.error("Failed to execute kubectl: {}", exc)
            return KubectlResult(
                command=command,
                stdout="",
                stderr=str(exc),
                returncode=-1,
                success=False,
            )

        result = KubectlResult(
            command=command,
            stdout=completed.stdout,
            stderr=completed.stderr,
            returncode=completed.returncode,
            success=completed.returncode == 0,
        )

        if result.success:
            logger.debug("kubectl command succeeded")
        else:
            logger.warning(
                "kubectl command failed (exit {}): {}",
                result.returncode,
                result.stderr.strip() or result.stdout.strip(),
            )

        return result

    def run_json(self, args: list[str], *, timeout: int = 60) -> tuple[Any | None, KubectlResult]:
        json_args = [*args, "-o", "json"]
        result = self.run(json_args, timeout=timeout)

        if not result.success or not result.stdout.strip():
            return None, result

        try:
            return json.loads(result.stdout), result
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse kubectl JSON output: {}", exc)
            result.success = False
            result.stderr = f"{result.stderr}\nInvalid JSON output: {exc}".strip()
            return None, result
