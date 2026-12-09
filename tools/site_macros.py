"""Macros for the lessons (Zensical's macros plugin, mkdocs.yml `plugins`).

lab("modules/03-budget/README.md#a-naive") is the one way a lesson links into
the labs repo: extra.labs_url in mkdocs.yml holds the address, and this adds
the branch. lab() with no path links to the repo root.
"""
BRANCH = "blob/main"


def define_env(env):
    @env.macro
    def lab(path=""):
        base = env.variables["extra"]["labs_url"].rstrip("/")
        return f"{base}/{BRANCH}/{path.lstrip('/')}" if path else base
