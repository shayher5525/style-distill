---
author: self
author_evidence: synthetic sample authored for this example
date: 2026-03-21
---

# The runbook that aged, and the incident that found it

The failover runbook was written in March and used in November. In between, the database moved to a managed service, the network policy changed twice, and the person who wrote the runbook moved teams. None of that was recorded anywhere near the document.

On the night it was needed, step four told the on-call engineer to restart a process that no longer existed. She improvised, correctly, and the service came back in nineteen minutes. The runbook did not help; it cost time.

Documentation does not decay evenly. Conceptual sections age slowly, because the reasons a system works the way it does change less often than the commands. Procedural sections age fast, because every command is a claim about the current state of the world, and the world moves.

We could have scheduled quarterly reviews. We could have assigned owners. We could have added a freshness banner. Reviews slip, owners move teams, and banners get ignored — we know this, because we tried all three last year.

What worked was smaller. Every runbook step that names a command now names the system it assumes, and any change to that system fails the runbook's own test in CI. A stale step breaks the build before it breaks an incident.

The runbook is shorter now. It is also true.
