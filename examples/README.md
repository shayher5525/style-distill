# Examples

`corpus/` holds four short synthetic samples written in a single invented voice, with
consistent, findable patterns built in. They exist so the tool can be demonstrated without
publishing anyone's real writing.

`worked-example.md` runs the full workflow over that corpus. Every number in it is real
output from `scripts/style_stats.py`; nothing was written by hand to look convincing.

To reproduce:

```bash
cd examples
python3 ../scripts/style_stats.py corpus --compare
python3 ../scripts/style_stats.py corpus --top 8
```

The worked example also shows a rule being **rejected** by the transfer test, which is the
part most easily skipped and the part that does the most work.
