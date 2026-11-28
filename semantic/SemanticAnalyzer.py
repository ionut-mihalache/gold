import os

from classes.ConstDefinitionNode import ConstDefinitionNode
from sync.Synchronizer import SyncError, locate_regions
from backends import BACKENDS


def markers_for(file_node, description_name):
    return (f"{file_node.get_start_block()}({description_name})",
            f"{file_node.get_end_block()}({description_name})")


class SemanticAnalyzer:
    def __init__(self):
        self.errors: list[str] = []
        self.__description_names: set[str] = set()

    def check(self, description_node):
        for block in description_node.get_description_blocks():
            self.__check_block(block)
        return self.errors

    def __check_block(self, block):
        name = block.get_name()
        if name in self.__description_names:
            self.errors.append(f"description '{name}': defined more than once")
        self.__description_names.add(name)

        seen_languages = set()
        for language in block.get_header_node().get_languages():
            lang = language.get_name()
            if lang in seen_languages:
                self.errors.append(f"description '{name}': language '{lang}' declared twice")
            seen_languages.add(lang)
            if lang not in BACKENDS:
                self.errors.append(f"description '{name}': no generation backend for '{lang}'")

            seen_consts = set()
            for definition in language.get_body_node().get_definitions():
                if isinstance(definition, ConstDefinitionNode):
                    if definition.get_name() in seen_consts:
                        self.errors.append(f"description '{name}': constant "
                                           f"'{definition.get_name()}' defined twice")
                    seen_consts.add(definition.get_name())
                    if language.lookup_type_id(definition.get_type()) is None:
                        self.errors.append(f"description '{name}', language '{lang}': type "
                                           f"'{definition.get_type()}' of '{definition.get_name()}' "
                                           f"is not declared in the types block")

            for file_node in language.get_files_node().get_files():
                path = file_node.get_name()
                if not os.path.isfile(path):
                    self.errors.append(f"description '{name}': target file '{path}' does not exist")
                    continue
                begin, end = markers_for(file_node, name)
                with open(path, encoding="utf-8") as f:
                    lines = f.readlines()
                try:
                    locate_regions(lines, begin, end, path)
                except SyncError as e:
                    self.errors.append(f"description '{name}': {e}")
