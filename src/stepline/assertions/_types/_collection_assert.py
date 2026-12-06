"""Assertions for collections."""

from collections.abc import Collection

from stepline.assertions._sized_assert import SizedAssert


class CollectionAssert[E](SizedAssert[Collection[E]]):
    """Assertions for collections such as lists, tuples and sets."""

    # TODO: Extend class-docstring with the list of checks and examples
