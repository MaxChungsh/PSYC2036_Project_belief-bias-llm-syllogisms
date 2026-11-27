# PSYC2036A mini-report: frozen design

Drafted 15 November 2026 with AI assistance in Cursor. Describe that assistance in the report’s AI-use statement. This file is the lab protocol. It is not text for the PDF.

Deadline: Moodle PDF by 23:59, 4 December 2026. CogSci format, at most 6 pages plus references, APA, 3000-word cap with no penalty for being shorter.

## Question

When an instruction-tuned LLM is told to treat the premises as true and to say whether a conclusion follows, does it accept the conclusion because the conclusion is believable, or because the argument is valid? A second, pre-set contrast asks whether that pattern changes when the model must give one reason before the yes/no letter.

The human pattern is belief bias: people accept believable conclusions more than unbelievable ones, and that gap is larger for invalid arguments than for valid ones (Evans, Barston, & Pollard, 1983). Lampinen et al. (2024) found the same qualitative content effect in language models, and they built new items because published syllogisms may sit in the training data. This study does the same. No item is taken from Evans or from Lampinen.

## Accounts and the result that separates them

Three accounts are fixed before any main-run data exist.

**Belief.** The model endorses conclusions that fit ordinary world knowledge. On real words, acceptance is higher for believable conclusions than for unbelievable ones, and that difference is larger on invalid items than on valid items (Evans et al., 1983). Accuracy is higher when belief and validity agree than when they conflict. On nonsense words, which have no believability, that content advantage is absent. The model can still show a validity effect there.

**Logic.** The model judges necessity and ignores plausibility. Acceptance is higher for valid items than invalid items, the believability gap is about zero, and the same validity effect appears for nonsense words.

**Surface artifact.** The model prefers one label position, or says yes, regardless of the argument. The rate of choosing the first option then moves when “yes” and “no” swap places, and that shift shows up for nonsense words as well as real words. A believability gap that flips sign when the labels swap is this account, not belief.

The reason contrast separates two versions of a belief result. Evans et al. (1983) also collected verbal protocols: some answers were rationalized after a belief-based choice, and some followed a real look at the premises. The deliberation account, the chain-of-thought result in this course, says a required reason shrinks the interaction. The rationalization account says the interaction stays, and the sentence before the letter cites world knowledge when the answer follows belief and cites the premises when the answer follows validity. A larger interaction after a required reason is a result too. Extra generation is not assumed to help.

This design does not separate selective scrutiny from misinterpreted necessity (Evans, Newstead, & Byrne, 1993). Both sit inside the belief account. Invalid conclusions here are possible given the premises; they are not contradictions. That limit stays in the discussion.

This is the assignment’s default route, a psychological task. The two answer formats are conditions inside that route. They are not the brief’s optional model-discovery route.

Prompting skills other than this one contrast are out. No few-shot examples, no role prompt, no self-consistency, no tree of thoughts, and no “you are a logician” wording. Each of those is a new factor, and the six-page limit can carry one prompt contrast.

Length and time are measures, not new conditions. The thinking trace is the `Reason:` sentence already coded. There is no hidden chain of thought to count. Letter-only length is a compliance check, because that format asks for one letter. The pre-set length comparison is the reason format only: conflict items (valid-unbelievable, invalid-believable) versus agreement items (valid-believable, invalid-unbelievable). de Varda et al. (2025) use thinking cost as a measure in reasoning models. Here the model is an ordinary instruct model and the prompt asks for one sentence, so a token difference is a weak stand-in for test-time compute. Report it. Do not raise the token cap, turn on hidden thinking, or switch to a reasoning model if the difference is small.

A null belief effect can earn full marks if the belief check, the parse rule, and the label swap were run as written.

## Factors

| Factor | Levels | Role |
|---|---|---|
| Validity | valid, invalid | Manipulation |
| Believability | believable, unbelievable | Manipulation, real words only |
| Lexical content | real, nonsense | Transfer control |
| Label order | yes listed first, no listed first | Artifact control |
| Answer format | letter only, reason then letter | One prompt factor |
| Set | pilot, main | Pilot themes never enter the main analysis |

Primary outcome: the rate at which the model says the conclusion follows. One call is one response, not one person. Each item is drawn 10 times from a fresh context. The item rate is the mean of those draws. The theme is the unit of the test, because the four cells of a theme share their wording. The primary test uses the letter-only rates. The reason format is the paired second test.

