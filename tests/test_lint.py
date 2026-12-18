import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from chrisnizer_lint import (lint, apply_mechanical, compare_facts, compare_style,  # noqa: E402
                             load_terms)


def cats(text, **kw):
    return {f.category for f in lint(text, **kw)}


def test_em_dash_flagged():
    assert "em_dash" in cats("The plan, announced today — was blocked.")


def test_filler_and_boosterism():
    c = cats("This is genuinely a groundbreaking, seamless tool.")
    assert "filler" in c and "boosterism" in c


def test_plural_first_person_flagged_and_academic_exempt():
    assert "plural_first_person" in cats("We built our system.")
    assert "plural_first_person" not in cats("We built our system.", academic=True)


def test_negative_parallelism():
    assert "negative_parallelism" in cats("It is not just fast but reliable.")


def test_passive_voice():
    assert "passive_voice" in cats("The results are shown to the user.")


def test_long_sentence():
    long = "I met with the team last week to learn about the board and " \
           "discuss running some demos and a possible collaboration and the " \
           "budget and the timeline and the next steps and who owns what part."
    assert "long_sentence" in cats(long)


def test_title_case_heading_and_label_bullet():
    c = cats("## Key Features And Benefits\n\n- **Speed:** it is fast.\n")
    assert "title_case_heading" in c and "label_bullet" in c


def test_mechanical_fix_normalises_quotes():
    fixed, n = apply_mechanical("He said “hi” and left…")
    assert '"hi"' in fixed and "..." in fixed and n >= 1


def test_code_and_urls_ignored():
    # "we" inside code and a URL must not be flagged
    assert "plural_first_person" not in cats("`we = 1` and https://we.example.com/our")


def test_humanizer_patterns():
    c = cats("Great question! Let's dive in. I hope this helps, let me know if you want.")
    assert {"sycophancy", "signposting", "collaborative_artifact"} <= c


def test_authority_and_cutoff():
    assert "authority_trope" in cats("At the end of the day, what really matters is speed.")
    assert "cutoff_disclaimer" in cats("As of my last update, the data was limited.")


def test_emoji_flagged_but_math_is_not():
    assert "emoji" in cats("Ship it 🚀 today.")
    assert "emoji" not in cats("The part is 20 mm x 30 mm at 45° within ±0.2 mm.")


def test_clean_text_passes():
    clean = "I am writing to ask for an hour with the board this week. " \
            "I want to run two demos on it. Would Thursday work?"
    assert lint(clean) == []


def test_staccato_run_flagged():
    assert "staccato" in cats("It defers the cost. It exposes neither key. It reports what moved.")
    # two in a row is punch, not a pattern
    assert "staccato" not in cats("It defers the cost. It exposes neither key.")
    # short sentences with varied openings are fine
    assert "staccato" not in cats("It defers the cost. Nothing leaks. I report the delta.")


def test_staccato_matches_shape_not_just_word():
    # different pronoun subjects, same shape
    assert "staccato" in cats("It defers the cost. This exposes no key. That reports the delta.")


def test_fragment_colon_skips_real_sentence_with_pronoun_subject():
    text = "Two things you check by reading, because no regex catches them:\n\n- one\n- two\n"
    assert "fragment_colon" not in cats(text)
    frag = "Three fingerprints, all built from signatures:\n\n- one\n- two\n"
    assert "fragment_colon" in cats(frag)


def test_stilted_turns_flagged():
    for line in ("F shakes the tree, and so does a tap on it.",
                 "Click to step it, and off means off for the ducks.",
                 "What they hear is the garden's business.",
                 "A duck sits or stands about until boredom sets it wandering.",
                 "It shows its mood, as a Chao does.",
                 "A hand appears in place of the cursor."):
        assert "stilted" in cats(line), line


def test_stilted_leaves_plain_prose_alone():
    for line in ("Add --blind to hide who is who until you quit.",
                 "Clicking the tree also shakes fruit down.",
                 "It sits or stands around until it gets bored.",
                 "It shows its mood the way a Chao does."):
        assert "stilted" not in cats(line), line


def test_quoted_examples_not_flagged():
    assert cats('Rewrite "not just X but Y" as one plain clause.') == set()
    assert "negative_parallelism" in cats("It is not just fast but reliable.")


