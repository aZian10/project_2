import ast
import math
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

from app.schemas.state import FileNode, FunctionMetadata, ClassMetadata


class CyclomaticComplexityVisitor(ast.NodeVisitor):
    """Calcula la Complejidad Ciclomática (McCabe) de una función o bloque AST en Python."""

    def __init__(self):
        self.complexity = 1

    def visit_If(self, node: ast.If):
        self.complexity += 1
        self.generic_visit(node)

    def visit_For(self, node: ast.For):
        self.complexity += 1
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor):
        self.complexity += 1
        self.generic_visit(node)

    def visit_While(self, node: ast.While):
        self.complexity += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        self.complexity += 1
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp):
        self.complexity += 1
        self.generic_visit(node)

    def visit_comprehension(self, node: ast.comprehension):
        self.complexity += len(node.ifs)
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp):
        # Cada operador 'and'/'or' adicional añade un camino de decisión
        self.complexity += len(node.values) - 1
        self.generic_visit(node)

    def visit_Match(self, node: ast.Match):
        # Match cases en Python 3.10+
        self.complexity += max(0, len(node.cases) - 1)
        self.generic_visit(node)


def calculate_nesting_depth(node: ast.AST, current_depth: int = 0) -> int:
    """Calcula la profundidad máxima de anidamiento dentro de un nodo AST."""
    max_depth = current_depth
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith, ast.Match)):
            depth = calculate_nesting_depth(child, current_depth + 1)
            max_depth = max(max_depth, depth)
        else:
            depth = calculate_nesting_depth(child, current_depth)
            max_depth = max(max_depth, depth)
    return max_depth


def calculate_maintainability_index(sloc: int, cyclomatic_complexity: int, comment_ratio: float = 0.1) -> float:
    """
    Calcula el Índice de Mantenibilidad (MI) normalizado (0 a 100).
    Fórmula estándar del Software Engineering Institute (SEI) / Radon.
    """
    if sloc <= 0:
        return 100.0

    # Estimación de volumen de Halstead basado en SLOC
    halstead_volume = max(1.0, sloc * math.log2(max(2.0, sloc)))

    # Fórmula estándar
    try:
        raw_mi = (
            171.0
            - 5.2 * math.log(halstead_volume)
            - 0.23 * cyclomatic_complexity
            - 16.2 * math.log(max(1.0, float(sloc)))
            + 50.0 * math.sin(math.sqrt(2.4 * comment_ratio))
        )
        normalized_mi = (raw_mi / 171.0) * 100.0
        return round(max(0.0, min(100.0, normalized_mi)), 2)
    except Exception:
        # Fallback lineal seguro
        fallback = 100.0 - (0.4 * cyclomatic_complexity + 0.3 * (sloc / 2.0))
        return round(max(0.0, min(100.0, fallback)), 2)


