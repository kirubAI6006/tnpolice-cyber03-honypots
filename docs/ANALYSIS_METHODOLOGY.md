# Correlation & Profiling Methodology

## Indicator classes
`OBSERVED` directly seen in message/page · `CLAIMED` stated by counterparty, unverified · `INFERRED` AI deduction. Raw and normalised values stored separately.

## Normalisation
Per-type: phone (E.164), email (lowercase), UPI (lowercase handle@psp), URL/domain (punycode, strip tracking), wallet (chain-specific checksum), handle (platform-scoped).

## Match types
| Type | Method | Display |
|---|---|---|
| EXACT | Normalised equality after type validation | Strong indicator match |
| FUZZY | Edit distance ≤2 / homoglyph, per-type threshold | WEAK similarity |
| SEMANTIC | pgvector cosine (start 0.85, configurable) | Narrative similarity (Should-have) |

Thresholds tuned on a labelled dataset; **never one fuzzy threshold across types**.

## Candidate link record
Indicator A/B · source messages · platform + conversation refs · match type · score · explanation · PENDING/ACCEPTED/REJECTED · reviewer · timestamp · note. Rejections retained for audit.

**Shared indicator ≠ same person.** No auto-merge; no `SAME_PERSON` edge.

## MO analysis
Categories: investment/trading · recruitment · task · e-commerce · customer-care impersonation · loan · financial-service. Detect repeated narratives, unusual payment requests, changed claims. Each suggestion links to source messages, marked AI suggestion pending verification.

## Profile
Identifiers + aliases · contact/financial indicators · associated sites/accounts · claimed location · suspected fraud type/MO · findings · contradictions · unresolved questions · cross-platform matches + status · evidence ref per claim · verification status + version. Banner: investigative intelligence, not conclusive identity.

## Contradictions
Recorded neutrally with both source messages; may trigger a clarifying question (max one per turn); never accusatory.
