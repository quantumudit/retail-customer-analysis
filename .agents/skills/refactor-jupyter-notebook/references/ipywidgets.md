# ipywidgets in a refactored notebook

Read this only when the user answered **yes** to ipywidgets. If they answered no, add no widgets at all, and leave any widgets the notebook already has exactly as they are.

The user likes marimo's interactivity. ipywidgets can imitate most of it, but it works differently in one important way: **it is not reactive**. In marimo, changing a slider re-runs every dependent cell. In Jupyter, a widget only calls the function you wire to it, and other cells never update on their own. Everything below follows from that.

## Design principle: static first, interactive layer second

Saved notebook outputs cannot hold widget state. A notebook executed headless (nbconvert, CI) and then opened in a static viewer such as GitHub shows no controls and no widget-driven output. So:

- Keep the notebook's real analysis in ordinary cells whose outputs are saved and always render. The notebook must read correctly with every widget ignored.
- Add widgets as an **explore layer**: usually a short subsection after the static result ("Explore: ...") or inside the section they extend. The static cell shows one run; the widget lets the reader vary it.
- Never hide the notebook's main result behind a widget.

## What to reach for (marimo to ipywidgets)

| marimo | ipywidgets | Notes |
|---|---|---|
| `mo.ui.slider` | `widgets.IntSlider`, `widgets.FloatSlider` | Set `continuous_update=False` so the callback fires on release, not on every drag step |
| `mo.ui.dropdown` | `widgets.Dropdown` | `options=[("label", value), ...]` shows a label and returns the value |
| `mo.ui.radio` | `widgets.RadioButtons` | |
| `mo.ui.checkbox`, `mo.ui.switch` | `widgets.Checkbox`, `widgets.ToggleButton` | |
| `mo.ui.text`, `mo.ui.text_area` | `widgets.Text`, `widgets.Textarea` | Pre-fill with the notebook's current value |
| `mo.ui.number` | `widgets.BoundedIntText`, `widgets.BoundedFloatText` | |
| `mo.ui.run_button`, `.form()` | `widgets.Button` with `on_click`, or `widgets.interact_manual` | Use for anything slow, billable or with side effects |
| `mo.ui.tabs` | `widgets.Tab` | Set titles with `tab.titles = (...)` (or `set_title` on older versions) |
| `mo.accordion` | `widgets.Accordion` | Good for optional detail |
| `mo.hstack`, `mo.vstack` | `widgets.HBox`, `widgets.VBox` | |
| `mo.callout` | a markdown blockquote | No widget needed |
| `mo.ui.table`, `mo.ui.dataframe` | `display(df)` or a styled DataFrame | Add `itables` only if the user asks for sorting and search |
| `mo.stop` | an early `return` in the callback | |
| automatic reactivity | `widgets.interactive_output` or `widgets.interact` | You wire it yourself, see below |

Check signatures against the installed version (`help(widgets.Tab)`); the API shifted between ipywidgets 7 and 8.

## Wiring pattern

Keep the controls, the function and the display in the **same cell**. Cross-cell updates do not happen.

```python
import ipywidgets as widgets
from IPython.display import display

# Controls (one per knob the reader may reasonably change)
seed_slider = widgets.IntSlider(value=0, min=0, max=9, description="random_state", continuous_update=False)
scale_toggle = widgets.Checkbox(value=False, description="Standardise features")


def redraw(seed, scale):
    # Refit with the chosen settings and redraw; build a fresh figure on every call
    features = X_scaled if scale else X
    model = Perceptron(random_state=seed).fit(features, y)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    plot_decision_regions(features, y, clf=model, ax=ax, legend=0)
    ax.set_title(f"random_state={seed}, accuracy={model.score(features, y):.0%}")
    plt.show()


# interactive_output re-calls redraw whenever a control changes, and shows the result in an Output widget
output = widgets.interactive_output(redraw, {"seed": seed_slider, "scale": scale_toggle})
display(widgets.VBox([widgets.HBox([seed_slider, scale_toggle]), output]))
```

`widgets.interact(redraw, seed=(0, 9), scale=False)` is the one-liner version when the default layout is fine. Use `interact_manual` when the function is slow, so the reader clicks a button instead of triggering a run per change.

## Where widgets earn their place

Add a widget when it lets the reader learn something by exploring, not because a value exists. Good fits:

- **Hyperparameters and seeds**: a slider or dropdown over the knobs the notebook discusses, with the metric or chart updating in the same output.
- **Variants of one analysis**: a toggle (scaled or raw, filter on or off) that makes a comparison the notebook otherwise describes in prose.
- **Choosing what to look at**: a Dropdown to pick a feature, class or column for a chart instead of one near-identical cell per choice.
- **Dense content**: `Tab` for parallel variants, `Accordion` for optional detail such as a long table.
- **Costly actions**: API calls, downloads, long training. Put them behind a `Button` and never run them on load.

Skip widgets for fixed constants, one-off values, and anything the reader would not change.

## Dependencies and environment

- `ipywidgets` must be installed in the kernel's environment. Do not edit the project's dependency file unless the user asks; mention the missing dependency in the report. For a throwaway run use `uv run --no-project --with ipywidgets ...`.
- VS Code, JupyterLab and Colab render ipywidgets natively once the package is installed.

## Testing without a browser

You cannot click a widget headless, so test the parts that can break:

1. Run the notebook headless. The cells that create widgets must execute without errors, which proves the widgets construct.
2. In a throwaway script or cell, call each callback directly with a few representative values (the defaults, an extreme, a toggled option) and confirm there is no exception and the chart renders.
3. Read `widget.value` of each control to confirm the defaults match what the static analysis uses, so the first interactive render agrees with the saved results.

## Saved-notebook caveats to report

- Widget controls and widget-driven output only appear after the cells are run in a live kernel. Tell the user this once in the report.
- If the executed notebook has a `metadata.widgets` entry without a `state` key, GitHub's notebook renderer can fail on it. Remove that metadata key if you see it, or say so in the report.
- The static cells carry the saved results, which is why the static-first principle matters.
