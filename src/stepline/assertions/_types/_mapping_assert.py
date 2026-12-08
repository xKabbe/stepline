"""Assertions for mappings."""

from collections.abc import Mapping

from stepline.assertions._sized_assert import SizedAssert


class MappingAssert[K, V](SizedAssert[Mapping[K, V]]):
    """Assertions for mappings such as dictionaries."""

    # TODO: Extend class-docstring with the list of checks and examples
