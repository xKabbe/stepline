# 0009: ty as Type Checker

!!! success "Status: Accepted · 2026-12-05"

## Context

stepline relies on static typing: the overloads of `assert_that` decide which assertion class
an editor offers, and the type checker runs in the pre-commit hooks and in CI. Until now, this
was pyright in strict mode, as mentioned in ADR 0002 and ADR 0008.

The other tools of the project come from Astral: uv manages the environment and the builds,
and ruff lints and formats the code. Astral also builds **ty**, a type checker and language
server written in Rust. Issue #73 evaluated ty next to pyright on the whole code base:

- ty checked `src` and `tests` in … seconds, pyright in … seconds.
- Both found the same real problems. The differences were in the inference of types, not in
  errors that one of them missed.
- ty keeps literal types when it solves a type variable: `assert_that(4)` is a
  `NumberAssert[Literal[4]]` for ty and a `NumberAssert[int]` for pyright. Both are valid
  readings of the typing specification.
- ty does not read pyright's suppression comments, so the deliberate wrong calls in the tests
  need their own comments.

## Decision

!!! abstract "In short"

    stepline checks its types with **ty** instead of pyright, configured in `pyproject.toml`
    under `[tool.ty]`.

- `poe typecheck`, the pre-commit hook and the CI job run `ty check` on `src` and `tests`.
- Deliberate type errors in tests are suppressed with `# ty: ignore[rule]`, naming the rule.
- Where ADR 0002 and ADR 0008 refer to pyright, the type checker of the project is meant,
  which is now ty. The decisions themselves stay as they are.
- Rules that should be stricter than ty's defaults are raised in `[tool.ty.rules]`.

## Alternatives

??? info "Keep pyright in strict mode"

    Mature, with a well-known strict mode and the most precise checks today. It is the only tool
    of the project outside the Astral ecosystem and needs Node.js behind its Python package.

??? info "Run ty and pyright side by side"

    Catches what either of them misses, but every deliberate wrong call needs two suppression
    comments, and the two tools sometimes infer different types, as for literals.

??? info "mypy"

    The original Python type checker, widely used and well documented. Slower than both
    alternatives, and its handling of overloads and new generic syntax lags behind.

## Consequences

<div class="grid" markdown>

!!! success "Positive"

    - One ecosystem for environment, linting, formatting and type checking.
    - Much faster type checks, locally and in CI.
    - A language server from the same team for editors that support it.

!!! warning "Negative"

    - ty is young: rules, defaults and inference may still change between versions.
    - There is no single strict mode; strictness is set per rule.
    - Type assertions in tests can depend on how a checker infers types, for example for
      literals, and must be written so that they do not rely on such details.

</div>

*[ADR]: Architecture Decision Record
*[CI]: Continuous integration
