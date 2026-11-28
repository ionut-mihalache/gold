"""Validation, generation and synchronization of an already built AST.

Kept separate from gold.py so it can be used and tested without the ANTLR
runtime.
"""
from semantic.SemanticAnalyzer import SemanticAnalyzer
from sync.Synchronizer import SyncError
from visitors.GenerationVisitor import GenerationVisitor


def run(description_nodes, check=False, out=print):
    """Return the process exit code (0 ok, 1 validation error, 2 drift)."""
    analyzer = SemanticAnalyzer()
    for root in description_nodes:
        analyzer.check(root)
    if analyzer.errors:
        for e in analyzer.errors:
            out("error: " + e)
        out("No file was modified.")
        return 1

    generator = GenerationVisitor()
    try:
        for root in description_nodes:
            root.accept(generator)
    except SyncError as e:
        # e.g. a managed region that contains the markers of another region
        out("error: " + str(e))
        out("No file was modified.")
        return 1

    changed = [p for p in generator.planned if generator.planned[p] != generator.original[p]]
    if check:
        for p in changed:
            out("out of date: " + p)
        return 2 if changed else 0

    for p in changed:
        with open(p, "w", encoding="utf-8") as f:
            f.writelines(generator.planned[p])
        out("updated: " + p)
    return 0
