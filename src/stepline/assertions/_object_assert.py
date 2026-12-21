"""The base assertion class with the generic assertions that work for every value."""

import functools
import inspect
import types
import typing
from collections.abc import Callable, Mapping
from contextvars import ContextVar
from typing import Any, ClassVar, NoReturn, Self

from stepline._core.failure import Failure, NotSet
from stepline._core.failure_collector import caller_location, current_collector
from stepline.errors import AssertionFailedError

_CHECK_DEPTH: ContextVar[int] = ContextVar("stepline_check_depth", default=0)
"""How deep the running check is nested in other checks, so that only the outermost one is counted and collected."""

_CONVERSION_TARGETS: dict[Callable[..., Any], Callable[..., type[ObjectAssert[Any]]]] = {}
"""The conversions by their method, each with a function that returns the class it would have returned."""


def _conversion[F: Callable[..., Any]](target: Callable[..., type[ObjectAssert[Any]]]) -> Callable[[F], F]:
    """
    Mark a method as a conversion, so that a failure inside a soft block skips the rest of its chain.

    Args:
        target: A function that gets the same arguments as the conversion, `self` included, and returns the assertion
            class that the conversion would have returned.

    Returns:
        A decorator that registers the method and returns it unchanged.
    """

    def register(method: F) -> F:
        """
        Register the method as a conversion.

        Args:
            method: The conversion to register.

        Returns:
            The method itself.
        """
        _CONVERSION_TARGETS[method] = target
        return method

    return register


def _collect_failures(method: Callable[..., Any]) -> Callable[..., Any]:
    """
    Wrap a check so that it records its failure inside a block of soft assertions instead of raising it.

    Outside a block, and for a check that another check calls, the wrapper only calls the check. For the outermost
    check inside a block, it counts the check and records a failure with the place of the call. The check then
    returns the assertion itself, so that the chain goes on.

    Args:
        method: The public check to wrap.

    Returns:
        The wrapped check.
    """

    @functools.wraps(method)
    def wrapper(self: ObjectAssert[Any], *args: object, **kwargs: object) -> ObjectAssert[Any]:
        """
        Call the check, and record its failure instead of raising it if it is the outermost check inside a block.

        Args:
            self: The assertion the check runs on.
            *args: The positional arguments of the check.
            **kwargs: The keyword arguments of the check.

        Returns:
            What the check returns, or the assertion itself if the check failed and its failure was recorded.

        Raises:
            AssertionFailedError: If the check failed outside a block, or inside another check.
        """
        __tracebackhide__ = True

        if self._skipped:
            return self

        collector = current_collector()
        if collector is None or _CHECK_DEPTH.get() > 0:
            return method(self, *args, **kwargs)

        collector.record_check()

        token = _CHECK_DEPTH.set(1)

        try:
            return method(self, *args, **kwargs)
        except AssertionFailedError as error:
            collector.record_failure(error.failure, location=caller_location())

            target = _CONVERSION_TARGETS.get(method)
            if target is not None:
                return _skipped_assertion(target(self, *args, **kwargs))

            return self
        finally:
            _CHECK_DEPTH.reset(token)

    return wrapper


def _wrap_checks(cls: type[ObjectAssert[Any]]) -> None:
    """
    Wrap every public method that an assertion class defines itself, so that its failures can be collected.

    Inherited methods are not wrapped again, as the class that defines them wrapped them already.

    Args:
        cls: The assertion class whose checks to wrap.
    """
    for name, value in list(cls.__dict__.items()):
        if not name.startswith("_") and callable(value):
            setattr(cls, name, _collect_failures(value))


def _bound_type_of(cls: type[ObjectAssert[Any]]) -> object:
    """
    Return the type that an assertion class is bound to by its base class, such as `Money` for `ObjectAssert[Money]`.

    Each class takes the bound type of its first base that is an assertion class. If that type is still a type
    parameter of the base, such as `S` in `SizedAssert[S]`, the class's type argument at the same position replaces
    it, so `StringAssert(SizedAssert[str])` is bound to `str`. A class without a type argument, such as
    `EmailAssert(StringAssert)`, keeps the bound type of its base, and a generic class such as `MyAssert[T]` keeps the
    type parameter.

    Args:
        cls: The new assertion class.

    Returns:
        The bound type: a class, a type parameter, or a type expression such as `Collection[E]` or `bytes | bytearray`.

    Raises:
        AssertionError: Never, as every assertion class has a base that is an assertion class.
    """
    for base in types.get_original_bases(cls):
        origin = typing.get_origin(base) or base

        if not (isinstance(origin, type) and issubclass(origin, ObjectAssert)):
            continue

        bound_type = origin._bound_type

        if bound_type in origin.__type_params__:
            return typing.get_args(base)[origin.__type_params__.index(bound_type)]

        return bound_type

    raise AssertionError("unreachable")


