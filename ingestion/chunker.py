from pathlib import Path
import hashlib

class CodeChunker:
    def __init__(self, max_lines: int = 60, line_overlap: int = 10):
        if max_lines < 1 or line_overlap < 0 or line_overlap >= max_lines:
            raise ValueError("Require max_lines >= 1 and 0 <= line_overlap < max_lines")
        self.max_lines = max_lines
        self.line_overlap = line_overlap

    def create_chunks(self, files):
        chunks = []
        for file in files:
            elements = file.get("code")
            if elements:
                for element in elements:
                    identity = f"{file['path']}::{element.get('parent') or ''}::{element['type']}::{element['name']}"
                    digest = hashlib.sha256((identity + element['content']).encode()).hexdigest()
                    chunks.append({
                        "chunk_id": digest,
                        "content": element["content"],
                        "metadata": {
                            "file_path": file["path"], "language": file.get("language", "text"),
                            "type": element["type"], "name": element["name"],
                            "parent": element.get("parent"), "start_line": element["start_line"],
                            "end_line": element["end_line"], "content_hash": hashlib.sha256(element["content"].encode()).hexdigest(),
                        }
                    })
            else:
                chunks.extend(self._chunk_text(file))
        return chunks

    def _chunk_text(self, file):
        content = file.get("content", "")
        if not content.strip():
            return []
        lines = content.splitlines()
        file_name = Path(file["path"]).name
        language = file.get("language", "text")
        chunks, start, index = [], 0, 0
        while start < len(lines):
            end = min(start + self.max_lines, len(lines))
            text = "\n".join(lines[start:end])
            digest = hashlib.sha256(f"{file['path']}:{text}".encode()).hexdigest()
            chunks.append({"chunk_id": digest, "content": text, "metadata": {
                "file_path": file["path"], "language": language, "type": "file" if len(lines) <= self.max_lines else "block",
                "name": file_name if len(lines) <= self.max_lines else f"{file_name}:{start + 1}-{end}",
                "start_line": start + 1, "end_line": end,
                "content_hash": hashlib.sha256(content.encode()).hexdigest(),
            }})
            if end == len(lines): break
            start += self.max_lines - self.line_overlap
            index += 1
        return chunks
