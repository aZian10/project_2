import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple


# Catálogo curado de versiones estables recomendadas y reglas de compatibilidad para paquetes comunes
POPULAR_PACKAGES_CATALOG: Dict[str, Dict[str, Any]] = {
    # ── Python Ecosistema ───────────────────────────────────────────────
    "fastapi": {
        "recommended": "0.115.6",
        "min_compatible": "0.100.0",
        "incompatibilities": [
            {"condition": "<0.100.0", "reason": "Incompatible con Pydantic v2 y OpenAPI 3.1.0"}
        ],
        "upgrade_command": "pip install --upgrade fastapi=={version}",
        "ecosystem": "python"
    },
    "pydantic": {
        "recommended": "2.10.4",
        "min_compatible": "2.0.0",
        "incompatibilities": [
            {"condition": "<2.0.0", "reason": "Pydantic v1 está deprecado y genera problemas de tipado con Python 3.12+"}
        ],
        "upgrade_command": "pip install --upgrade pydantic=={version}",
        "ecosystem": "python"
    },
    "pydantic-settings": {
        "recommended": "2.7.0",
        "min_compatible": "2.0.0",
        "incompatibilities": [],
        "upgrade_command": "pip install --upgrade pydantic-settings=={version}",
        "ecosystem": "python"
    },
    "langchain": {
        "recommended": "0.3.14",
        "min_compatible": "0.2.0",
        "incompatibilities": [
            {"condition": "<0.2.0", "reason": "Arquitectura modular antigua antes de separar langchain-core"}
        ],
        "upgrade_command": "pip install --upgrade langchain=={version}",
        "ecosystem": "python"
    },
    "langgraph": {
        "recommended": "0.2.60",
        "min_compatible": "0.2.0",
        "incompatibilities": [],
        "upgrade_command": "pip install --upgrade langgraph=={version}",
        "ecosystem": "python"
    },
    "reportlab": {
        "recommended": "4.2.5",
        "min_compatible": "4.0.0",
        "incompatibilities": [
            {"condition": "<4.0.0", "reason": "ReportLab 3.x no es compatible con Python 3.12+ ni fuentes TTF modernas"}
        ],
        "upgrade_command": "pip install --upgrade reportlab=={version}",
        "ecosystem": "python"
    },
    "sqlalchemy": {
        "recommended": "2.0.36",
        "min_compatible": "2.0.0",
        "incompatibilities": [
            {"condition": "<2.0.0", "reason": "SQLAlchemy 1.4 está en fin de ciclo; la sintaxis select() moderna requiere 2.0+"}
        ],
        "upgrade_command": "pip install --upgrade sqlalchemy=={version}",
        "ecosystem": "python"
    },
    "pytest": {
        "recommended": "8.3.4",
        "min_compatible": "8.0.0",
        "incompatibilities": [],
        "upgrade_command": "pip install --upgrade pytest=={version}",
        "ecosystem": "python"
    },
    "uvicorn": {
        "recommended": "0.34.0",
        "min_compatible": "0.28.0",
        "incompatibilities": [],
        "upgrade_command": "pip install --upgrade uvicorn=={version}",
        "ecosystem": "python"
    },
    "requests": {
        "recommended": "2.32.3",
        "min_compatible": "2.31.0",
        "incompatibilities": [
            {"condition": "<2.31.0", "reason": "Vulnerabilidad de fuga de encabezados de autenticación en redirecciones (CVE-2023-32681)"}
        ],
        "upgrade_command": "pip install --upgrade requests=={version}",
        "ecosystem": "python"
    },
    "httpx": {
        "recommended": "0.28.1",
        "min_compatible": "0.27.0",
        "incompatibilities": [],
        "upgrade_command": "pip install --upgrade httpx=={version}",
        "ecosystem": "python"
    },

    # ── Node / JavaScript / TypeScript Ecosistema ───────────────────────
    "react": {
        "recommended": "18.3.1",
        "min_compatible": "18.2.0",
        "incompatibilities": [
            {"condition": "<18.0.0", "reason": "React 17 o inferior no soporta Concurrent Rendering ni hooks modernos"}
        ],
        "upgrade_command": "npm install react@^{version}",
        "ecosystem": "npm"
    },
    "react-dom": {
        "recommended": "18.3.1",
        "min_compatible": "18.2.0",
        "incompatibilities": [
            {"condition": "<18.0.0", "reason": "Debe coincidir con la versión de React para evitar desincronización del reconciliador"}
        ],
        "upgrade_command": "npm install react-dom@^{version}",
        "ecosystem": "npm"
    },
    "vite": {
        "recommended": "5.4.11",
        "min_compatible": "5.0.0",
        "incompatibilities": [
            {"condition": "<5.0.0", "reason": "Vite 4 requiere Node.js antiguo y tiene menor rendimiento en Rollup 4"}
        ],
        "upgrade_command": "npm install -D vite@^{version}",
        "ecosystem": "npm"
    },
    "typescript": {
        "recommended": "5.7.2",
        "min_compatible": "5.2.0",
        "incompatibilities": [
            {"condition": "<5.0.0", "reason": "Falta de soporte para decoradores estándar y módulos ES modernos"}
        ],
        "upgrade_command": "npm install -D typescript@^{version}",
        "ecosystem": "npm"
    },
    "lucide-react": {
        "recommended": "0.468.0",
        "min_compatible": "0.350.0",
        "incompatibilities": [],
        "upgrade_command": "npm install lucide-react@^{version}",
        "ecosystem": "npm"
    },
    "axios": {
        "recommended": "1.7.9",
        "min_compatible": "1.6.0",
        "incompatibilities": [
            {"condition": "<1.6.0", "reason": "Vulnerabilidad SSRF y problemas de serialización en versiones 0.x/1.5"}
        ],
        "upgrade_command": "npm install axios@^{version}",
        "ecosystem": "npm"
    },
    "express": {
        "recommended": "4.21.2",
        "min_compatible": "4.19.0",
        "incompatibilities": [
            {"condition": "<4.19.2", "reason": "Vulnerabilidad en el parseo de rutas y cookies (CVE-2024-29041)"}
        ],
        "upgrade_command": "npm install express@^{version}",
        "ecosystem": "npm"
    },
    "lodash": {
        "recommended": "4.17.21",
        "min_compatible": "4.17.21",
        "incompatibilities": [
            {"condition": "<4.17.21", "reason": "Vulnerabilidades críticas de Prototype Pollution en versiones previas"}
        ],
        "upgrade_command": "npm install lodash@^{version}",
        "ecosystem": "npm"
    }
}


