### Lens: tests

For changed or missing tests. The question is not "are there tests" but "would
these tests catch the bug". Attack:

- **Would it fail?** - if the change were reverted or subtly broken, which test
  goes red? A test that passes either way proves nothing.
- **Assertions** - tests that only check "no exception", truthiness, or call
  counts instead of the actual result.
- **Mocks** - mocks that re-implement the logic under test, stub away the
  behaviour that changed, or assert on implementation details; mocks of the
  project's own modules rather than a system boundary (external services,
  time, randomness).
- **Coverage of the change** - error paths, edge inputs and each branch the
  change added; a regression test for the bug being fixed.
- **Flakiness** - real clocks, sleeps, ordering between tests, shared state,
  network, randomness without a seed.
- **Honesty** - test names that claim more than the test checks, or that
  name the method called instead of the behaviour; skipped or pending tests
  that hide failures.
- **Wrong seam** - tests of private methods or internal structure instead of
  the public interface, so they break on a refactor that keeps behaviour;
  tests at a seam the plan did not agree, with the agreed seam left untested.
- **Side-channel checks** - a result checked by querying the database or
  reading a file when the interface under test can return it.
- **Tautological tests** - a test that asserts what it just set up, compares a value
  with itself, or re-computes the expected value with the code under test.
- **Source reading** - a test that greps or parses the source text instead of
  running the behaviour; it passes while the behaviour is broken.
- **Unprovable is not a pass** - a checker, eval or gate that passes when its
  evidence is missing, ambiguous or unattributable; a "fails on the old code"
  baseline that fails for an unrelated reason (an import or build error).
- **Harness hides the failure** - transaction-wrapped tests that cannot show a
  rollback, fixtures that skip the code path production takes, and a fixed
  clock that hides a period edge.

High: the headline behaviour is untested, or a test passes with the bug
present. Medium: an important branch or error path untested.
