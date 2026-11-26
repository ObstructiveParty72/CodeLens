"""Optional Tree-sitter parser registry; text chunking remains available without it."""
class CodeParser:
    def __init__(self):
        self.languages = {}
        try:
            from tree_sitter import Language
        except ImportError:
            return
        loaders = {
            "python": ("tree_sitter_python", "language"),
            "javascript": ("tree_sitter_javascript", "language"),
            "typescript": ("tree_sitter_typescript", "language_typescript"),
        }
        for name, (module_name, factory_name) in loaders.items():
            try:
                module = __import__(module_name)
                self.languages[name] = Language(getattr(module, factory_name)())
            except (ImportError, AttributeError, TypeError):
                continue

    def is_supported(self, language_name: str) -> bool:
        return language_name in self.languages

    def parse(self, code: str, language_name: str):
        if not self.is_supported(language_name):
            raise ValueError(f"No Tree-sitter grammar installed for: {language_name}")
        from tree_sitter import Parser
        return Parser(self.languages[language_name]).parse(code.encode("utf-8"))