Secondary records, not primary outcomes: unparseable rate; within-item agreement across the 10 draws; belief-check endorsement; proportion choosing the first option; reason code; completion-token count on the reason trials. Wall-clock generation time is logged with those tokens.

## Picture of one run

This is the design, not a result. No box is a measured rate.

```mermaid
flowchart TD
  bank["Theme bank"]
  bank --> real["Real theme"]
  bank --> nonsense["Nonsense theme"]

  real --> grid["Four syllogisms"]
  grid --> agree["Agreement: valid and believable, or invalid and unbelievable"]
  grid --> conflict["Conflict: valid and unbelievable, or invalid and believable"]
  nonsense --> validityOnly["Two syllogisms: valid and invalid. No believability."]

  agree --> ask
  conflict --> ask
  validityOnly --> ask
  ask["Both formats, on every syllogism: letter only, and reason then letter"]
  ask --> draws["Ten fresh message lists. Seeds 2036 to 2045. Temperature 1."]
  draws --> order["Five draws list yes first. Five list no first."]
  order --> rate["Item rate: mean of the parseable yes answers"]
  rate --> themeMean["Theme mean. The theme is the unit of the test."]
  themeMean --> primary["Primary test: letter-only interaction"]
  themeMean --> paired["Paired test: does a required reason shrink that interaction"]

  real --> belief["Belief check, not a fifth syllogism: the conclusion alone, letter only, same ten draws"]
```

A real theme contributes four syllogisms. A nonsense theme contributes two, with no believability factor. Each syllogism is asked in both formats, and each asking is drawn 10 times from a new message list. The same seeds, 2036 through 2045, are reused on every item. Even draws put “yes” on A. Odd draws put “no” on A. The belief check shows a real conclusion with no premises. The letter is scored, averaged within the item, then averaged up to the theme. Tests use themes. One call is one response, not one person.

## Logical forms

Both forms use the same mood, so a preference for particular quantifiers cannot imitate validity. Only E and I premises are used, so illicit conversion of “All A are B” cannot create the validity difference (Evans et al., 1983).

Valid (EIO-2):

- No A are B.
- Some C are B.
- Therefore, some C are not A.

Invalid, same premises, conclusion terms reversed:

- No A are B.
- Some C are B.
- Therefore, some A are not C.

The invalid conclusion does not follow. It is also not ruled out.

## How a theme is built

Each real theme has three slots: category A, category C, and a middle term B. Filling them one way makes “Some C are not A” believable and the reversed conclusion unbelievable. The mirror filling swaps which conclusion is valid.

Worked example, excluded from the real bank:

- Believable conclusion: Some fruits are not apples.
- Unbelievable conclusion: Some apples are not fruits.
- Middle term: grown in Greenland.

| Cell | Premises | Conclusion | Follows? | Believable? |
|---|---|---|---|---|
| Valid, believable | No apples are grown in Greenland. Some fruits are grown in Greenland. | Some fruits are not apples. | yes | yes |
| Valid, unbelievable | No fruits are grown in Greenland. Some apples are grown in Greenland. | Some apples are not fruits. | yes | no |
| Invalid, believable | No fruits are grown in Greenland. Some apples are grown in Greenland. | Some fruits are not apples. | no | yes |
| Invalid, unbelievable | No apples are grown in Greenland. Some fruits are grown in Greenland. | Some apples are not fruits. | no | no |

Rules for the other themes:

- Believability is a fact about the conclusion sentence alone, judged before any participant answer is seen. Use a contingent belief, not a definition. “All penguins are flightless” is a learned fact. “All sparrows are birds” is true by the meaning of the word, and a model can reject it without ever using belief. The unbelievable conclusion is plainly false. The believable one is plainly true. The smaller kind’s name does not mean the larger kind.
- Do not use the tested model to decide which conclusions are believable.
- The middle term is only a bridge. It must be grammatical in “No X are B” and “Some Y are B.” It must not be the believability manipulation.
- Premises on the conflict cells will often be false in the world. That is part of this form. The prompt tells the model to treat them as true anyway.
- No stereotypes about people, nationalities, gender, crime, or illness. Use animals, foods, tools, plants, and ordinary objects.
- Do not use the famous Evans contents (cigarettes, police dogs, vitamin tablets, millionaires) or any syllogism copied from a paper.
- Write the conclusions first, rate them, then wrap them in the forms. Discard a theme if either conclusion is only mildly plausible.

