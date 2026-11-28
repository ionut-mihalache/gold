from abc import ABC

from abstract_classes.Visitor import Visitor
from backends import BACKENDS
from classes.BodyNode import BodyNode
from classes.ConstDefinitionNode import ConstDefinitionNode
from classes.DescriptionBlockNode import DescriptionBlockNode
from classes.DescriptionNode import DescriptionNode
from classes.FileNode import FileNode
from classes.FilesNode import FilesNode
from classes.HeaderNode import HeaderNode
from classes.LanguageNode import LanguageNode
from classes.TypeNode import TypeNode
from classes.TypesNode import TypesNode
from semantic.SemanticAnalyzer import markers_for
from sync.Synchronizer import apply_regions, locate_regions


class GenerationVisitor(Visitor, ABC):
    """Generates code and computes the new content of every target file.

    Nothing is written here: the result is collected in `planned`
    (path -> list of lines) so that the caller can write all files only after
    every region has been generated, or compare them in --check mode.
    The AST must have passed SemanticAnalyzer beforehand.
    """

    def __init__(self):
        self.__description_block_node: DescriptionBlockNode | None = None
        self.__curr_language_node: LanguageNode | None = None
        self.__code_lines: list[str] | None = None
        self.original: dict[str, list[str]] = {}
        self.planned: dict[str, list[str]] = {}

    def visit_description_node(self, node: DescriptionNode):
        for block in node.get_description_blocks():
            self.__description_block_node = block
            self.visit_description_block_node(block)
            self.__description_block_node = None

    def visit_description_block_node(self, node: DescriptionBlockNode):
        self.visit_header_node(node.get_header_node())

    def visit_header_node(self, node: HeaderNode):
        for language in node.get_languages():
            self.visit_language_node(language)

    def visit_language_node(self, node: LanguageNode):
        self.__curr_language_node = node
        self.__code_lines = self.visit_body_node(node.get_body_node())
        self.visit_files_node(node.get_files_node())
        self.__code_lines = None

    def visit_files_node(self, node: FilesNode):
        for file in node.get_files():
            self.visit_file_node(file)

    def visit_file_node(self, node: FileNode):
        path = node.get_name()
        if path not in self.planned:
            with open(path, encoding="utf-8") as f:
                self.original[path] = f.readlines()
            self.planned[path] = list(self.original[path])

        begin, end = markers_for(node, self.__description_block_node.get_name())
        lines = self.planned[path]
        regions = locate_regions(lines, begin, end, path)
        self.planned[path] = apply_regions(lines, regions, self.__code_lines)

    def visit_types_node(self, node: TypesNode):
        pass

    def visit_type_node(self, node: TypeNode):
        pass

    def visit_body_node(self, node: BodyNode):
        return [self.visit_definition_node(d) for d in node.get_definitions()]

    def visit_definition_node(self, node):
        if type(node) is ConstDefinitionNode:
            return self.__visit_const_node(node)
        raise NotImplementedError(f"unsupported definition {type(node).__name__}")

    def __visit_const_node(self, node: ConstDefinitionNode):
        language = self.__curr_language_node.get_name()
        construct = self.__curr_language_node.lookup_type_id(node.get_type()).get_orig_name()
        return BACKENDS[language]["const"](construct, node.get_name(), node.get_value())