def parse_semver(version_str: str) -> Tuple[int, int, int]:
    """Extrae tupla (major, minor, patch) a partir de cadenas de versión comunes."""
    if not version_str:
        return (0, 0, 0)
    cleaned = re.sub(r"^[^\d]*", "", version_str.strip())
    parts = re.split(r"[\.\-]", cleaned)
    try:
        major = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 0
        minor = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        patch = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
        return (major, minor, patch)
    except Exception:
        return (0, 0, 0)


def compare_versions(v1: str, v2: str) -> int:
    """
    Retorna:
       1 si v1 > v2
      -1 si v1 < v2
       0 si v1 == v2
    """
    s1 = parse_semver(v1)
    s2 = parse_semver(v2)
    if s1 > s2:
        return 1
    elif s1 < s2:
        return -1
    return 0


class DependencyVersionAnalyzer:
    """
    Analizador autónomo para control de versiones de dependencias,
    detección de obsolescencia, incompatibilidades técnicas y propuestas de actualización.
    """

    def __init__(self, catalog: Optional[Dict[str, Dict[str, Any]]] = None):
        self.catalog = catalog or POPULAR_PACKAGES_CATALOG

    def analyze_dependencies(self, repo_path: str | Path) -> Dict[str, Any]:
        """
        Escanea el directorio del repositorio en busca de manifiestos y analiza
        el estado de versiones y compatibilidad de cada paquete.
        """
        root = Path(repo_path)
        if not root.exists() or not root.is_dir():
            return {
                "score": 100.0,
                "total_dependencies": 0,
                "up_to_date_count": 0,
                "outdated_count": 0,
                "incompatible_count": 0,
                "dependencies": [],
                "ecosystems": [],
            }

        extracted_deps: List[Dict[str, Any]] = []

        # 1. Parsear manifiestos
        # Python: requirements.txt, pyproject.toml, Pipfile
        for req_file in root.rglob("requirements*.txt"):
            if self._is_ignored_path(req_file):
                continue
            extracted_deps.extend(self._parse_requirements_txt(req_file))

        for pyproject in root.rglob("pyproject.toml"):
            if self._is_ignored_path(pyproject):
                continue
            extracted_deps.extend(self._parse_pyproject_toml(pyproject))

        for pipfile in root.rglob("Pipfile"):
            if self._is_ignored_path(pipfile):
                continue
            extracted_deps.extend(self._parse_pipfile(pipfile))

        # Node / JS / TS: package.json
        for pkg_file in root.rglob("package.json"):
            if self._is_ignored_path(pkg_file):
                continue
            extracted_deps.extend(self._parse_package_json(pkg_file))

        # Java / Maven: pom.xml
        for pom_file in root.rglob("pom.xml"):
            if self._is_ignored_path(pom_file):
                continue
            extracted_deps.extend(self._parse_pom_xml(pom_file))

        # Go: go.mod
        for gomod in root.rglob("go.mod"):
            if self._is_ignored_path(gomod):
                continue
            extracted_deps.extend(self._parse_go_mod(gomod))

        # Rust: Cargo.toml
        for cargo in root.rglob("Cargo.toml"):
            if self._is_ignored_path(cargo):
                continue
            extracted_deps.extend(self._parse_cargo_toml(cargo))

        # 2. Desduplicar dependencias (misma dep en mismo archivo)
        seen_keys = set()
        unique_deps: List[Dict[str, Any]] = []
        for dep in extracted_deps:
            key = f"{dep['ecosystem']}:{dep['package_name']}:{dep['source_file']}"
            if key not in seen_keys:
                seen_keys.add(key)
                unique_deps.append(dep)

        # 3. Evaluar versiones, obsolescencia e incompatibilidades
        evaluated_deps: List[Dict[str, Any]] = []
        up_to_date_count = 0
        patch_count = 0
        minor_count = 0
        major_count = 0
        incompatible_count = 0

        for dep in unique_deps:
            pkg_name = dep["package_name"].lower()
            current_ver = dep["current_version"]
            source_file = dep["source_file"]
            ecosystem = dep["ecosystem"]

            eval_res = self._evaluate_package(pkg_name, current_ver, ecosystem)
            
            dep_entry = {
                "package_name": dep["package_name"],
                "ecosystem": ecosystem,
                "source_file": source_file,
                "current_version": current_ver or "unspecified",
                "recommended_version": eval_res["recommended_version"],
                "status": eval_res["status"],  # up_to_date, patch_update, minor_update, major_update, incompatible
                "is_compatible": eval_res["is_compatible"],
                "risk_level": eval_res["risk_level"],  # low, medium, high, critical
                "reason": eval_res["reason"],
                "upgrade_command": eval_res["upgrade_command"],
            }
            evaluated_deps.append(dep_entry)

            status = eval_res["status"]
            if status == "up_to_date":
                up_to_date_count += 1
            elif status == "patch_update":
                patch_count += 1
            elif status == "minor_update":
                minor_count += 1
            elif status == "major_update":
                major_count += 1
            elif status == "incompatible":
                incompatible_count += 1

        total_deps = len(evaluated_deps)
        outdated_count = patch_count + minor_count + major_count + incompatible_count

        # 4. Calcular Puntuación de Salud de Dependencias (0 - 100)
        if total_deps == 0:
            score = 100.0
        else:
            penalty = (incompatible_count * 30.0) + (major_count * 15.0) + (minor_count * 5.0) + (patch_count * 2.0)
            score = max(0.0, min(100.0, round(100.0 - penalty, 1)))

        ecosystems = sorted(list(set(d["ecosystem"] for d in evaluated_deps)))

        return {
            "score": score,
            "total_dependencies": total_deps,
            "up_to_date_count": up_to_date_count,
            "outdated_count": outdated_count,
            "patch_updates_count": patch_count,
            "minor_updates_count": minor_count,
            "major_updates_count": major_count,
            "incompatible_count": incompatible_count,
            "ecosystems": ecosystems,
            "dependencies": evaluated_deps,
        }

    def _evaluate_package(self, pkg_name: str, current_ver: str, ecosystem: str) -> Dict[str, Any]:
        """Evalúa un paquete individual contra el catálogo o heurísticas semver."""
        info = self.catalog.get(pkg_name.lower())
        
        # Caso 1: Paquete en catálogo conocido
        if info:
            rec_ver = info["recommended"]
            cmd_tpl = info.get("upgrade_command", "npm install {pkg}@{version}" if ecosystem == "npm" else "pip install --upgrade {pkg}=={version}")
            cmd = cmd_tpl.format(pkg=pkg_name, version=rec_ver)

            # Verificar incompatibilidades declaradas
            for incomp in info.get("incompatibilities", []):
                cond = incomp.get("condition", "")
                if cond.startswith("<"):
                    threshold_ver = cond[1:]
                    if compare_versions(current_ver, threshold_ver) < 0:
                        return {
                            "recommended_version": rec_ver,
                            "status": "incompatible",
                            "is_compatible": False,
                            "risk_level": "critical",
                            "reason": f"Incompatibilidad crítica detectada: {incomp.get('reason', 'Versión no soportada.')}",
                            "upgrade_command": cmd,
                        }

            # Comparar versión actual con recomendada
            cmp = compare_versions(current_ver, rec_ver)
            if cmp >= 0 or not current_ver or current_ver == "unspecified":
                return {
                    "recommended_version": rec_ver,
                    "status": "up_to_date",
                    "is_compatible": True,
                    "risk_level": "low",
                    "reason": "La dependencia se encuentra en una versión estable y compatible.",
                    "upgrade_command": cmd,
                }

            cur_sem = parse_semver(current_ver)
            rec_sem = parse_semver(rec_ver)

            if cur_sem[0] < rec_sem[0]:
                return {
                    "recommended_version": rec_ver,
                    "status": "major_update",
                    "is_compatible": False,
                    "risk_level": "high",
                    "reason": f"Actualización mayor disponible (v{cur_sem[0]} → v{rec_sem[0]}). Puede incluir breaking changes.",
                    "upgrade_command": cmd,
                }
            elif cur_sem[1] < rec_sem[1]:
                return {
                    "recommended_version": rec_ver,
                    "status": "minor_update",
                    "is_compatible": True,
                    "risk_level": "medium",
                    "reason": f"Actualización menor disponible (v{current_ver} → v{rec_ver}). Nuevas características y mejoras de rendimiento.",
                    "upgrade_command": cmd,
                }
            else:
                return {
                    "recommended_version": rec_ver,
                    "status": "patch_update",
                    "is_compatible": True,
                    "risk_level": "low",
                    "reason": f"Parche disponible (v{current_ver} → v{rec_ver}) con correcciones de errores.",
                    "upgrade_command": cmd,
                }

        # Caso 2: Paquete no catalogado expresamente (heurística genérica)
        clean_ver = re.sub(r"^[^\d]*", "", current_ver.strip())
        if not clean_ver:
            return {
                "recommended_version": "latest",
                "status": "up_to_date",
                "is_compatible": True,
                "risk_level": "low",
                "reason": "Versión flexible o dinámica sin restricciones fijas detectadas.",
                "upgrade_command": f"pip install --upgrade {pkg_name}" if ecosystem == "python" else f"npm update {pkg_name}",
            }

        cur_sem = parse_semver(clean_ver)
        if cur_sem[0] == 0 and cur_sem[1] == 0 and cur_sem[2] == 0:
            return {
                "recommended_version": "1.0.0",
                "status": "up_to_date",
                "is_compatible": True,
                "risk_level": "low",
                "reason": "Versión activa sin vulnerabilidades conocidas en catálogo.",
                "upgrade_command": f"pip install --upgrade {pkg_name}" if ecosystem == "python" else f"npm update {pkg_name}",
            }

        # Si es versión 0.x antigua (pre-1.0)
        if cur_sem[0] == 0 and cur_sem[1] < 5:
            rec_v = f"0.{cur_sem[1] + 1}.0"
            return {
                "recommended_version": rec_v,
                "status": "minor_update",
                "is_compatible": True,
                "risk_level": "medium",
                "reason": f"Paquete en fase 0.x inicial. Se sugiere actualizar a versión más reciente {rec_v}.",
                "upgrade_command": f"pip install --upgrade {pkg_name}=={rec_v}" if ecosystem == "python" else f"npm install {pkg_name}@{rec_v}",
            }

        return {
            "recommended_version": f"{cur_sem[0]}.{cur_sem[1]}.{cur_sem[2]}",
            "status": "up_to_date",
            "is_compatible": True,
            "risk_level": "low",
            "reason": "Dependencia en versión funcional y estable.",
            "upgrade_command": f"pip install --upgrade {pkg_name}" if ecosystem == "python" else f"npm update {pkg_name}",
        }

    # ── Parsers de Manifiestos ─────────────────────────────────────────

    def _parse_requirements_txt(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or line.startswith("-"):
                        continue
                    # Match name==1.2.3, name>=1.2.3, name~=1.2.3, etc.
                    match = re.match(r"^([a-zA-Z0-9_\-\.]+)(?:([=><~!^]+)([\d\w\.\-]+))?", line)
                    if match:
                        name = match.group(1)
                        version = match.group(3) or "unspecified"
                        results.append({
                            "package_name": name,
                            "current_version": version,
                            "ecosystem": "python",
                            "source_file": file_path.name,
                        })
        except Exception:
            pass
        return results

    def _parse_package_json(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                data = json.load(f)
                deps = data.get("dependencies", {})
                dev_deps = data.get("devDependencies", {})

                for name, ver in {**deps, **dev_deps}.items():
                    clean_ver = re.sub(r"[\^~>=<]", "", str(ver)).strip()
                    results.append({
                        "package_name": name,
                        "current_version": clean_ver or str(ver),
                        "ecosystem": "npm",
                        "source_file": file_path.name,
                    })
        except Exception:
            pass
        return results

    def _parse_pyproject_toml(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                in_dependencies = False
                for line in f:
                    line = line.strip()
                    if line.startswith("[") and ("dependencies" in line.lower() or "project" in line.lower()):
                        in_dependencies = True
                        continue
                    if line.startswith("[") and in_dependencies:
                        in_dependencies = False
                        continue
                    if in_dependencies and "=" in line:
                        parts = line.split("=", 1)
                        name = parts[0].strip().strip('"\'')
                        ver_raw = parts[1].strip().strip('"\'')
                        clean_ver = re.sub(r"[\^~>=<]", "", ver_raw).strip()
                        if name and not name.startswith("#"):
                            results.append({
                                "package_name": name,
                                "current_version": clean_ver or "unspecified",
                                "ecosystem": "python",
                                "source_file": file_path.name,
                            })
        except Exception:
            pass
        return results

    def _parse_pipfile(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                in_packages = False
                for line in f:
                    line = line.strip()
                    if line in ("[packages]", "[dev-packages]"):
                        in_packages = True
                        continue
                    elif line.startswith("["):
                        in_packages = False
                        continue
                    if in_packages and "=" in line:
                        parts = line.split("=", 1)
                        name = parts[0].strip().strip('"\'')
                        ver_raw = parts[1].strip().strip('"\'')
                        clean_ver = re.sub(r"[\^~>=<*]", "", ver_raw).strip()
                        if name and not name.startswith("#"):
                            results.append({
                                "package_name": name,
                                "current_version": clean_ver or "unspecified",
                                "ecosystem": "python",
                                "source_file": file_path.name,
                            })
        except Exception:
            pass
        return results

    def _parse_pom_xml(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            # Handle XML namespaces
            ns = {"m": root.tag.split("}")[0].strip("{")} if "}" in root.tag else {}
            prefix = "m:" if ns else ""
            
            for dep in root.findall(f".//{prefix}dependency", ns):
                art_elem = dep.find(f"{prefix}artifactId", ns)
                ver_elem = dep.find(f"{prefix}version", ns)
                if art_elem is not None and art_elem.text:
                    results.append({
                        "package_name": art_elem.text.strip(),
                        "current_version": ver_elem.text.strip() if ver_elem is not None and ver_elem.text else "unspecified",
                        "ecosystem": "maven",
                        "source_file": file_path.name,
                    })
        except Exception:
            pass
        return results

    def _parse_go_mod(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                in_require = False
                for line in f:
                    line = line.strip()
                    if line.startswith("require ("):
                        in_require = True
                        continue
                    elif line == ")" and in_require:
                        in_require = False
                        continue
                    if (in_require or line.startswith("require ")) and line and not line.startswith("//"):
                        parts = line.replace("require ", "").strip().split()
                        if len(parts) >= 2:
                            name = parts[0]
                            ver = parts[1]
                            results.append({
                                "package_name": name,
                                "current_version": ver,
                                "ecosystem": "go",
                                "source_file": file_path.name,
                            })
        except Exception:
            pass
        return results

    def _parse_cargo_toml(self, file_path: Path) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                in_deps = False
                for line in f:
                    line = line.strip()
                    if line in ("[dependencies]", "[dev-dependencies]"):
                        in_deps = True
                        continue
                    elif line.startswith("["):
                        in_deps = False
                        continue
                    if in_deps and "=" in line:
                        parts = line.split("=", 1)
                        name = parts[0].strip()
                        ver = parts[1].strip().strip('"\'')
                        results.append({
                            "package_name": name,
                            "current_version": ver,
                            "ecosystem": "cargo",
                            "source_file": file_path.name,
                        })
        except Exception:
            pass
        return results

    def _is_ignored_path(self, path: Path) -> bool:
        ignored = {".git", "node_modules", ".venv", "venv", "dist", "build", ".pytest_cache", ".gemini", "temp_repos"}
        return any(part in ignored for part in path.parts)
