"""Language-aware Tree-sitter extraction with enclosing-symbol metadata."""

class CodeExtractor:
    PYTHON_FUNCTIONS = {"function_definition"}
    PYTHON_CLASSES = {"class_definition"}
    JS_FUNCTIONS = {"function_declaration", "function_expression", "arrow_function", "method_definition", "method_signature"}
    JS_CLASSES = {"class_declaration", "class_expression"}
    IMPORTS = {"import_statement", "import_from_statement", "import_declaration"}
    PYTHON_ASSIGNMENTS = {"assignment", "augmented_assignment", "annotated_assignment"}
    JS_ASSIGNMENTS = {"lexical_declaration", "variable_declaration"}

    def extract(self, tree, source_code, language="python"):
        source_bytes = source_code.encode("utf-8")
        results = []
        self._walk(tree.root_node, results, source_bytes, language, None, None, module_level=False)
        return results

    def _walk(self, node, results, source_bytes, language, parent_symbol, parent_kind, module_level=False):
        is_python = language == "python"
        is_class = node.type in (self.PYTHON_CLASSES if is_python else self.JS_CLASSES)
        is_function = node.type in (self.PYTHON_FUNCTIONS if is_python else self.JS_FUNCTIONS)
        is_import = node.type in self.IMPORTS
        is_assignment = module_level and node.type in (self.PYTHON_ASSIGNMENTS if is_python else self.JS_ASSIGNMENTS)
        name_node = node.child_by_field_name("name")
        if not name_node and is_function and node.type in {"arrow_function", "function_expression"}:
            parent = node.parent
            if parent and parent.type == "variable_declarator":
                name_node = parent.child_by_field_name("name")
        name = name_node.text.decode("utf-8", errors="replace") if name_node else None
        content = source_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="replace")
        symbol_type = (
            "class" if is_class else
            "method" if is_function and parent_kind == "class" else
            "function" if is_function else
            "import" if is_import else
            "constant" if is_assignment else None
        )
        if symbol_type:
            if not name:
                name = f"anonymous_{node.start_point[0] + 1}"
            results.append({
                "type": symbol_type,
                "name": name,
                "parent": parent_symbol,
                "start_line": node.start_point[0] + 1,
                "end_line": node.end_point[0] + 1,
                "content": content,
            })
        next_symbol = name if (is_class or is_function) and name else parent_symbol
        next_kind = "class" if is_class else "function" if is_function else parent_kind
        for child in node.children:
            # Only direct module-level declarations are considered constants.
            self._walk(child, results, source_bytes, language, next_symbol, next_kind, module_level=(node.type == "module" or node.type == "program"))
