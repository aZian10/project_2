from pathlib import Path
from typing import Dict, List, Set, Any
from app.schemas.state import FileNode


class DependencyGraphAnalyzer:
    """Construye el grafo de dependencias del repositorio y detecta ciclos y violaciones de capas."""

    def build_graph(self, file_nodes: List[FileNode], repo_root: str | Path) -> Dict[str, Any]:
        """
        Construye el grafo dirigido de dependencias entre los módulos del repositorio.
        Retorna:
            - graph: Adyacencias { "modulo_a": ["modulo_b", "modulo_c"] }
            - circular_dependencies: Lista de ciclos detectados [ ["a", "b", "a"] ]
            - layer_violations: Lista de violaciones de capas detectadas
            - metrics: Fan-in, Fan-out e inestabilidad por módulo
        """
        root = Path(repo_root)
        module_keys: Dict[str, str] = {}  # Varios alias -> Canonical module name
        canonical_modules: Set[str] = set()

        # 1. Mapear nombres canónicos de módulos internos
        for node in file_nodes:
            try:
                rel_path = Path(node.path).relative_to(root)
            except ValueError:
                rel_path = Path(node.path)

            clean_rel = str(rel_path).replace("\\", "/")
            for ext in (".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".java"):
                if clean_rel.endswith(ext):
                    clean_rel = clean_rel[:-len(ext)]
                    break

            canonical = clean_rel
            canonical_modules.add(canonical)

            # Registrar distintas formas en que este archivo puede ser importado
            dot_canonical = canonical.replace("/", ".")
            module_keys[canonical] = canonical
            module_keys[dot_canonical] = canonical
            
            # Soportar prefijos como 'app.' o partes de la ruta
            parts = dot_canonical.split(".")
            for i in range(len(parts)):
                sub_import = ".".join(parts[i:])
                if sub_import:
                    module_keys[sub_import] = canonical
                sub_slash = "/".join(parts[i:])
                if sub_slash:
                    module_keys[sub_slash] = canonical

        # 2. Construir lista de adyacencias
        adjacency_list: Dict[str, List[str]] = {mod: [] for mod in canonical_modules}

        for node in file_nodes:
            try:
                rel_path = Path(node.path).relative_to(root)
            except ValueError:
                rel_path = Path(node.path)

            clean_rel = str(rel_path).replace("\\", "/")
            for ext in (".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".java"):
                if clean_rel.endswith(ext):
                    clean_rel = clean_rel[:-len(ext)]
                    break
            src_canonical = clean_rel

            for imp in node.imports:
                imp_clean = imp.replace("\\", "/").strip()
                target_canonical = None

                # Intento 1: Coincidencia directa en el mapa de claves
                if imp_clean in module_keys:
                    target_canonical = module_keys[imp_clean]
                else:
                    # Intento 2: Buscar si algún módulo canónico termina en o coincide con el import
                    imp_dots = imp_clean.replace("/", ".")
                    for key, canonical in module_keys.items():
                        if imp_dots == key or imp_dots.endswith(f".{key}") or key.endswith(f".{imp_dots}"):
                            target_canonical = canonical
                            break

                if target_canonical and target_canonical != src_canonical:
                    if target_canonical not in adjacency_list.setdefault(src_canonical, []):
                        adjacency_list[src_canonical].append(target_canonical)

        # 3. Detección de ciclos (DFS)
        circular_dependencies = self._find_cycles(adjacency_list)

        # 4. Detección de violaciones de capas
        layer_violations = self._check_layering_rules(adjacency_list)

        # 5. Métricas de Acoplamiento (Fan-in, Fan-out, Inestabilidad)
        coupling_metrics = self._calculate_coupling(adjacency_list)

        return {
            "graph": adjacency_list,
            "total_modules": len(adjacency_list),
            "circular_dependencies": circular_dependencies,
            "has_cycles": len(circular_dependencies) > 0,
            "layer_violations": layer_violations,
            "coupling_metrics": coupling_metrics,
        }

    def _find_cycles(self, graph: Dict[str, List[str]]) -> List[List[str]]:
        """Detecta todos los ciclos elementales en el grafo dirigido usando DFS."""
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        cycles: List[List[str]] = []
        path: List[str] = []

        def dfs(node: str):
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Ciclo detectado: extraer desde la primera aparición del vecino
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    
                    # Normalizar ciclo para evitar duplicados rotados (e.g. A->B->C vs B->C->A)
                    if not self._is_duplicate_cycle(cycle, cycles):
                        cycles.append(cycle)

            path.pop()
            rec_stack.remove(node)

        for node in list(graph.keys()):
            if node not in visited:
                dfs(node)

        return cycles

    def _is_duplicate_cycle(self, candidate: List[str], existing_cycles: List[List[str]]) -> bool:
        """Determina si un ciclo ya existe bajo rotación."""
        if not candidate:
            return True
        nodes = set(candidate[:-1])
        for ex in existing_cycles:
            if set(ex[:-1]) == nodes:
                return True
        return False

    def _check_layering_rules(self, graph: Dict[str, List[str]]) -> List[Dict[str, str]]:
        """
        Valida que módulos internos no importen capas externas prohibidas.
        Regla:
          - domain / models / entities NO debe importar api / controllers / views / endpoints.
        """
        violations = []
        forbidden_rules = [
            {"from_layer": "models", "to_layer": "api", "severity": "high"},
            {"from_layer": "domain", "to_layer": "api", "severity": "high"},
            {"from_layer": "domain", "to_layer": "controllers", "severity": "high"},
            {"from_layer": "models", "to_layer": "endpoints", "severity": "high"},
        ]

        for src, targets in graph.items():
            for target in targets:
                for rule in forbidden_rules:
                    if rule["from_layer"] in src.lower() and rule["to_layer"] in target.lower():
                        violations.append({
                            "source_module": src,
                            "target_module": target,
                            "rule": f"Módulo de datos/dominio ({src}) no debe importar capa superior ({target})",
                            "severity": rule["severity"],
                        })

        return violations

    def _calculate_coupling(self, graph: Dict[str, List[str]]) -> Dict[str, Dict[str, Any]]:
        """Calcula Fan-in (Acoplamiento Aferente - Ca) y Fan-out (Acoplamiento Eferente - Ce)."""
        metrics: Dict[str, Dict[str, Any]] = {}
        all_nodes = set(graph.keys())
        for targets in graph.values():
            all_nodes.update(targets)

        for node in all_nodes:
            fan_out = len(graph.get(node, []))
            fan_in = sum(1 for src, targets in graph.items() if node in targets)
            # Inestabilidad I = Ce / (Ca + Ce)
            total = fan_in + fan_out
            instability = round(fan_out / total, 2) if total > 0 else 0.0

            metrics[node] = {
                "fan_in": fan_in,
                "fan_out": fan_out,
                "instability": instability,
            }

        return metrics
