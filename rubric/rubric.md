# Rubric (v2)

Each rule cites **A**, **J** or **D** with page numbers; **Def.** marks a rule we defined from the cited
principle where no paper gives a decision rule.

- **A**: Atkinson, Derry, Renkl & Wortham (2000). Learning from examples: Instructional principles from the worked examples research. *Review of Educational Research*, 70(2), 181–214.
- **J**: Jury, Lorusso, Leinonen, Denny & Luxton-Reilly (2024). Evaluating LLM-generated worked examples in an introductory programming course. *ACE '24*, 77–86.
- **D**: Demirtaş, Fowler, Hu & Cunningham (2024). Validating, refining, and identifying programming plans using learning curve analysis on code writing data. *ICER '24*, 263–279.

## Criteria and anchors

C1, C2 and C4 are rated on Example 1, C5 on Examples 1 and 2 together; C3 is tested automatically (pass = 2, fail = 0).

| Criterion | 0 | 1 | 2 | Source |
| --- | --- | --- | --- | --- |
| **C1 Integration** | No integrated explanation, or no explanation | Some integrated, some separate | At least one explanation, all integrated | A 186–189, 204; J 81 |
| **C2 Subgoals** | No part marked, no step list | Some parts marked, or only a step list outside the code | All parts marked | A 188, 190–191; J 81 |
| **C3 Correctness** | Fails a test | — | Passes all tests | D 267; J 81 |
| **C4 Readability** | Neither meaningful names nor a meaningful comment | Only one of the two | Both | J 81 |
| **C5 Multiple examples** | No Example 2, a different plan, or incorrect | Same plan, but no new form or no link back | Same plan, new form and link back | A 191–194, 204; D 263–267; J 78 |

## Rules

| Rule | Criterion | Rule | Basis |
| --- | --- | --- | --- |
| S1 | All | Rate only the main solution: the first complete function given as the answer. Ignore alternative or bonus versions, mistake snippets, tests and exercises. Same in Example 2. | Def. |
| R1 | C1 | An explanation says what a part of the main solution does or why. Not explanations: problem text, plans and pseudocode, value-only traces and results ("returns [3, 4]"), tests, mistakes, exercises, takeaways. Exclude supplementary prose, such as remarks about an execution trace, a hand-worked example, or an edge case, even when it describes what the main solution does or why. | Def.; A 186–188 |
| R2 | C1 | An explanation counts as integrated if it is an in-code comment, appears in a table row containing the relevant code line, or quotes a fragment of that line in the same sentence. A fragment contains at least two consecutive tokens from one line, such as `numbers[0]`. If a heading or bold lead-in quotes the fragment, count the immediately following explanation as integrated when it describes what the quoted code does or why it is used. The explanation may follow inline, including within a list item, or in the next paragraph. Other explanations count as separate. | A 187–189; J 81; fragment threshold and heading rule Def. |
| R3 | C2 | Parts: guard (early return for special input), initialization, loop, final return, whichever are present. | A 190; J 81; list Def. |
| R4 | C2 | A part is marked if a blank line separates it from its neighbours, or its first line has a comment (same line or line above). Comment wording is not rated; the docstring marks nothing. | A 190 |
| R5 | C2 | Step list = a list or pseudocode outside the code naming at least two parts. Phases ("Understand", "Plan", "Trace", "Test") are not steps. | A 188, 190 |
| R6 | C4 | Names are meaningful if every parameter and variable is a word or common abbreviation saying what it holds. Single letters fail, except `i`/`j`/`k` indexing `range()`; placeholders (`tmp`, `foo`) fail. | J 81; test Def. |
| R7 | C4 | Meaningful comment = a docstring or an in-code comment saying what or why. Expected-output comments (`# 9`) and commented-out code do not count. | J 81; test Def. |
| R8 | C5 | Same plan = same goal: find_largest → findBestInCollection; keep_positives → filterACollection; first_negative → linearSearching (item or its position); total → sum; count_greater_than_10 → counting. A condition inside the plan does not change it. | D 264–267, 270 |
| R9 | C5 | New form = new data type or structure, new setting, a condition using an operator or function not in Example 1 (or a condition where it had none), or a different kind of return value. Not: only new input values, constants (`> 0` → `> 10`), names or wording. | A 193–194, 204; D 273–277; J 78 |
| R10 | C5 | Link back = a sentence that refers to Example 1 ("Example 1", "previous example", "before", or its function name) and says what is shared or what changes. Naming the topic alone does not count. | Def.; A 191, 204; D 263 |
| R11 | C5 | Incorrect = Example 2's code fails or a stated result is wrong. | Def.; A 181–182 |

## Changes from rubric v1

- **C1** ties explanations to code through comments, table rows, and quoted code fragments, including fragments in headings or bold lead-ins.
- **C2:** any comment or blank line marks a part; label wording is not rated.
- **C3:** pass/fail, no partial credit.
- **C4:** at least one meaningful comment instead of one per block.
- **C5:** link back defined by R10; parallel structure and consistent labels dropped; a wrong stated output scores 0.
