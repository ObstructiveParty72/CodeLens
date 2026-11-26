"""Lightweight audit for inline repository citations in generated answers."""
from __future__ import annotations
import re

CITATION_RE = re.compile(r"\[([^\[\]]+?):L(\d+)(?:-L?(\d+))?\]")


def audit_citations(answer: str, sources: list[dict]):
    """Check that inline path/line citations overlap at least one retrieved source."""
    citations = []
    warnings = []
    for match in CITATION_RE.finditer(answer or ""):
        path, start, end = match.group(1).strip(), int(match.group(2)), int(match.group(3) or match.group(2))
        citations.append({"file_path": path, "start_line": start, "end_line": end, "valid": False})
    if not citations:
        return {"citations": [], "valid_count": 0, "invalid_count": 0,
                "warnings": ["No inline [path:Lx-Ly] citations were found. Check the source panel before relying on implementation-specific claims."]}
    for citation in citations:
        for source in sources or []:
            path = str(source.get("file_path") or "")
            low, high = source.get("start_line"), source.get("end_line")
            if path == citation["file_path"] and isinstance(low, int) and isinstance(high, int) and citation["start_line"] <= high and citation["end_line"] >= low:
                citation["valid"] = True
                break
        if not citation["valid"]:
            warnings.append(f"Citation {citation['file_path']}:L{citation['start_line']}-L{citation['end_line']} does not overlap a retrieved source range.")
    return {"citations": citations, "valid_count": sum(c["valid"] for c in citations),
            "invalid_count": sum(not c["valid"] for c in citations), "warnings": warnings}
