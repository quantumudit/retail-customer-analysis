# Structure and markdown patterns

Read this when planning the section outline and writing the markdown cells.

## Section skeleton

The notebook's own subject decides the sections. These skeletons are starting points; drop what does not apply and add what is missing.

### Data or machine learning notebook

| Section | Holds | Markdown above the code says |
|---|---|---|
| Title, blockquote, contents | One-line purpose, link to the companion notes, list of sections | What the notebook does and what the reader will see |
| Setup | Grouped imports, then plot style and constants (seed, column names, colours, labels) | Why constants are defined once (consistent charts, repeatable runs) |
| Load the data | Read the file, print shape and columns, `head()` | What the data is: rows, columns, target, units, source |
| Exploratory data analysis | Quality (info, missing, duplicates), summary statistics (overall and per class), target balance, distributions by class, correlation, a relationship or separability plot | What each check looks for and why it matters for the model |
| Prepare inputs | Select features and target by name, arrays, split or scale if the notebook does | Why this form of the data; what is deliberately not done |
| Train | Fit, with defaults stated | What the model is, which settings are default, what to watch for (epochs, convergence) |
| Inspect | Learned parameters, a manual re-computation that matches the library, derived quantities | What the numbers mean in the model's own terms |
| Evaluate | Metrics, report, confusion matrix, errors | What each metric measures; whether the score is on training or held-out data |
| Visualise | Decision boundary, residuals, feature importance, whatever the model type calls for | How to read the picture |
| Sensitivity or stability (optional) | Seeds, key hyperparameters, scaling on or off | What question the check answers |
| Conclusions | What was found, limits of the evidence, next steps | Not a recap of headings |

### Tutorial or API demo notebook

Title and contents, setup, then one section per concept in the order a newcomer needs them. Each section: a short explanation, the smallest runnable example, the output, what to notice. Finish with a conclusions or next-steps section only if it teaches something.

### Analysis or report notebook

Question and context, data, method, findings (one subsection per finding, chart first), caveats, next steps. Put the headline result near the top.

## Headings

- One `#` title, then `##` sections, `###` subsections inside a section. Never skip levels.
- Short, descriptive, no numbering unless the repo's existing notebooks or notes number their headings. Match the siblings.
- Several steps of one section can live in one markdown cell: the `##` heading plus the first `###` together, so the cell above the code stays one coherent block.

## The three kinds of markdown cell

**1. Intro cell (above code).** What is about to happen and why, in plain language. Explain the idea, not the syntax. Two to five sentences, plus a table or list when comparing things. Mention a definition at first use, in bold.

**2. Reading-the-output cell (below code).** What the result shows and what it means. Rules:

- Write it only after the notebook has been executed. Commentary drafted before seeing the numbers drifts from them.
- Quote the real numbers from the output and explain what they imply. "Accuracy 75%, against a 50% guessing baseline" teaches; "the model performs well" does not.
- Connect to what came before: does this agree with the earlier analysis? A surprise (a sign or size that contradicts the exploration) is worth a sentence.
- State mechanisms only if the notebook demonstrates them. Otherwise hedge ("a likely reason is..."), or test the idea in a small added cell.
- Re-read every sentence against the output after writing it. Overclaims creep in: a "stopped early so it converged" line, "points far from the line are all correct" when one is circled. Check specific claims against the cell output or the data.
- Short bullets for several observations; a paragraph for one.

**3. Callout (anywhere).** A blockquote with a bold lead for a rule of thumb, a warning or a note: `> **Note:** ...`. Use sparingly so it keeps its weight.

## Writing details

- Tables for comparisons, parameter lists, and anything with the same attributes repeated.
- Math in `$...$` and `$$...$$`; it renders in Jupyter, VS Code and GitHub.
- Backticks for code identifiers, columns and commands. Bold a term at its first definition.
- Link the companion notes file near the top when one exists (relative path), and name which note section a cell corresponds to when that helps.
- Match the repo's conventions for emojis and dashes. Check sibling notes and notebooks; many repos avoid emojis and em or en dashes entirely.
- Keep each text cell proportional to the code beneath it. A wall of prose above a one-line cell is as unhelpful as nothing.

## Conclusions cell

Say what the notebook established, what the evidence cannot show (training-only scores, small data, one seed), and the natural next step. If a check in the notebook changed the story (for example scaling lifted accuracy from 75% to 97%), say so here, because that is what the reader should remember.