def test_ui_flags_telegraphese_and_mixed_lists():
    assert "telegraphic" in cats("Closing window ends garden and saves state.", ui=True)
    assert "mixed_list" in cats("Its needs are hunger, thirst, sleep, tired and bored.", ui=True)
    assert not {"telegraphic", "mixed_list"} & cats(
        "Closing the window saves the garden. Its needs are hungry, thirsty, sleepy, tired and bored.", ui=True)
    assert "telegraphic" not in cats("Closing window ends garden and saves state.")


def test_decimals_and_et_al_do_not_split_sentences():
    long = ("The brain is the connectome of 2.7 million connections from Dorkenwald et al. "
            "(2024), which I run as spiking neurons on five ducks in a garden, each with its own copy.")
    assert "long_sentence" in cats(long)


# --- checks added 2026-11-03 from edits to a team document -----------------

def test_vague_set_flags_unnamed_sets():
    assert "vague_set" in cats("Two scores have no cohort series.")
    assert "vague_set" in cats("The missing ones include the three that a pilot needs most.")
    assert "vague_set" in cats("The labeler rarely names a habit from what it's given.")
    assert "vague_set" in cats("The rest wait for later.")


def test_vague_set_allows_named_sets_and_counts():
    assert "vague_set" not in cats("Prompt quality and delegation depth have no cohort series.")
    assert "vague_set" not in cats("The three parts (capture, support, dashboard) run on one server.")
    assert "vague_set" not in cats("The four questions are these: tips, check-ins and the dashboard.")
    assert "vague_set" not in cats("3 of 7 tool tips describe other products.")


def test_positional_terms():
    assert "positional" in cats("Views above the person are planned as aggregates.")
    assert "positional" in cats("The labeler can abstain, but later stages hide it.")
    assert "positional" in cats("The table below lists each step.")


def test_positional_allows_amounts():
    assert "positional" not in cats("Scores above 30% pass the check.")
    assert "positional" not in cats("Anything below $5 a month is fine.")


def test_neutral_flags_singular_first_person_only_in_neutral_mode():
    assert "first_person" in cats("I estimate the work at 26 weeks.", neutral=True)
    assert "plural_first_person" in cats("Our estimate is 26 weeks.", neutral=True)
    assert "plural_first_person" in cats("Our estimate is 26 weeks.", neutral=True, academic=True)
    assert "first_person" not in cats("I estimate the work at 26 weeks.")


def test_dramatic_closer():
    assert "dramatic_closer" in cats("Upkeep and hosting are the costs nobody has measured.")
    assert "dramatic_closer" not in cats("Hosting and the test accounts aren't priced yet.")


def test_fragment_shapes():
    assert "fragment" in cats("Labeled 2 of 3 scripted users before the run stopped.")
    assert "fragment" in cats("Counsel review needed before relying on it.")


def test_fragment_allows_full_sentences_and_intro_phrases():
    assert "fragment" not in cats("Labeled data is stored in the turns table.")
    assert "fragment" not in cats("Based on the gold set, the model named 48% of patterns.")
    assert "fragment" not in cats("Built-in checks run every day.")
    assert "fragment" not in cats("Legal counsel hasn't reviewed it, so it can't be relied on yet.")


def test_long_paragraph():
    para = " ".join(["The option sends prompts with names removed and needs a review."] * 12)
    assert "long_paragraph" in cats(para)
    assert "long_paragraph" not in cats("A short paragraph. It has two sentences.")


def test_repeated_opener():
    many = "\n\n".join(f"The following table lists item {i} for the reader." for i in range(6))
    assert "repeated_opener" in cats(many)
    assert "repeated_opener" not in cats("The cat sat on the mat today. The dog ran to the park.")


def test_empty_lead_fires_on_one_use():
    assert "empty_lead" in cats("The following table lists the jobs.")
    assert "empty_lead" in cats("The following table lists each job with its owner.")
    assert "empty_lead" in cats("Below is a summary of the results.")
    assert "empty_lead" not in cats("Each row of the following table is one job.")


def test_hedged_number_fires_on_planning_figures():
    assert "hedged_number" in cats("The fix will take about 3 to 5 weeks.")
    assert "hedged_number" in cats("The build needs roughly twenty people.")
    assert "hedged_number" in cats("It costs around $40 a month.")
    assert "hedged_number" in cats("Accuracy sits at roughly 10 to 20%.")


def test_hedged_number_leaves_rounded_facts_and_sourced_figures():
    assert "hedged_number" not in cats("It waits up to about 12 seconds for embeddings.")
    assert "hedged_number" not in cats("Each call cost about 0.03 cents per turn.")
    assert "hedged_number" not in cats("The pilot measured about 3 weeks of use.")
    assert "hedged_number" not in cats("The fix will take 3 to 5 weeks.")
    assert "hedged_number" not in cats("The talk is about a new tool.")


