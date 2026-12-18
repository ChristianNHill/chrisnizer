# chrisnizer

If you want to sound more human, or really, more like me, this skill does that. It
is a Claude Code skill with a writing linter tuned to my voice. The linter flags
AI-writing tells and drift from my house rules, and it fixes the mechanical parts.
I apply the judgment calls, or an agent running the skill does.

## Install

```sh
git clone https://github.com/ChristianNHill/chrisnizer.git
ln -sfn "$(pwd)/chrisnizer" ~/.claude/skills/chrisnizer
```

## Use it

In Claude Code, run `/chrisnizer` on a draft. Or run the linter directly:

```sh
python3 scripts/chrisnizer_lint.py draft.md          # report
python3 scripts/chrisnizer_lint.py --fix draft.md    # apply mechanical fixes
python3 scripts/chrisnizer_lint.py --academic draft.md   # allow we/our for papers
python3 scripts/chrisnizer_lint.py --ui README.md    # also flag clipped text
python3 scripts/chrisnizer_lint.py --neutral doc.md   # team doc: no I/my/we/our
python3 scripts/chrisnizer_lint.py --all draft.md    # also show lone weak findings
python3 scripts/chrisnizer_lint.py --terms terms.txt doc.md   # one name for one thing
python3 scripts/chrisnizer_lint.py --facts old.md new.md      # what a rewrite lost
python3 scripts/chrisnizer_lint.py --drift old.md new.md      # how a rewrite moved the style
python3 scripts/chrisnizer_lint.py --tells draft.md  # AI tells only, with a score
cat draft.md | python3 scripts/chrisnizer_lint.py -  # from stdin
```

The linter uses the Python standard library only, with no install and no API keys.
It skips code blocks, inline code, URLs and text in double quotes.

## What is in the repo

- `SKILL.md`: the workflow the skill follows, and what each finding means.
- `VOICE.md`: the house rules.
- `EXAMPLES.md`: before-and-after rewrites.
- `STYLE-BRIEF.md`: a one-page brief template for long documents.
- `scripts/chrisnizer_lint.py`: the linter. Its word lists are at the top of the file.
- `tests/`: run them with `pytest tests/`.
