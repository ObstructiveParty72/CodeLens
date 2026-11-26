from pathlib import Path
from .file_filter import get_language, should_ignore
from .parser import CodeParser
from .extractor import CodeExtractor

class RepositoryScanner:
    def __init__(self, max_files: int = 10000, max_file_size: int = 2_000_000):
        if max_files < 1 or max_file_size < 1:
            raise ValueError("Repository scan limits must be positive")
        self.max_files = max_files
        self.max_file_size = max_file_size
        self.parser = CodeParser()
        self.extractor = CodeExtractor()

    def scan(self, repository_path: str):
        repository_path = Path(repository_path)
        if not repository_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {repository_path}")

        files = []
        for file_path in repository_path.rglob("*"):
            if len(files) >= self.max_files:
                break
            if not file_path.is_file() or file_path.is_symlink():
                continue
            relative_path = file_path.relative_to(repository_path)
            if should_ignore(relative_path):
                continue
            language = get_language(file_path)
            if language is None:
                continue

            try:
                if file_path.stat().st_size > self.max_file_size:
                    continue
            except OSError:
                continue

            try:
                source_code = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue

            parsed_code = None
            parse_error = None

            if self.parser.is_supported(language):
                try:
                    tree = self.parser.parse(source_code, language)
                    if tree.root_node.has_error:
                        parse_error = "Tree-sitter detected one or more syntax errors; extracted symbols may be incomplete"
                    parsed_code = self.extractor.extract(tree, source_code, language)
                except Exception as exc:
                    parsed_code = None
                    # Keep scanning; expose parse failures in the file record.
                    parse_error = f"{type(exc).__name__}: {exc}"

            files.append({
                "path": relative_path.as_posix(),
                "language": language,
                "extension": file_path.suffix.lower(),
                "size": file_path.stat().st_size,
                "code": parsed_code,
                "content": source_code,
                "parse_error": parse_error,
            })
        return files