def test_self_history():
    assert "self_history" in cats("Earlier versions of this page gave a lower cost.")
    assert "self_history" in cats("This report now uses the larger test.")
    assert "self_history" not in cats("The earlier test ran on a smaller model.")


def test_distant_pronoun_only_at_a_paragraph_start():
    assert "distant_pronoun" in cats("The parser reads dates.\n\nIt is slow on long files.")
    assert "distant_pronoun" not in cats("The parser reads dates. It is slow on long files.")
    assert "distant_pronoun" not in cats("This table lists the options.")


def test_orphan_asterisk():
    marked = "## Cost\n\nA call costs 2 cents* today.\n\n| a | b |\n|---|---|\n| x | 3* |\n"
    assert "orphan_asterisk" in cats(marked)
    assert "orphan_asterisk" not in cats(marked + "\nNote: * Test data.\n")
    assert "orphan_asterisk" not in cats(marked + "\n#### Detail\n\n\\* Test data.\n")
    assert "orphan_asterisk" not in cats("## Cost\n\nIt is *very* odd and **bold**.\n\n* one\n* two\n")
    # bold text and list bullets in the section are not a note
    assert "orphan_asterisk" in cats("## Cost\n\nA call costs 2 cents* today.\n\n- **Light use.** Four runs.\n")
    assert "orphan_asterisk" in cats(marked + "\n| **Total** | 5 |\n\n* a bullet\n")


def test_term_drift(tmp_path):
    f = tmp_path / "terms.txt"
    f.write_text("# one name per thing\nworkflow: task, job\n")
    terms = load_terms(str(f))
    assert terms == {"workflow": ["task", "job"]}
    assert "term_drift" in cats("Each task ends when the person stops.", terms=terms)
    assert "term_drift" in cats("Two jobs ran.", terms=terms)
    assert "term_drift" not in cats("Each `task` row holds a workflow.", terms=terms)
    assert "term_drift" not in cats("Each workflow ends when the person stops.", terms=terms)


def test_compare_facts():
    old = "BUG-12 costs 1.75 cents, see [the cost](#cost) and `foo.ts`. It has 13 parts."
    new = "It costs 2.4 cents, see [the cost](#costs). It has 13 parts."
    lost, added = compare_facts(old, new)
    assert [row.split()[1] for row in lost] == ["`foo.ts`", "#cost", "BUG-12", "1.75"]
    assert [row.split()[1] for row in added] == ["#costs", "2.4"]
    assert compare_facts(old, old) == ([], [])
    # a comma after a number is punctuation, and one inside it is part of the number
    assert compare_facts("It has 13, then stops.", "It has 13 then stops.") == ([], [])
    assert compare_facts("It cost $1,200 in all.", "It cost $1,200, in all.") == ([], [])


def test_pseudo_cleft_with_an_action_verb():
    assert "pseudo_cleft" in cats("The sync service is what keeps the app and server in step.")
    assert "pseudo_cleft" not in cats("The sync service keeps the app and server in step.")


def test_stock_frames():
    assert "stock_frame" in cats("This matters for the launch.")
    assert "stock_frame" in cats("The note explains why the queue size matters.")
    assert "stock_frame" in cats("Looking ahead, the team will add a cache.")
    assert "stock_frame" in cats("In short, the cache is cold.")
    assert "stock_frame" not in cats("In short runs the cache stays cold.")
    assert "stock_frame" not in cats("The queue size sets how long a job waits.")


def test_contrast_frames_leave_plain_rather_than_alone():
    assert "negative_parallelism" in cats("The tool reads the file rather than simply guessing.")
    assert "negative_parallelism" in cats("A cache is more than a store, it shapes the design.")
    assert "negative_parallelism" in cats("This doesn't mean the cache is wrong. It means the key is stale.")
    assert "negative_parallelism" not in cats("The tool reads the file rather than the cache.")


def test_weak_vocab_needs_two_in_a_paragraph():
    assert "weak_vocab" not in cats("The cache is a pivotal part.")
    assert "weak_vocab" in cats("The cache is a pivotal part.", all_weak=True)
    assert "weak_vocab" in cats("The cache is an intricate and pivotal part.")
    assert "weak_vocab" not in cats("The cache is intricate.\n\nThe queue is pivotal.")
    assert "ai_vocab" in cats("The report will delve into it.")
    assert "ai_vocab" in cats("The cache is a crucial part.")  # inflated: house style


