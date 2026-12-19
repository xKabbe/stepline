# 0011: Soft Assertions

!!! success "Status: Accepted · 2026-12-18"

## Context

A failed check raises `AssertionFailedError` and stops the test at once. When a test checks
several fields of a response, the first failure hides all others, and every fix needs another
run to find the next one. [ADR 0008](0008-assertion-api-design.md) reserves the `with`
statement for this case: inside `with soft_assertions():`, failed checks are collected and
reported together at the end of the block. It leaves the design to a separate ADR.

Some facts shape the design:

- `_fail` is typed as `NoReturn`, and checks rely on it. `value_at` reads the value right after
  `contains_key`, and `element_at` indexes the sequence right after its range check. If `_fail`
  returned, these methods would go on and raise a `KeyError` or an `IndexError`.
- Checks are chained, as in `assert_that(user).is_not_none().is_instance_of(User)`. A raised
  error ends the whole statement, and inside a block it would end the block as well.
- The layers in [ADR 0004](0004-layered-architecture-with-import-linter.md) put `assertions` and
  `steps` side by side, so neither can import the other. Steps may collect failures in a similar
  way, but their semantics are not decided yet.

## Decision

!!! abstract "In short"

    `with soft_assertions():` collects every failed check inside the block and raises them
    together at its end. `_fail` keeps raising. Every public check is wrapped so that it catches
    its own failure inside a block, records it and lets the chain go on. The collector lives in
    the core, so steps can use it later.

### Collecting

- **`_fail` keeps raising.** Each public method of an assertion class is wrapped automatically,
  through `__init_subclass__` in `ObjectAssert`. Outside a block, the wrapper does nothing.
  Inside a block, it catches the `AssertionFailedError` of its own check, records the failure
  and returns the assertion itself, so the chain goes on with the next check.
- **A failed conversion skips the rest of its chain.** If `value_at` or `element_at` fails,
  there is no value to check. The conversion records the failure and returns an assertion of
  the class for the expected type whose checks do nothing. The next statement in the block runs
  as usual.
- **Each failure records where its check was called,** as file and line of the first frame
  outside stepline. The traceback no longer shows the line once failures are collected.
- **The collector lives in `stepline._core`** and is held in a `ContextVar`. `soft_assertions()`
  in `stepline.assertions` is the public wrapper around it. Threads and async tasks each get
  their own collector, and steps can use the same mechanism without importing the assertions.

### Reporting

- **At the end of the block,** nothing happens if no check failed.
- **One failure** raises the usual `AssertionFailedError` with the same message as without the
  block, so a single failure looks the same either way. The location of its check is added as a
  note, as pytest points at the `with` statement and not at the check.
- **Several failures** raise `SoftAssertionsFailedError`, a subclass of `AssertionFailedError`.
  pytest treats it as a normal test failure, and `pytest.raises(AssertionFailedError)` catches
  it. It holds every failure, and its message starts with a line such as "3 of 5 checks failed",
  followed by each failure with its location, headline and tree.

### Blocks and other exceptions

- **Nested blocks join the outermost one.** An inner block records into the collector of the
  outer block and reports nothing at its own end. All failures are raised once, at the end of
  the outermost block. This also covers a helper with its own block that is called inside a
  test with a block.
- **Other exceptions end the block at once and pass through unchanged,** such as a `KeyError`
  from the tested code or a `ValueError` for an invalid argument. The failures collected so far
  are added to the exception as notes, so none of them is lost, and `pytest.raises` outside the
  block still matches the type of the exception.
- **`soft_assertions()` also works as a decorator,** so `@soft_assertions()` collects the
  failures of a whole test function, with a new block for each call. It is a class with its
  own `__enter__`, `__exit__` and `__call__` instead of a generator with `@contextmanager` or a
  `ContextDecorator`, as both would leave a frame of `contextlib` in pytest's traceback.

### Steps

This ADR does not decide whether a step collects failures or stops at the first one. That is
part of the step semantics and gets its own ADR. Steps can reuse the collector in the core, so
both decisions can be made independently.

## Alternatives

??? info "Let `_fail` return inside a block"

    The simplest change, but every check would have to handle the case that `_fail` returns.
    Checks that go on after a failed precondition, such as `value_at` and `element_at`, would
    raise other errors instead, and a type checker could no longer rely on `NoReturn`.

??? info "Stop the chain at the first failed check"

    Easier to build, as only the block would catch the error. But the error would also end the
    rest of the block, which defeats the purpose. Catching per statement is not possible in
    Python without wrapping each check.

??? info "Report collected failures as an `ExceptionGroup`"

    Standard Python, and pytest can show it. But pytest prints a full traceback for each failure,
    which makes the report long, and the failures lose the shared summary line.

??? info "Let a nested block report at its own end"

    Each block would then be self-contained. But its error is an ordinary exception for the outer
    block and would end it, so the outer block would lose its remaining checks.

??? info "Decide soft assertions and steps together"

    Would make sure both fit together. But steps do not exist yet, and most of their questions
    have nothing to do with collecting failures. A shared collector in the core keeps the door
    open without blocking this feature.

## Consequences

<div class="grid" markdown>

!!! success "Positive"

    - All failed checks of a block show up in one run, each with its line.
    - A single failure looks the same with and without the block.
    - Existing checks need no changes, as the wrapper handles collecting for all of them.
    - Steps can collect failures with the same mechanism later.

!!! warning "Negative"

    - Every public check runs through a wrapper, which costs a little time outside a block, too.
    - Conversions need an extra path that returns an assertion whose checks do nothing.
    - A private method that is meant to be a check must not start with an underscore, or it is
      not wrapped.
    - Failures that are collected lose their traceback and keep only the location of the check.

</div>

*[ADR]: Architecture Decision Record
