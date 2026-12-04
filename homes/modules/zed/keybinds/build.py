"""Render the Zed keybind cheat sheet.

Usage: build.py TEMPLATE USER_KEYMAP TASKS ZED_VERSION PLATFORM OUT DEFAULT:FILE...

USER_KEYMAP and TASKS are the JSON that home-manager writes for Zed.
Each DEFAULT is a source label ("vim" or "zed") and the path to one of
Zed's bundled keymap files, which are JSON with comments and trailing
commas.
"""

import json
import sys


def strip_jsonc(text):
    """Drop // and /* */ comments and trailing commas outside strings."""
    out = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\":
                out.append(text[i + 1])
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
            out.append(c)
        elif text.startswith("//", i):
            while i < n and text[i] != "\n":
                i += 1
            continue
        elif text.startswith("/*", i):
            i = text.index("*/", i) + 2
            continue
        elif c in "]}":
            j = len(out) - 1
            while j >= 0 and out[j].isspace():
                j -= 1
            if j >= 0 and out[j] == ",":
                del out[j]
            out.append(c)
        else:
            out.append(c)
        i += 1
    return "".join(out)


def split_action(action):
    if isinstance(action, list):
        return action[0], (action[1] if len(action) > 1 else None)
    return action, None


def skip_context(context, platform):
    # Helix mode and other platforms' bindings never apply to this setup.
    if "helix" in context:
        return True
    for os_name in ("macos", "linux", "windows"):
        if os_name != platform and f"os == {os_name}" in context:
            return True
    return False


def flatten(blocks, source, platform):
    rows = []
    for block in blocks:
        context = block.get("context", "")
        if skip_context(context, platform):
            continue
        for key, action in block.get("bindings", {}).items():
            name, args = split_action(action)
            rows.append(
                {
                    "source": source,
                    "context": context or "Global",
                    "key": key,
                    "action": name,
                    "args": args,
                }
            )
    return rows


def main():
    template, user_keymap, tasks, version, platform, out, *defaults = sys.argv[1:]

    with open(user_keymap) as f:
        user_rows = flatten(json.load(f), "mine", platform)
    with open(tasks) as f:
        task_list = json.load(f)

    default_rows = []
    for spec in defaults:
        source, path = spec.split(":", 1)
        with open(path) as f:
            default_rows += flatten(json.loads(strip_jsonc(f.read())), source, platform)

    data = {
        "version": version,
        "platform": platform,
        "tasks": {t["label"]: t["command"] for t in task_list},
        "bindings": user_rows + default_rows,
    }
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")

    with open(template) as f:
        html = f.read()
    marker = "/*__KEYBIND_DATA__*/null"
    if marker not in html:
        sys.exit("template is missing the data marker")
    with open(out, "w") as f:
        f.write(html.replace(marker, payload))


if __name__ == "__main__":
    main()
