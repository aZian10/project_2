import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Optional, Tuple
from app.core.config import settings


class RepoCloner:
    """Gestiona la descarga y clonado seguro de repositorios Git."""

    def __init__(self, base_storage_path: Optional[Path] = None):
        self.storage_path = base_storage_path or settings.CLONE_STORAGE_PATH
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def prepare_repo(self, repo_url_or_path: str, branch: str = "main") -> Tuple[str, str, bool]:
        """
        Prepara el repositorio para análisis.
        Si es una ruta local existente, la retorna directamente.
        Si es una URL remota de Git (http/https/git@), clona en carpeta temporal con shallow clone.

        Retorna:
            - local_path: Ruta al directorio local listo para ser analizado.
            - commit_sha: SHA del último commit (o 'local-head' si no aplica).
            - is_temporary: Booleano indicando si la carpeta debe ser eliminada tras el análisis.
        """
        # 1. Comprobar si es ruta local existente
        local_path = Path(repo_url_or_path)
        if local_path.exists() and local_path.is_dir():
            commit_sha = self._get_commit_sha(str(local_path)) or "local-head"
            return str(local_path), commit_sha, False

        # 2. Clonado remoto a directorio temporal aislado
        clone_id = f"repo_{uuid.uuid4().hex[:10]}"
        dest_dir = self.storage_path / clone_id

        cmd = [
            "git",
            "clone",
            "--depth",
            "1",
            "--branch",
            branch,
            repo_url_or_path,
            str(dest_dir),
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                timeout=120,
            )
        except subprocess.CalledProcessError as e:
            # Reintentar sin especificar branch (en caso de que la default branch sea master u otra)
            try:
                cmd_fallback = [
                    "git",
                    "clone",
                    "--depth",
                    "1",
                    repo_url_or_path,
                    str(dest_dir),
                ]
                subprocess.run(
                    cmd_fallback,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=120,
                )
            except Exception as ex:
                self.cleanup(str(dest_dir))
                raise RuntimeError(f"Error al clonar repositorio Git: {str(ex)}. Stderr: {e.stderr}")

        commit_sha = self._get_commit_sha(str(dest_dir)) or "remote-head"
        return str(dest_dir), commit_sha, True

    def _get_commit_sha(self, repo_path: str) -> Optional[str]:
        """Obtiene el SHA del commit actual usando git."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return None

    def cleanup(self, path: str) -> None:
        """Elimina el directorio temporal del repositorio clonado de manera segura."""
        dir_path = Path(path)
        if dir_path.exists() and dir_path.is_dir():
            def on_rm_error(func, p, exc_info):
                # Manejar permisos de solo lectura en Windows (.git/objects)
                os.chmod(p, 0o777)
                try:
                    func(p)
                except Exception:
                    pass

            shutil.rmtree(dir_path, onerror=on_rm_error)