def test_compare_style_marks_drift_toward_model_prose():
    old = ("I don't think it's ready. The cache that we built is slow, and it fails when "
           "the load is high. So we wait.")
    new = ("The cache demonstrates insufficient readiness, exhibits considerable latency, "
           "and fails under substantial load, so deployment remains postponed.")
    notes = {name: note for name, _, _, note in compare_style(old, new)}
    assert notes["letters per word"] and notes["function words, share"]
    assert notes["contractions per 1,000 words"] and notes["commas per sentence"]
    assert not any(note for *_, note in compare_style(old, old))
    # list bullets are not dashes
    bullets = "The list has two items.\n\n- the first item\n- the second item\n"
    assert not any(note for *_, note in compare_style("The list has two items.", bullets)
                   if "dash" in note)



def test_word_forms_are_flagged():
    for text in ("The cache is a game-changer.", "The cache is a game changer.",
                 "The cache is a game-changing idea.", "The team is leveraging the cache.",
                 "The team leverages the cache.", "The job elevates quality.",
                 "The cache will revolutionize billing."):
        assert "boosterism" in cats(text), text
    for text in ("The report delves into billing.", "The report is delving into billing.",
                 "The lead fosters trust.", "The lead is fostering trust.",
                 "The outage underscores the risk.", "The outage underscored the risk.",
                 "The report surfaced a bug."):
        assert "ai_vocab" in cats(text), text
    assert "weak_vocab" in cats("The page showcases an intricate design.")
    assert "hedge" in cats("It's important to note that the cache expires.")
    # the noun is ordinary technical English
    assert "ai_vocab" not in cats("Use underscores in file names.")
    assert "ai_vocab" not in cats("The check covers vitals and fosterage.")


def test_word_finding_names_the_matched_form():
    hit = next(f for f in lint("The report delves into billing.") if f.category == "ai_vocab")
    assert hit.text.startswith("'delves' in:")


def test_curly_apostrophe_matches_like_a_straight_one():
    assert "ai_vocab" in cats("It’s worth noting that the cache expires.")
    assert "signposting" in cats("Let’s explore the cache.")


def test_empty_openers_setups_and_endings():
    for text in ("When it comes to billing, teams differ.",
                 "In today's fast-paced world, teams need tools.",
                 "Gone are the days of paper invoices.",
                 "The team added a cache. The result? Fewer errors.",
                 "The cache is cold. Here's why: the key expired.",
                 "The cache failed twice. Let that sink in.",
                 "In conclusion, the cache expired.",
                 "The possibilities are endless."):
        assert "stock_frame" in cats(text), text
    for text in ("When it comes to a stop, the robot waits.",
                 "The robot beeps when it comes to the dock.",
                 "The build uses today's date.",
                 "What was the result? The log has it.",
                 "The log shows here's why the job failed.",
                 "The judge erred in conclusion 4."):
        assert "stock_frame" not in cats(text), text


def test_optional_essential_and_no_no_just():
    assert "negative_parallelism" in cats("Testing isn't optional. It's essential.")
    assert "negative_parallelism" in cats("No setup. No fees. Just invoices.")
    assert "negative_parallelism" not in cats("The flag is not optional. It is read at startup.")
    assert "negative_parallelism" not in cats("No tests ran. No files changed.")


# --tells: a score for how much a draft reads like AI text, apart from the style rules.
import json  # noqa: E402
import io  # noqa: E402

import chrisnizer_lint  # noqa: E402

TELL_CATS = {"ai_vocab", "weak_vocab", "boosterism", "stock_frame", "negative_parallelism",
             "signposting", "authority_trope", "conversational_opener", "collaborative_artifact",
             "sycophancy", "cutoff_disclaimer", "dramatic_closer", "pseudo_cleft"}


def run_main(args, capsys):
    code = chrisnizer_lint.main(args)
    return code, capsys.readouterr().out