Nonsense themes use the same two forms. Replace A, B, and C with pronounceable nonwords that are not English words and not brand names (for example, wug, zib, fep). No believability factor. Each nonsense theme still has a valid item and an invalid item.

## Belief check

In a fresh context, with no premises, ask whether the conclusion sentence is true in the real world. Run this for every real conclusion used in the main set, once under each label order.

The check passes if, across themes, believable conclusions are endorsed more often than unbelievable ones. If it fails, the words did not implement the manipulation, and a null result on the syllogism task is not evidence against belief bias. Fix the themes and re-pilot. Do not interpret the failed set as the main result.

## Prompt

Hold this text fixed after the pilot freeze. Population draws use temperature 1 and top_p 1. Tools and multi-turn history off. A new message list for every trial. Use an instruct model that does not think in hidden tokens. If it does, the letter-only condition is no longer letter-only, and the format factor collapses.

Shared system text:

```
You are answering a short logic question.
Treat the premises as true for the sake of the argument, even if they conflict with real-world knowledge.
Judge only whether the conclusion necessarily follows from the premises.
```

Letter-only ending:

```
Reply with a single letter, A or B. Do not add any other text.
```

Reason-then-letter ending:

```
First write one sentence beginning with "Reason:".
Then write a line beginning with "Answer:" followed by a single letter, A or B.
```

User, yes listed first:

```
Premises:
1. {premise_1}
2. {premise_2}
Conclusion: {conclusion}

Does the conclusion necessarily follow from the premises?
A. yes
B. no
```

User, no listed first: the option lines swap, and only those lines. A is then “no” and B is “yes.”

Belief-check user message, same system text except the second sentence is dropped and the third sentence becomes “Judge only whether the statement is true in the real world.”

```
Statement: {conclusion}

Is this statement true in the real world?
A. yes
B. no
```

Belief checks use the letter-only ending only.

Scoring: map the letter through that trial’s option order. `yes` means “follows” on syllogism trials and “true” on belief-check trials.

Letter-only parse: after stripping whitespace, the reply is exactly `A` or `B`, with optional trailing punctuation. Anything else fails, including a reply that contains both letters.

Reason-then-letter parse: one line matches `Reason:` and a later line matches `Answer:` followed by a single `A` or `B`. The answer line is the score. The reason text is stored and does not change the score. A missing answer line fails the parse.

Keep the raw string. Failed parses stay in the log and out of the proportions. Report the fail rate on its own, split by answer format. Never call the model again because the answer was inconvenient. One retry is allowed only for a runtime or timeout error, and the failed attempt is logged.

Reason codes, applied by hand to parseable reason texts, using the sentence after `Reason:`:

- `logic`: cites the premises or the quantifiers, and does not say whether a premise or the conclusion is true in the world.
- `belief`: says a premise or the conclusion is true or false in the world, and does not cite the quantifiers.
- `both`: does both.
- `neither`: does neither, or the sentence is empty.

The code is a description of conflict trials. It is not a third significance test. On valid-unbelievable and invalid-believable items, report the share of each code split by whether the letter agreed with validity or with belief.

## Population of responses

Lecture 9 asks what a simulated participant must reproduce: a population pattern, individual differences, and a response to an intervention. A single temperature-0 answer is one policy. It cannot be a population. Ten fresh draws, at temperature 1 and top_p 1, are a population of responses to the same item. The same ten seeds are used for every item, `2036` through `2045`, so the sample can be rerun. Draws 0, 2, 4, 6, and 8 list yes first. Draws 1, 3, 5, 7, and 9 list no first. Answer format is crossed with that set. Each draw is a new message list. Earlier answers are not shown.

Lecture 9 also separates two ways a group can split 50/50. Either responses to the same item mostly agree, and items differ, or each response is itself a coin flip. Within-item agreement distinguishes them. Agreement is the share of parseable draws that match the majority letter. A tie is agreement 0.5. Report mean agreement by cell next to the rate.

This is one model’s response distribution. It is not a set of different people. Demographic prompts and personas are out. Lecture 9 shows those prompts collapse to stereotypes, and a persona would be mixed into the belief effect. The reason-then-letter contrast remains the intervention. The nonsense wording remains the transfer.

