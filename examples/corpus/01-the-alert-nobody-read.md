---
author: self
author_evidence: synthetic sample authored for this example
date: 2026-01-14
---

# The alert nobody read, and the outage it predicted

At 04:12 the disk-usage alert fired for the third night running. Nobody read it. By breakfast the ingest queue had stopped accepting writes, and the support channel was filling up with customers asking why their exports were empty.

The alert was not wrong. It had been right for three nights. The problem was that it arrived in a channel where forty other alerts arrived every day, most of them harmless, none of them ranked.

We could have raised the threshold. We could have muted the channel and checked it on a schedule. We could have asked someone to own it. What we actually did was none of these; the alert kept firing, and we kept scrolling past it.

An alert that nobody reads is not a warning system. It is a receipt. It proves, after the fact, that the information was available and that no one acted on it, which is worse than having no alert at all — an absent signal at least invites a postmortem question. A present, ignored one invites blame.

So we cut the channel down. Every alert now has to answer one question before it ships: what should the person reading this do in the next ten minutes? If there is no answer, it becomes a dashboard row instead. Forty alerts became six.

Six alerts get read.
