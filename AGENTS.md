# Working on HIVE Earn submission packages

Choose the `HIVE-…` directory for the assignment and start with its README, license, fixtures and tests. Each directory is its own deliverable. Check the current branch and any open work for that assignment before editing. Keep changes inside the selected package unless the task explicitly spans packages.

## Prepare and verify a candidate

Identify the requested deliverable, acceptance criteria, inputs, supported environment and any rights or attribution obligations. Use synthetic or redistributable fixtures. Reproduce a failure in a disposable copy, change the smallest relevant part, and verify through the package's documented entry point. Preserve previously delivered evidence; attach subsequent results to the revision actually tested.

The Python suites for [HIVE-042](HIVE-042-donghua/README.md) and [HIVE-043](HIVE-043-team-room/README.md) use paths relative to the working directory. Run each suite from the repository root as shown.

```sh
(cd HIVE-042-donghua && python -m unittest -v)
(cd HIVE-043-team-room && python -m unittest -v)
```

For another package, use that package's own requirements and tests. Record the command, working directory, revision, environment, pass/fail/skip totals and any untested requirement. Mark a generated mock, screenshot or local dry run with its actual scope.

## Keep the work and payment records distinct

A working candidate requires reproducible local evidence. A submission requires the external platform's acknowledgment or submission ID. Acceptance requires the reviewer's decision, and cleared payment requires its own receipt with amount and currency. A directory name, commit, passing test, invoice or quoted reward alone cannot move an item to those later states.

Keep private messages, account identifiers, unredacted receipts and ledger details outside the source tree. A repository change does not authorize contacting a marketplace, submitting on the owner's behalf, promising payment, or editing a private ledger. Leave a handoff with the package path, commit, checks run and the next missing piece of evidence.

## ESCAPE handoff

Apply ESCAPE Genesis Gateway V11.1 and ESCAPE Genesis Harmonic Engine to the checks below. Pin the package revision and replay its advertised input in a clean working directory. For a format change, include one successful sample and one rejected sample with the expected diagnostic. Name the remaining acceptance item and distinguish what can be demonstrated from the repository from what requires a marketplace receipt.