def _check_public_methods(cls: type[ObjectAssert[Any]]) -> None:
    """
    Check that every public method of a custom assertion class is marked with `@check`.

    A public method without `@check` would return `None` and break the chain, and its calls of `fail_check` would not
    be turned into failures. Properties, static methods, class methods and private methods are not checked. The
    classes of stepline are exempt, as they do not use `@check` yet.

    Args:
        cls: The new assertion class.

    Raises:
        TypeError: If a public method of the class is not marked with `@check`.
    """
    if cls.__module__ == "stepline" or cls.__module__.startswith("stepline."):
        return

    from stepline.assertions._check import is_check

    names = [
        name
        for name, value in cls.__dict__.items()
        if not name.startswith("_") and inspect.isfunction(value) and not is_check(value)
    ]

    if names:
        raise TypeError(f"{cls.__qualname__} must mark every public method with @check, missing on {', '.join(names)}")


def _skipped_assertion[A: ObjectAssert[Any]](cls: type[A]) -> A:
    """
    Create an assertion whose checks do nothing, for the rest of a chain after a failed conversion.

    The assertion is created without `__init__`, as there is no value to check and some classes work on the value
    when they are created, such as `UrlAssert`, which parses it.

    Args:
        cls: The assertion class that the conversion would have returned.

    Returns:
        An assertion of that class whose checks return it without checking anything.
    """
    assertion = cls.__new__(cls)
    assertion._skipped = True
    return assertion


def _class_of_expected_type(
    _assertion: object, _position: object, expected_type: type = object, *, using: type[ObjectAssert[Any]] | None = None
) -> type[ObjectAssert[Any]]:
    """
    Return the assertion class that `value_at` or `element_at` would have returned, for a skipped chain.

    Args:
        _assertion: The assertion the conversion was called on.
        _position: The key or the index of the conversion.
        expected_type: The type that the converted value must have.
        using: The assertion class given for the converted value, which takes precedence over the expected type.

    Returns:
        The class given by `using`, or else the class for the expected type.
    """
    if using is not None:
        return using

    from stepline.assertions._assert_that import assertion_class_for

    return assertion_class_for(expected_type)


def _instance_type(bound_type: object) -> type | types.UnionType | None:
    """
    Turn the bound type of an assertion class into a type that `isinstance` can check values against.

    Args:
        bound_type: The bound type of the class, as `_bound_type_of` returns it.

    Returns:
        The class itself, the origin of a generic type such as `Collection` for `Collection[E]`, or a union of classes
        such as `bytes | bytearray`. `None` if there is nothing to check against, such as for a type parameter, `Any`
        or a union with a generic member.
    """
    if bound_type is Any:
        return None

    if isinstance(bound_type, type):
        return bound_type

    if isinstance(bound_type, types.UnionType):
        if all(isinstance(member, type) for member in typing.get_args(bound_type)):
            return bound_type
        return None

    origin = typing.get_origin(bound_type)
    if isinstance(origin, type):
        return origin

    return None


def _assertion_with[A: ObjectAssert[Any]](actual: object, /, *, using: type[A], description: str | None = None) -> A:
    """
    Create an assertion of the given class, after checking that the value fits the type the class is bound to.

    A value of the wrong type fails the check "to be an instance of". Inside a block of soft assertions, the failure
    is collected, and the returned assertion skips its checks, as there is no value of the right type to check.

    Args:
        actual: The value to check.
        using: The assertion class to create.
        description: A name for the value, shown in failure messages.

    Returns:
        The assertion of the given class, or one whose checks do nothing if the value has the wrong type inside a soft
        block.

    Raises:
        TypeError: If `using` is not a subclass of `ObjectAssert`.
        AssertionFailedError: If the value is not an instance of the type the class is bound to.
    """
    __tracebackhide__ = True

    if not (isinstance(using, type) and issubclass(using, ObjectAssert)):
        raise TypeError(f"using must be a subclass of ObjectAssert, not {using!r}")

    instance_type = _instance_type(using._bound_type)

    if instance_type is not None and not isinstance(actual, instance_type):
        ObjectAssert(actual, description=description).is_instance_of(instance_type)
        return _skipped_assertion(using)

    return using(actual, description=description)


