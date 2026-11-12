# How the Research Factory works

## Steps

1. **Question.** A study card states the question, the data and what would count as an answer.
2. **Data.** The dataset is fetched from its public deposit and its licence is recorded. Player ids are split once, at random, into an exploration part and a sealed confirmation part. All plays of one id stay on one side. One person with two ids can end up on both sides.
3. **Plan.** The analysis plan fixes predictions, tests and decision rules before the main analysis. AI critics review it. Any later change to the plan is listed as a deviation in the report. In B20 some rules were fixed later, while results were visible.
4. **Analysis.** The analysis script runs in a sandbox with no network, on the exploration part only.
5. **Re-check.** A second AI writes a separate script from the plan. The key numbers of both scripts are compared, and any number that does not match is labelled wherever the report cites it. This is a code check, not an independent replication, because open choices can be aligned between the two scripts during review.
6. **Interpretation.** Claims are written and reviewed in several rounds. Each claim must point to registered numbers.
7. **Report.** A writer turns the claims into a report. A final AI review can send the study back to analysis. Numbers added after that point are labelled as added after the review.
8. **Confirmation.** The main predictions are tested once, with fixed rules, on the sealed part.

## Reviews

Every step gets two AI reviews. One reviewer knows the project's rules. The other reads the work fresh. An adjudicator then weighs both reviews. These are AI reviews, not peer review, and AI reviewers can be too positive.

## Human decisions

The pipeline stops and asks the owner when it hits a real choice, such as a licence question, a budget, or whether to continue after repeated failed reviews. Each decision is logged in the full report.

## Limits of this approach

- The re-check script is written from the same plan and can share its blind spots.
- An AI pipeline can produce fluent text with weak substance. The labels on unconfirmed numbers and the deviation lists are there so readers can check.
- The cost of each study is listed at the end of its full report. B20 cost about 155 USD at list prices.

## Glossary for the full reports

The full reports are records written for the pipeline. These terms appear in them.

- **Card:** the study question and its scope.
- **Lab head:** the AI role that plans the work of a group of studies and asks the owner for decisions.
- **Critic:** the AI role that reviews each step and can ask for a revision (REVISE).
- **Builder:** the person who maintains the pipeline code, acting for the owner.
- **D-numbers and decision numbers:** entries in the pipeline's decision log.
- **Run ids** (`r2026...`): one sandbox run each. They link the record to the pipeline's own log.
- **Re-derivation:** the re-check script described in step 5.
- **Tagged number, carried tag:** a key number that the re-check did not confirm. It is labelled wherever it is cited.
- **Primary and alternative reading:** two readings of an open data rule, both reported.
- **Stage names** (2-data, 5-analysis, 9-paper-review): the steps above.
- **Limitations found by the factory:** critic findings from all rounds, including early pilot rounds. Some numbers there are from those rounds and were superseded later.
