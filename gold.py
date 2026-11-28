import argparse
import os
import sys

from antlr4 import CommonTokenStream, FileStream

from grammars.gen.GOLDLexer import GOLDLexer
from grammars.gen.GOLDParser import GOLDParser
from visitors.GOLDParserBaseVisitor import GOLDParserBaseVisitor
import pipeline


def parse(path):
    parser = GOLDParser(CommonTokenStream(GOLDLexer(FileStream(path, encoding="utf-8"))))
    tree = parser.description()
    if parser.getNumberOfSyntaxErrors() > 0:
        return None
    return GOLDParserBaseVisitor().visit(tree)


def main():
    ap = argparse.ArgumentParser(description="GOLD compiler and synchronizer")
    ap.add_argument("files", nargs="+", help="GOLD specification files")
    ap.add_argument("--dir", default="descriptions",
                    help="directory containing the specification files (default: descriptions)")
    ap.add_argument("--check", action="store_true",
                    help="do not write; exit 2 if any managed region is out of date (for CI)")
    args = ap.parse_args()

    roots = []
    for name in args.files:
        root = parse(os.path.join(args.dir, name))
        if root is None:
            print(f"error: syntax errors in {name}. No file was modified.")
            sys.exit(1)
        roots.append(root)

    sys.exit(pipeline.run(roots, check=args.check))


if __name__ == "__main__":
    main()
