"""Static local dependency graph extraction; repository code is never executed."""
from __future__ import annotations
import ast
import re
from pathlib import Path
from collections import Counter

IGNORE = {'.git', '.venv', 'venv', '__pycache__', 'node_modules', 'dist', 'build', '.next', '.tox', '.mypy_cache'}
JS_IMPORT_RE = re.compile(r'(?:\bfrom\s*|\bimport\s*|\brequire\s*\(\s*)[\'\"]([^\'\"]+)[\'\"]')
JS_EXTENSIONS = ('.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.py')


def _python_targets(path: Path, node, root: Path, known: set[Path]):
    module = node.module or ""
    if node.level:
        package = path.parent
        for _ in range(max(node.level - 1, 0)):
            package = package.parent
        base = package.joinpath(*module.split('.')) if module else package
    else:
        base = root.joinpath(*module.split('.'))
    candidates = [base.with_suffix('.py'), base / '__init__.py']
    return [candidate for candidate in candidates if candidate in known and candidate != path]


def _js_targets(path: Path, specifier: str, known: set[Path]):
    if not specifier.startswith('.'):
        return []  # external packages are not repository file edges
    base = (path.parent / specifier).resolve()
    candidates = [base] if base.suffix else []
    candidates += [base.with_suffix(ext) for ext in JS_EXTENSIONS]
    candidates += [base / ('index' + ext) for ext in ('.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs')]
    return [candidate for candidate in candidates if candidate in known and candidate != path]


def build_dependency_graph(root: str, max_files: int = 1500):
    base = Path(root).expanduser().resolve()
    if not base.is_dir():
        raise ValueError(f"Repository directory does not exist: {base}")
    if max_files < 1:
        raise ValueError("max_files must be positive")
    supported = {'.py', '.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs'}
    files = []
    for path in base.rglob('*'):
        try:
            if path.is_symlink() or not path.is_file() or any(part in IGNORE for part in path.relative_to(base).parts):
                continue
            if path.suffix.lower() not in supported or path.stat().st_size > 1_000_000:
                continue
        except OSError:
            continue
        files.append(path.resolve())
        if len(files) >= max_files:
            break
    known = set(files)
    nodes, edges, imports = [], [], Counter()
    for path in files:
        rel = path.relative_to(base).as_posix()
        nodes.append({'id': rel, 'label': path.name, 'kind': 'file'})
        try:
            source = path.read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            continue
        targets = []
        if path.suffix.lower() == '.py':
            try:
                tree = ast.parse(source)
            except SyntaxError:
                tree = None
            if tree:
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            module_node = ast.ImportFrom(module=alias.name, names=[], level=0)
                            targets.extend(_python_targets(path, module_node, base, known))
                    elif isinstance(node, ast.ImportFrom):
                        targets.extend(_python_targets(path, node, base, known))
        else:
            for specifier in JS_IMPORT_RE.findall(source):
                targets.extend(_js_targets(path, specifier, known))
        for target in sorted(set(targets)):
            target_rel = target.relative_to(base).as_posix()
            if target_rel != rel:
                edges.append({'source': rel, 'target': target_rel, 'kind': 'imports'})
                imports[rel] += 1
    return {'root': str(base), 'nodes': nodes, 'edges': edges,
            'metrics': {'files': len(nodes), 'dependencies': len(edges), 'most_imports': imports.most_common(10)}}
