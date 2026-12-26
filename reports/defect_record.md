# Defect record: conflicting verified facts could overwrite truth context

**ID:** DEF-WM-001  
**Status:** Fixed; regression covered  
**Fixture:** two independently sourced `VERIFIED` entries with the same `subject=order_status`, but values `in_transit` and `delivered`.

## Reproduction

Before the improvement, a naïve key/value dictionary accepted both records (or replaced an existing record when the key matched). The resulting memory could retain contradictory state without an explicit conflict outcome.

## Expected

Reject the second conflicting verified fact before mutation; preserve the first item; expose a typed `ContradictionError` for the caller to resolve.

## Actual after fix

`WorkingMemory.put()` scans existing verified facts for the same subject and rejects a different value. The regression test asserts the first verified fact remains active and unchanged.

## Operational consequence

The module does not guess which source is correct. It stops accepting the conflicting fact. An authorized upstream process or human must adjudicate the conflict outside working memory.
