"""Assertions for booleans."""

from typing import Self

from stepline.assertions._object_assert import ObjectAssert


class BooleanAssert(ObjectAssert[bool]):
    """
    Assertions for `bool` values.

    `assert_that` returns this class only for real booleans. Values that are merely truthy or falsy, such as `1`, `0`
    or `""`, get the assertion class of their own type.

    The boolean checks:

    - `is_true`, `is_false`

    There are no negations: `is_not_true` would mean the same as `is_false`. All generic checks of `ObjectAssert`,
    such as `is_equal_to` or `is_instance_of`, are available as well.

    Every check returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(user.is_active, description="active flag").is_true()
        assert_that(response.ok).is_true()
        assert_that(order.is_canceled).is_false()
        ```
    """

    def is_true(self) -> Self:
        """
        Check that the value is `True`.

        Examples:
            ```python
            assert_that(user.is_approved).is_true()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not `True`.
        """
        __tracebackhide__ = True

        # noinspection PySimplifyBooleanCheck
        if self._actual is not True:
            self._fail(check="to be", expected=True)
        return self

    def is_false(self) -> Self:
        """
        Check that the value is `False`.

        Examples:
            ```python
            assert_that(order.is_canceled).is_false()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not `False`.
        """
        __tracebackhide__ = True

        # noinspection PySimplifyBooleanCheck
        if self._actual is not False:
            self._fail(check="to be", expected=False)
        return self
