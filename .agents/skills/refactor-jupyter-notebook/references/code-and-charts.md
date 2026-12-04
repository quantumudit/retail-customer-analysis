# Code, EDA and chart conventions

Read this when rewriting code cells and plots.

## Code cells

- **Comment every code cell.** One short comment per logical step saying what and why. Do not narrate syntax (`# add 1 to x`). A cell with no comment is unfinished.
- **Label every print.** `print(f"Shape       : {df.shape[0]} rows x {df.shape[1]} columns")` beats a bare `print(df.shape)`. Align labels so several prints read as a block. Use `display(...)` when a cell shows more than one table, because only the last bare expression is shown.
- **Constants block.** Seeds, column names, class labels, colours and markers are defined once near the top and reused. Magic numbers inside cells (a seed, a figure size, a column index) become named constants when they appear more than once or carry meaning.
- **Select columns by name,** not position (`df[FEATURES]`, not `df.iloc[:, 0:2]`), so a reordered file cannot silently change the model. Convert to NumPy when a library would otherwise warn about feature names.
- **Reproducibility.** Fix random seeds where results depend on them, and say what the seed does. If a seed reproduces published or lecture numbers, say so in a comment.
- **Helpers.** If three cells draw the same kind of plot, extract a small function with a comment, defined in the setup section.
- **One idea per cell.** Split a cell that loads, cleans, fits and plots. Merge a pair of cells that only make sense together.
- **Tidy.** Remove empty cells, unused imports and duplicated imports. Group imports (standard library, numerics, plotting, model) with a comment each.
- **No warnings in the output.** Fix the cause (a font weight the font lacks, a deprecated argument, feature-name warnings). Do not blanket-suppress warnings; a narrow filter with a comment is acceptable for a known harmless one.
- **Paths.** Keep the data-path style the author uses (usually a relative path). Do not introduce `__file__` (it does not exist in notebooks) or clever location tricks unless the user asks. Prefer a local copy of the data when one exists, and keep an original URL as a fallback.
- **Behavior stays.** Same data, same model, same defaults. If the original fits on all the data, keep that and state the limitation in the markdown; do not silently add a train/test split. Propose such changes in the report instead.

## EDA for data notebooks

Add the checks a careful reader would run before trusting a model, sized to the dataset. Skip those that do not apply.

| Check | Code | What to say about it |
|---|---|---|
| Structure and quality | `df.info()`, `df.isna().sum()`, `df.duplicated().sum()` | Types, missing values, duplicates, whether cleaning is needed |
| Summary statistics | `describe().T`, and `groupby(target).agg(...)` | Scales of the features, which features differ between classes |
| Target balance | counts and percentages, a bar chart | Whether accuracy is meaningful; what guessing scores |
| Distributions | histogram with density per class, box plot per class | Which features separate the classes, outliers |
| Correlation | heatmap, lower triangle only, diverging colour map | Strength between features and with the target; feature redundancy |
| Relationship plot | scatter of the two key features coloured by class | Whether the classes look separable, by what kind of boundary |

Use the checks that fit other notebook types too: regression (residuals, target distribution), time series (trend, seasonality), text (length, vocabulary). Do not pad a notebook with checks that teach nothing.

## Charts

Charts are read quickly and not forgiven for clutter. After executing, **look at every chart image** (export with [inspect_notebook.py](../scripts/inspect_notebook.py) and open the PNGs with `read_file`). The mistakes below were all caught by looking, not by running.

- **Title, axis labels, legend** on every chart, with readable names (`Not placed`, not `0`). Units in the axis label when there are units.
- **Consistent encoding.** Define one colour and one marker per category in the constants and use them in every chart. The marker shape is a second cue so the chart survives greyscale and colour-blindness. Use a validated colorblind-safe categorical palette (such as Okabe-Ito or Tableau 10); do not rely on library defaults.
- **Legends must not cover data.** Put the legend below or beside the plot (`bbox_to_anchor`), or in a corner you have checked is empty.
- **Direct values.** Label bars with counts; annotate heatmap cells; do not make the reader estimate.
- **Quiet chrome.** Light grid, no top or right spines, thin marks, a white edge on scatter points so overlaps separate.
- **Heatmaps.** A symmetric matrix (correlation) shows only the lower triangle (`mask=np.triu(np.ones_like(m, dtype=bool), k=1)`); switch the grid off on that axis so grid lines do not show through the masked cells. Use a diverging colour map centred at 0 for signed values, a single-hue light-to-dark map for counts (a confusion matrix), and say in the markdown what colour means when it is not a category.
- **One idea per figure.** Related small panels in one `subplots` figure are fine (histograms above box plots); a figure with two unrelated messages is not.
- **Font weights.** `"semibold"` titles can trigger `findfont` warnings with some default fonts; `"bold"` is safe.
- **Show errors.** For classifiers, mark the misclassified points (a ring) so the reader sees where the model fails, not just the accuracy number.

## Executing the notebook

Run the refactored notebook top to bottom so every output is saved and every commentary cell can be checked against it.

```powershell
uv run --no-project --python 3.12 --with pandas --with seaborn --with scikit-learn --with matplotlib --with nbformat --with nbconvert --with ipykernel jupyter nbconvert --to notebook --execute --inplace path/to/notebook.ipynb
```

- Derive the `--with` list from the notebook's imports (`sklearn` installs as `scikit-learn`, `cv2` as `opencv-python`, and so on). Add `ipywidgets` only on the widgets path.
- Run it from any folder: nbconvert starts the kernel in the notebook's folder, so relative paths resolve as they would for the user.
- If the project has its own environment (`pyproject.toml`, `.venv`) that already holds the notebook's dependencies, use it instead. Do not edit the project's dependency list unless asked.
- Do not execute cells that spend money, call paid APIs, send data out, or write outside the project. Execute the rest and say which cells you left alone.
- If a cell fails, fix the cause in the notebook (it is usually a stale name from reordering) and re-run from the top.