def test_tells_keeps_only_tell_categories_and_lone_weak(tmp_path, capsys):
    f = tmp_path / "d.md"
    f.write_text("We genuinely built a tapestry \u2014 the report delves into billing.\n\n"
                 "My plan is fine. It helps not only billing. Nobody has checked it.\n")
    code, out = run_main(["--tells", "--json", str(f)], capsys)
    got = json.loads(out)[str(f)]
    found = {x["category"] for x in got["findings"]}
    assert found == {"ai_vocab", "weak_vocab", "negative_parallelism", "dramatic_closer"}
    assert found <= TELL_CATS
    assert got["tells"] == len(got["findings"]) == 4
    assert code == 1
    # mode flags change nothing under --tells
    terms = tmp_path / "terms.txt"
    terms.write_text("invoice: billing\n")  # 'billing' is on line 1, so term_drift fires without the filter
    for extra in (["--ui"], ["--neutral"], ["--academic"], ["--all"], ["--terms", str(terms)],
                  ["--ui", "--neutral", "--all"]):
        _, out2 = run_main(["--tells", "--json", *extra, str(f)], capsys)
        assert json.loads(out2) == json.loads(out), extra


def test_tells_word_count_follows_the_lines_lint_scans(tmp_path, capsys):
    text = ("# Tells sample\n"                                   # 3: '#', 'Tells', 'sample'
            "\n"
            'The team delves into "the tapestry of it" today.\n'  # 5: quoted text masked
            "Run `delves now` please.\n"                          # 2: inline code masked
            "```\n"
            "one two three four delves\n"                         # fenced: skipped
            "```\n"
            "| col | delves |\n"                                  # table row: skipped
            "- list item here\n")                                 # 4: '-', 'list', 'item', 'here'
    f = tmp_path / "d.md"
    f.write_text(text)
    _, out = run_main(["--tells", "--json", str(f)], capsys)
    got = json.loads(out)[str(f)]
    assert got["words"] == 14
    assert got["tells"] == 1
    assert got["per_1000_words"] == 1000 / 14
    assert got["reliable"] is False


def test_tells_text_score_line_and_reliability(tmp_path, capsys):
    short = tmp_path / "short.md"
    short.write_text("The report delves into billing.\n")
    long = tmp_path / "long.md"
    long.write_text("The cat sat on the mat. " * 50 + "\n")  # 300 words, no tells
    empty = tmp_path / "empty.md"
    empty.write_text("")
    code, out = run_main(["--tells", str(short), str(long), str(empty)], capsys)
    assert code == 1
    lines = out.splitlines()
    score = [ln for ln in lines if "per 1,000 words" in ln]
    assert len(score) == 3
    assert "tells 1, words 5," in score[0] and "200.0 per 1,000 words" in score[0]
    assert "unreliable" in score[0]
    assert "tells 0, words 300," in score[1] and "unreliable" not in score[1]
    assert "tells 0, words 0," in score[2] and "0.0 per 1,000 words" in score[2]
    assert not any(w in out for w in (" AI ", " human"))
    code, _ = run_main(["--tells", str(long)], capsys)
    assert code == 0
    for n, reliable in ((199, False), (200, True)):
        f = tmp_path / f"w{n}.md"
        f.write_text("word " * n + "\n")
        _, out = run_main(["--tells", "--json", str(f)], capsys)
        assert json.loads(out)[str(f)]["reliable"] is reliable, n


def test_tells_json_empty_file_and_unchanged_json_without_tells(tmp_path, capsys):
    empty = tmp_path / "empty.md"
    empty.write_text("")
    code, out = run_main(["--tells", "--json", str(empty)], capsys)
    assert json.loads(out) == {str(empty): {"findings": [], "tells": 0, "words": 0,
                                            "per_1000_words": 0.0, "reliable": False}}
    assert code == 0
    _, out = run_main(["--json", str(empty)], capsys)
    assert json.loads(out) == {str(empty): []}


def test_tells_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("Great question! The plan is ready.\n"))
    code, out = run_main(["--tells", "--json", "-"], capsys)
    got = json.loads(out)["-"]
    assert [x["category"] for x in got["findings"]] == ["sycophancy"]
    assert got["words"] == 6 and code == 1


def test_tells_fix_applies_mechanical_fixes_first(tmp_path, capsys):
    f = tmp_path / "d.md"
    f.write_text("It\u2019s worth noting the cache.\n")
    run_main(["--tells", "--fix", str(f)], capsys)
    assert f.read_text() == "It's worth noting the cache.\n"


def test_amidst_is_an_ai_tell_and_amid_stays_stilted():
    hits = [x for x in lint("The team shipped amidst the outage.") if x.category in ("ai_vocab", "stilted")]
    assert [x.category for x in hits] == ["ai_vocab"]
    assert hits[0].text.startswith("'amidst' in:")
    assert cats("The team shipped amid the outage.") >= {"stilted"}
    assert "ai_vocab" not in cats("The team shipped amid the outage.")