class UniversalASTParser:
    """Parser multi-lenguaje de AST y métricas estáticas."""

    def parse_file(self, file_path: str | Path, language: str) -> FileNode:
        """Parsea un archivo individual y retorna un FileNode con todas sus métricas."""
        path_obj = Path(file_path)
        raw_content = ""
        try:
            with open(path_obj, "r", encoding="utf-8", errors="ignore") as f:
                raw_content = f.read()
        except Exception:
            pass

        lines = raw_content.splitlines()
        loc = len(lines)

        if language == "python":
            return self._parse_python(str(path_obj), raw_content, loc)
        else:
            return self._parse_generic_source(str(path_obj), raw_content, language, loc)

    def _parse_python(self, file_path: str, content: str, loc: int) -> FileNode:
        """Parseo profundo de código Python usando el módulo nativo AST."""
        functions: List[FunctionMetadata] = []
        classes: List[ClassMetadata] = []
        imports: List[str] = []
        total_cc = 0

        try:
            tree = ast.parse(content, filename=file_path)
        except SyntaxError:
            # En caso de sintaxis rota o archivo no estándar, fallback genérico
            return self._parse_generic_source(file_path, content, "python", loc)

        for node in ast.walk(tree):
            # 1. Imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    full_name = f"{module}.{alias.name}" if module else alias.name
                    imports.append(full_name)

            # 2. Clases
            elif isinstance(node, ast.ClassDef):
                end_line = getattr(node, "end_lineno", node.lineno)
                methods_count = sum(1 for item in node.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)))
                docstring = ast.get_docstring(node)
                classes.append(ClassMetadata(
                    name=node.name,
                    start_line=node.lineno,
                    end_line=end_line,
                    methods_count=methods_count,
                    docstring=docstring,
                ))

            # 3. Funciones
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                end_line = getattr(node, "end_lineno", node.lineno)
                func_loc = max(1, end_line - node.lineno + 1)
                
                # Parámetros
                args = node.args
                param_count = len(args.args) + (1 if args.vararg else 0) + (1 if args.kwarg else 0) + len(args.kwonlyargs)
                
                # CC
                visitor = CyclomaticComplexityVisitor()
                visitor.visit(node)
                func_cc = visitor.complexity
                total_cc += func_cc
                
                # Anidamiento
                nesting = calculate_nesting_depth(node)
                docstring = ast.get_docstring(node)

                functions.append(FunctionMetadata(
                    name=node.name,
                    start_line=node.lineno,
                    end_line=end_line,
                    lines_of_code=func_loc,
                    parameters_count=param_count,
                    cyclomatic_complexity=func_cc,
                    nesting_depth=nesting,
                    docstring=docstring,
                ))

        # Comentarios aproximados
        comment_lines = sum(1 for line in content.splitlines() if line.strip().startswith("#"))
        comment_ratio = comment_lines / max(1, loc)

        file_cc = total_cc if total_cc > 0 else 1
        mi = calculate_maintainability_index(loc, file_cc, comment_ratio)

        return FileNode(
            path=file_path,
            language="python",
            lines_of_code=loc,
            functions=functions,
            classes=classes,
            imports=list(set(imports)),
            cyclomatic_complexity_total=file_cc,
            maintainability_index=mi,
            raw_content=content,
        )

    def _parse_generic_source(self, file_path: str, content: str, language: str, loc: int) -> FileNode:
        """Parseo heurístico para JavaScript, TypeScript, Java, Go, C#, etc."""
        functions: List[FunctionMetadata] = []
        classes: List[ClassMetadata] = []
        imports: List[str] = []

        lines = content.splitlines()

        # Patrones de imports genéricos
        import_patterns = [
            r'import\s+.*?from\s+[\'"](.*?)[\'"]',  # JS/TS ES6
            r'require\s*\(\s*[\'"](.*?)[\'"]\s*\)',  # JS CommonJS
            r'import\s+([a-zA-Z0-9_\.]+);?',       # Java
            r'import\s+[\'"](.*?)[\'"]',            # Go
            r'using\s+([a-zA-Z0-9_\.]+);',          # C#
            r'#include\s+[<"](.*?)[\>"]',          # C/C++
        ]

        for pattern in import_patterns:
            for match in re.finditer(pattern, content):
                imports.append(match.group(1))

        # Patrones de funciones genéricas
        func_patterns = [
            r'(?:function\s+([a-zA-Z0-9_]+)|(?:const|let|var)\s+([a-zA-Z0-9_]+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>)',  # JS/TS
            r'(?:public|private|protected|static|\s)+[a-zA-Z0-9_<>[\]]+\s+([a-zA-Z0-9_]+)\s*\([^)]*\)\s*(?:\{|throws)',  # Java/C#
            r'func\s+(?:\([^)]+\)\s+)?([a-zA-Z0-9_]+)\s*\(',  # Go
            r'fn\s+([a-zA-Z0-9_]+)\s*\(',                      # Rust
            r'def\s+([a-zA-Z0-9_]+)',                          # Ruby/Python
        ]

        # Conteo de complejidad ciclomática por palabras clave de control
        decision_keywords = [
            r'\bif\b',
            r'\belse\s+if\b',
            r'\belif\b',
            r'\bfor\b',
            r'\bwhile\b',
            r'\bcase\b',
            r'\bcatch\b',
            r'\bexcept\b',
            r'&&',
            r'\|\|',
            r'\band\b',
            r'\bor\b',
            r'\?',
        ]

        total_decisions = 0
        for pattern in decision_keywords:
            total_decisions += len(re.findall(pattern, content))

        file_cc = max(1, 1 + total_decisions)

        # Detectar funciones básicas
        for i, line in enumerate(lines, 1):
            for pattern in func_patterns:
                match = re.search(pattern, line)
                if match:
                    func_name = next(g for g in match.groups() if g)
                    functions.append(FunctionMetadata(
                        name=func_name,
                        start_line=i,
                        end_line=min(loc, i + 15),
                        lines_of_code=15,
                        parameters_count=line.count(",") + 1 if "(" in line and ")" in line and line.split("(")[1].split(")")[0].strip() else 0,
                        cyclomatic_complexity=max(1, int(file_cc / max(1, len(functions) + 1))),
                        nesting_depth=1,
                    ))
                    break

        # Detectar clases
        class_pattern = r'\bclass\s+([a-zA-Z0-9_]+)'
        for i, line in enumerate(lines, 1):
            match = re.search(class_pattern, line)
            if match:
                classes.append(ClassMetadata(
                    name=match.group(1),
                    start_line=i,
                    end_line=min(loc, i + 50),
                    methods_count=len(functions),
                ))

        # Comentarios aproximados
        comment_lines = sum(1 for line in lines if line.strip().startswith(("//", "/*", "*", "#", "<!--")))
        comment_ratio = comment_lines / max(1, loc)

        mi = calculate_maintainability_index(loc, file_cc, comment_ratio)

        return FileNode(
            path=file_path,
            language=language,
            lines_of_code=loc,
            functions=functions,
            classes=classes,
            imports=list(set(imports)),
            cyclomatic_complexity_total=file_cc,
            maintainability_index=mi,
            raw_content=content,
        )
