"""Syntax-aware symbol extraction helpers for the Code Explorer."""
import ast
import re

def _symbols(source: str, suffix: str):
    found = []
    if suffix == '.py':
        try:
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    found.append({'name': node.name, 'kind': 'class' if isinstance(node, ast.ClassDef) else 'function', 'line': node.lineno, 'end': getattr(node, 'end_lineno', node.lineno)})
        except SyntaxError:
            pass
    else:
        # Lightweight symbol extraction for common JS/TS, Java, Go and Rust declarations.
        patterns = [
            ('class', re.compile(r'^\s*(?:export\s+)?(?:abstract\s+)?class\s+([\w$]+)', re.M)),
            ('function', re.compile(r'^\s*(?:export\s+)?(?:async\s+)?function\s+([\w$]+)', re.M)),
            ('function', re.compile(r'^\s*(?:export\s+)?(?:const|let|var)\s+([\w$]+)\s*=\s*(?:async\s*)?(?:\([^\n]*\)|[\w$]+)\s*=>', re.M)),
            ('function', re.compile(r'^\s*(?:pub\s+)?fn\s+([\w$]+)', re.M)),
            ('function', re.compile(r'^\s*(?:func|def)\s+([\w$]+)', re.M)),
        ]
        for kind, pattern in patterns:
            for match in pattern.finditer(source):
                found.append({'name': match.group(1), 'kind': kind, 'line': source.count('\n', 0, match.start()) + 1, 'end': source.count('\n', 0, match.end()) + 1})
    return sorted(found, key=lambda x: (x['line'], x['name']))