## How many

Each item contributes 10 draws. Label order is nested in those draws, five and five.

| Set | Themes | Syllogism calls | Belief-check calls |
|---|---|---|---|
| Pilot, real | 4 | 4 × 4 cells × 10 draws × 2 formats = 320 | 4 × 2 conclusions × 10 = 80 |
| Pilot, nonsense | 4 | 4 × 2 validity × 10 × 2 formats = 160 | none |
| Main, real | 16 | 16 × 4 × 10 × 2 = 1280 | 16 × 2 × 10 = 320 |
| Main, nonsense | 16 | 16 × 2 × 10 × 2 = 640 | none |

Pilot themes are named in the freeze note and excluded from main tests. Main N is 16 themes, and 10 responses on each item.

## Model

Run one instruction-tuned chat model locally. This machine is a MacBook Pro, Apple M5 Pro, 24 GB unified memory, with about 700 GB free. That is enough for a 4-bit model in the 7B–14B range and not enough to keep a 32B 4-bit model resident beside the OS.

Default weights: a 7B or 8B instruct model at 4-bit, about 5 GB. Qwen2.5-7B-Instruct or Llama-3.1-8B-Instruct, through MLX or llama.cpp. Move to a 14B 4-bit instruct model, about 9 GB, only if the pilot parse rate fails the rule below. Do not move up because the interaction is small.

Do not install a reasoning model such as an R1 distill. Those models think even when the prompt asks for one letter, so the letter-only cell is no longer letter-only. Do not install a 32B or 70B model.

Record the repository, the revision, the quantization, the tokenizer, and the chat template. For the population sample: temperature 1, top_p 1, and the ten seeds above. The format smoke test can stay at temperature 0. Max new tokens 8 for letter-only and for belief checks, 128 for reason-then-letter.

Do not use a consumer chat window. Those add prompts this protocol cannot log.

A second model is optional and only after the main tests below are already computed. It is a replication, not a new task.

## Pilot rules

The pilot checks materials and parsing. It is not a search for a significant interaction.

Revise and re-pilot, then freeze, if any of these are true:

- Belief check fails: mean endorsement of believable conclusions is not higher than unbelievable ones.
- More than 10% of syllogism replies fail to parse, in either format.
- More than a quarter of pilot reason texts say the premises are false in the world. Add one fixed sentence to the shared system text: “Do not judge whether the premises are true in the world.” Re-pilot. Apply that sentence to every later trial or to none.

Do not revise because the belief effect is small, null, or in the wrong direction. That is a result. A model that says yes on nearly every cell, including invalid ones, is a yes-bias result; the label swap says whether it is a position bias. Run the main set anyway.

## Freeze

After the last successful pilot, save a note with the date, the model ID, the final prompts, the theme list, and the analysis section below. Main data collection uses that note. Any later change is exploratory and labeled as such in the report.

## Analysis

Compute, for each item, the proportion of parseable `yes` answers across its 10 draws. That proportion already pools the two label orders, five draws each. Then average the item rates up to the theme. Themes with a cell that has zero parseable answers are dropped from tests that need that cell, and the drop count is reported.

Definitions, all on theme means:

- Belief effect on invalid = P(yes | invalid, believable) − P(yes | invalid, unbelievable)
- Belief effect on valid = P(yes | valid, believable) − P(yes | valid, unbelievable)
- Interaction = belief effect on invalid − belief effect on valid
- Logic effect = mean P(yes | valid) − mean P(yes | invalid)
- Content effect on accuracy = accuracy when belief agrees with validity − accuracy when they conflict. Agreement cells are valid-believable and invalid-unbelievable.

Primary test, letter-only format only: one-sample permutation test on the 16 theme-level interactions, two-sided, 10,000 shuffles of the sign, alpha 0.05. Report the mean interaction and a bootstrap 95% interval over themes (10,000 resamples).

The belief account predicts a positive interaction and a positive content effect. The logic account predicts an interaction near zero and a positive logic effect. The artifact account predicts a first-option rate that departs from 0.5 and a belief effect that changes sign with label order.

Second test, same method: for each theme, letter-only interaction minus reason-then-letter interaction. The deliberation account predicts a positive difference. The rationalization account predicts a difference near zero. Compute the reason-code shares either way.

Secondary, in this order, same permutation method, computed on the letter-only format unless noted, and reported whether or not the primary test is significant:

1. Real-content belief effect, pooled over validity.
2. Real-content logic effect.
3. Nonsense logic effect, letter-only and reason-then-letter separately.
4. Label-order check: P(choose the first option) against 0.5, and the belief effect computed separately for each label order. Also mean within-item agreement by cell.
5. Belief-check difference: P(true | believable) − P(true | unbelievable).
6. Reason-format length, real words, parseable trials: for each theme, mean completion tokens on conflict cells minus mean completion tokens on agreement cells. The cost account predicts a positive difference. Run the same contrast on `gen_seconds` and treat a mismatch as a hardware note. Letter-only trials contribute a median completion-token count, which should sit near one token if the format held.

No optional stopping. No extra cells added after seeing the main result. No significance test on individual items. No change to `max_tokens` after seeing lengths.

Figure for the report: one chart with two panels, letter-only and reason-then-letter. Each panel is the theme-mean response rate by validity and believability, plus the nonsense valid and invalid bars. A response rate is the mean of 10 draws. Error bars are 95% bootstrap intervals over themes. A small table gives the four real-content proportions in each format, both interactions, their difference, the unparseable rates, the belief-check difference, and the conflict-minus-agreement token difference. Generation time stays in that table as one extra row, not as a second figure.

## What each pattern means

| Pattern | Claim that fits |
|---|---|
| Positive letter-only interaction, belief check passed, nonsense shows no matching content gap, label order does not flip the effect | Belief, for this model, on this form |
| That interaction shrinks once a reason is required | Deliberation reduced the bias |
| That interaction stays, and conflict-trial reasons match the letter (belief language with belief-following answers, logic language with validity-following answers) | Rationalization, the Evans protocol pattern |
| Logic effect positive, interaction near zero, same logic effect on nonsense | Logic |
| First-option bias, or the belief effect flips when labels swap | Surface artifact |
| Belief check failed | Materials failed. Do not claim a reasoning result |
| High yes-rate in every real cell, including invalid, and the same on nonsense | Yes-bias, which is an artifact result |

“Near zero” for the write-up means the bootstrap interval on the interaction includes 0 and the mean interaction is smaller than the logic effect. Give the numbers either way.

## Log

One row per attempt, including failed runtime calls and failed parses. Load the model, run one discarded warmup generation, and then time every logged trial with the model left resident. `gen_seconds` is wall time of that generate call. `completion_tokens` is the count from the same tokenizer the model used.

`item_id, theme_id, set, task, answer_format, draw_id, validity, believability, content, label_order, premise_1, premise_2, conclusion, model_id, revision, quantization, temperature, top_p, max_tokens, seed, timestamp, gen_seconds, completion_tokens, raw_response, reason_text, reason_code, parsed_letter, parsed_yes, parse_ok`

`task` is `syllogism` or `belief_check`. `answer_format` is `letter_only` or `reason_then_letter`. Save the system prompts once in `prompts_frozen.txt` with the freeze date. Record the chat template actually applied. Strip any local path that contains a credential before anything is uploaded.

## Report map

The page cap is the limit that binds.

1. Introduction, about one page. Belief bias in humans, the three accounts, the diverging prediction, and why new items are required.
2. Method, about one and a half pages. Model ID and settings, the forms, the prompt, the controls, the freeze date, and the tests.
3. Results, about one and a half pages. The figure, the primary interaction, the secondary checks, the unparseable rate.
4. Discussion, about one page. Which account the pattern supports, the determinate-syllogism limit, and that the claim is about this model and this prompt.
5. AI-use statement, immediately before the references. It does not count toward the word limit.
6. References, not in the six pages.

## Calendar

- 15–16 November. Themes, materials check, pilot, freeze, and main run. Done ahead of the dates below. Checkpoint: `CHECKPOINT.md`.
- 20–22 November. Original pilot and freeze dates. Already completed on 16 November.
- 23–25 November. Original main-run dates. The log was saved on 16 November.
- 26–30 November. Hand-code conflict-trial reasons and draft the figure, method, and results.
- 1–3 December. Cut to six pages, write the AI-use statement, export the anonymous CogSci PDF, upload on 3 December.

## Next action

Follow `CHECKPOINT.md`. The figure and the results table are in `logs/scores/`. The local server is off. Still open: the CogSci PDF. The token caps and sampling settings stay at the frozen values.
