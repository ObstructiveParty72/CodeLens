class ContextBuilder:
    """Build a deduplicated context bounded by an approximate token budget."""
    def __init__(self, max_chars=24000):
        self.max_chars = max_chars

    def build(self, results):
        context_parts, seen, used = [], set(), 0
        for result in results:
            payload = getattr(result, "payload", None) or {}
            content = (payload.get("content") or "").strip()
            identity = (payload.get("file_path"), payload.get("start_line"), payload.get("end_line"), content)
            if not content or identity in seen: continue
            seen.add(identity)
            file_path = payload.get("file_path", "unknown")
            name = payload.get("name", "unknown")
            chunk_type = payload.get("type", "unknown")
            start, end = payload.get("start_line", "?"), payload.get("end_line", "?")
            block = f"--- Source: {file_path} (Lines {start}-{end}) ---\nElement: {chunk_type} {name}\n```\n{content}\n```"
            remaining = self.max_chars - used
            if remaining <= 0: break
            if len(block) > remaining:
                if remaining < 300: break
                block = block[:remaining] + "\n[Context truncated]"
            context_parts.append(block)
            used += len(block) + 2
        return "\n\n".join(context_parts)
