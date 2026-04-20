def detect_tool_type(tool_name: str) -> str:
    prefix = tool_name.split(".", 1)[0].lower()

    if prefix in {"shell", "terminal", "exec", "command"}:
        return "execution"
    if prefix in {"file", "fs", "filesystem"}:
        return "filesystem"
    if prefix in {"web", "http", "browser"}:
        return "network"
    if prefix in {"db", "database", "sql"}:
        return "database"
    return "unknown"
