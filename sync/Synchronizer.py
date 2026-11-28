class SyncError(Exception):
    """Raised when a target file does not contain a valid managed region."""


def locate_regions(lines, begin_marker, end_marker, file_name="<file>"):
    """Return [(begin_idx, end_idx, indent)] for every managed region.

    The whole file is validated before any region is returned. Stray, nested,
    reversed or unterminated markers raise SyncError, so a malformed file is
    never modified.
    """
    regions = []
    open_idx = None
    for idx, line in enumerate(lines):
        has_begin = begin_marker in line
        has_end = end_marker in line
        if has_begin and has_end:
            raise SyncError(f"{file_name}:{idx + 1}: begin and end markers on the same line")
        if has_begin:
            if open_idx is not None:
                raise SyncError(f"{file_name}:{idx + 1}: nested or duplicated begin marker "
                                f"(previous begin on line {open_idx + 1})")
            open_idx = idx
        elif has_end:
            if open_idx is None:
                raise SyncError(f"{file_name}:{idx + 1}: end marker without a preceding begin marker")
            indent = len(lines[open_idx]) - len(lines[open_idx].lstrip())
            regions.append((open_idx, idx, indent))
            open_idx = None
    if open_idx is not None:
        raise SyncError(f"{file_name}:{open_idx + 1}: begin marker without a matching end marker")
    if not regions:
        raise SyncError(f"{file_name}: no managed region {begin_marker} ... {end_marker}")
    return regions


def apply_regions(lines, regions, code_lines):
    """Replace the content of every region with code_lines (order preserved)."""
    result = list(lines)
    for begin_idx, end_idx, indent in sorted(regions, reverse=True):
        generated = [" " * indent + code + "\n" for code in code_lines]
        result = result[:begin_idx + 1] + generated + result[end_idx:]
    return result