class ObjectAssert[T]:
    """
    Generic assertions that work for every value, and the base of all assertion classes.

    `assert_that` returns this class for values without a type-specific assertion class,
    for example `None` or instances of your own classes. All type-specific classes, such as
    `NumberAssert` or `StringAssert`, inherit its assertions.

    The generic checks, each with its negation:

    - Equality: `is_equal_to`, `is_not_equal_to`
    - Identity: `is_same_as`, `is_not_same_as`
    - `None`: `is_none`, `is_not_none`
    - Type: `is_instance_of`, `is_not_instance_of`
    - Custom condition: `satisfies`

    All checks except `satisfies` come with their negation. For `satisfies`, negate the condition itself. Every check
    returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`, or is
    collected inside a `soft_assertions()` block. For that, every public method of an assertion class is wrapped when
    the class is created, so a new check needs no extra code to work in a block.

    To write checks of your own, inherit this class with the type of your values, such as `ObjectAssert[Money]`, and
    mark each check with `@check`. Pass the class to `assert_that` with `using=` to get its checks.

    Examples:
        ```python
        assert_that(user, description="current user").is_not_none().is_instance_of(User)
        assert_that(cache.get("config")).is_same_as(config)
        ```

    Args:
        actual: The value to check.
        description: A name for the value, shown in failure messages, e.g. "status code".
    """

    _skipped: bool = False
    """Whether the checks of this assertion do nothing, as a conversion before it failed inside a soft block."""

    _bound_type: ClassVar[object]
    """The type that the class is bound to by its base class, such as `Money` for `ObjectAssert[Money]`."""

    def __init__(self, actual: T, *, description: str | None = None) -> None:
        self._actual = actual
        self._description = description

    def __init_subclass__(cls, **kwargs: object) -> None:
        """
        Prepare every new assertion class: check its methods, find its bound type and wrap its checks.

        Wrapping the checks makes soft assertions work for every class without extra code.

        Args:
            **kwargs: Passed on to the next class in the method resolution order.

        Raises:
            TypeError: If a custom class has a public method that is not marked with `@check`.
        """
        super().__init_subclass__(**kwargs)

        _check_public_methods(cls)
        cls._bound_type = _bound_type_of(cls)

        _wrap_checks(cls)

    @property
    def actual(self) -> T:
        """
        The value that this assertion checks.

        Custom checks read the value from here.

        Examples:
            ```python
            @check
            def is_expensive(self) -> None:
                if self.actual.amount <= 100:
                    fail_check("to be expensive", details={"limit": 100})
            ```
        """
        return self._actual

    def is_equal_to(self, expected: object) -> Self:
        """
        Check that the value is equal to the expected value, using `==`.

        Examples:
            ```python
            assert_that(response.status_code).is_equal_to(200)
            assert_that([1, 2]).is_equal_to([1, 2])
            ```

        Args:
            expected: The value that the checked value must be equal to.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not equal to the expected value.
        """
        __tracebackhide__ = True

        if self._actual != expected:
            self._fail(check="to be equal to", expected=expected)
        return self

    def is_not_equal_to(self, expected: object) -> Self:
        """
        Check that the value is not equal to the given value, using `!=`.

        Examples:
            ```python
            assert_that(new_password).is_not_equal_to(old_password)
            ```

        Args:
            expected: The value that the checked value must not be equal to.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is equal to the given value.
        """
        __tracebackhide__ = True

        if self._actual == expected:
            self._fail(check="not to be equal to", expected=expected, negated=True)
        return self

    def is_same_as(self, expected: object) -> Self:
        """
        Check that the value is the same object as the expected one, using `is`.

        Examples:
            ```python
            assert_that(get_config()).is_same_as(get_config())
            ```

        Args:
            expected: The object that the checked value must be.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is a different object.
        """
        __tracebackhide__ = True

        if self._actual is not expected:
            self._fail(check="to be the same object as", expected=expected)
        return self

    def is_not_same_as(self, expected: object) -> Self:
        """
        Check that the value is a different object than the given one, using `is not`.

        Examples:
            ```python
            copy = original.copy()
            assert_that(copy).is_not_same_as(original)
            ```

        Args:
            expected: The object that the checked value must not be.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is the same object.
        """
        __tracebackhide__ = True

        if self._actual is expected:
            self._fail(check="not to be the same object as", expected=expected, negated=True)
        return self

    def is_none(self) -> Self:
        """
        Check that the value is `None`.

        Examples:
            ```python
            assert_that(user.deleted_at).is_none()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not `None`.
        """
        __tracebackhide__ = True

        if self._actual is not None:
            self._fail(check="to be", expected=None)
        return self

    def is_not_none(self) -> Self:
        """
        Check that the value is not `None`.

        Examples:
            ```python
            assert_that(user.id).is_not_none()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is `None`.
        """
        __tracebackhide__ = True

        if self._actual is None:
            self._fail(check="not to be", expected=None, negated=True)
        return self

    def is_instance_of(self, expected_type: type[object] | types.UnionType) -> Self:
        """
        Check that the value is an instance of the expected type or of one of its subclasses.

        Examples:
            ```python
            assert_that(response.json()).is_instance_of(dict)
            assert_that(True).is_instance_of(int)
            assert_that(user_id).is_instance_of(int | str)
            ```

        Args:
            expected_type: The type that the checked value must be an instance of, or a union of types such as
                `int | str`.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not an instance of the expected type.
        """
        __tracebackhide__ = True

        if not isinstance(self._actual, expected_type):
            self._fail(check="to be an instance of", expected=expected_type, found=type(self._actual))
        return self

    def is_not_instance_of(self, expected_type: type[object] | types.UnionType) -> Self:
        """
        Check that the value is not an instance of the given type or of one of its subclasses.

        Examples:
            ```python
            assert_that(result).is_not_instance_of(Exception)
            assert_that(user_id).is_not_instance_of(float | complex)
            ```

        Args:
            expected_type: The type that the checked value must not be an instance of, or a union of types such as
                `float | complex`.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is an instance of the given type.
        """
        __tracebackhide__ = True

        if isinstance(self._actual, expected_type):
            self._fail(check="not to be an instance of", expected=expected_type, found=type(self._actual), negated=True)
        return self

    def satisfies(self, predicate: Callable[[T], object], *, label: str | None = None) -> Self:
        r"""
        Check that the value satisfies a condition of your own.

        The value passes if `predicate` returns a truthy result for it. The result does not need to be a `bool`, so
        functions such as `re.Pattern.fullmatch`, which return a match or `None`, work as well. If `predicate` raises
        an error, the error is passed on and not turned into a failed check, because it is a mistake in the test.

        The failure message names the condition by `label`, or else by the name of the function. Lambdas have no
        useful name, so give them a label.

        Examples:
            ```python
            assert_that(port).satisfies(is_valid_port)
            assert_that(user.email).satisfies(lambda email: "@" in email, label="an email address")
            assert_that(order_id).satisfies(re.compile(r"\d{8}").fullmatch)
            ```

        Args:
            predicate: The condition, called with the value. Its result decides whether the check passes.
            label: A name for the condition, shown in the failure message, e.g. "an email address".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If `predicate` returns a falsy result.
        """
        __tracebackhide__ = True

        if not predicate(self._actual):
            self._fail(check=f"to satisfy {self._condition_name(predicate=predicate, label=label)}")
        return self

    def _fail(
        self,
        check: str,
        expected: object = NotSet.NOT_SET,
        found: object = NotSet.NOT_SET,
        negated: bool = False,
        details: Mapping[str, object] | None = None,
    ) -> NoReturn:
        """
        Raise an `AssertionFailedError` with a failure for this assertion's value and description.

        Args:
            check: The check as a readable phrase, e.g. "to be equal to".
            expected: The expected value, or `NotSet.NOT_SET` if the check has none. `None` is a valid expected
                value, e.g. for `is_none()`.
            found: The part of the value that the check compared with the expected value, e.g. its type for
                `is_instance_of()` or its length for `has_length()`. `NotSet.NOT_SET` if the check compared the
                value itself.
            negated: Whether the check is negated, e.g. for `is_not_equal_to()`. The expected value is then the value
                that must not be found.
            details: Further values that explain the failure, by label, e.g. `{"missing": [3]}`. They are shown below
                the comparison, in the given order.

        Raises:
            AssertionFailedError: Always, with the failure that describes the failed check.
        """
        __tracebackhide__ = True

        raise AssertionFailedError(
            failure=Failure(
                check=check,
                actual=self._actual,
                expected=expected,
                found=found,
                negated=negated,
                description=self._description,
                details=details or {},
            )
        )

    @staticmethod
    def _condition_name(predicate: Callable[..., object], label: str | None) -> str:
        """
        Return the name of a condition for a failure message.

        Args:
            predicate: The condition, named by its function name if it has a useful one.
            label: A name given for the condition, which takes precedence.

        Returns:
            The label if given, else the function name, else "the given condition" for a lambda.
        """
        name = getattr(predicate, "__name__", "<lambda>")
        return label or ("the given condition" if name == "<lambda>" else name)


_wrap_checks(ObjectAssert)
ObjectAssert._bound_type = ObjectAssert.__type_params__[0]
