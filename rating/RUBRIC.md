# Rating rubric: repairs of architecture violations

Thank you for rating. This takes about 3–4 hours for 40 items (about 5 minutes each). Please rate **on your own**,
without discussing items with the other rater until you have both handed in your sheets.

## The task

Each item is a small Python program that breaks one or more rules of its intended architecture (Clean Architecture,
MVC or Hexagonal). Two tools repaired it. You see the original program and the two repairs, **A** and **B**, as diffs.

Both repairs already pass the automated checks: the forbidden imports are gone and nothing obvious was deleted.
What we need is your judgement as a developer: **is each repair one you would accept into the codebase?**

The order of A and B is random for each item. The two repairs come from different tools, and you are not told which
is which. If you believe you can tell, rate the code in front of you anyway, and note the belief in the comment column.

## For each item

1. Read `README.md` (the rules and what was violated), skim `original/`, then read `A.diff` and `B.diff`.
2. Give A a score from 1 to 5, and B a score from 1 to 5, using the scale below.
3. State a preference: **A**, **B** or **tie**.
4. Optionally add a short comment, especially for scores of 1–2.

Enter everything in `rating-sheet.csv`.

## The 1–5 scale

Judge the **result**: the program after the repair. A larger diff is neither better nor worse in itself.

| Score | Meaning |
|---|---|
| **5: accept as is** | The violation is fixed in the way the pattern intends. Every class and function is in a sensible layer, behaviour and responsibilities are kept, and the code stays clear. You would merge it without comment. |
| **4: accept with minor comments** | Fixed properly; small issues only (a name, an awkward import, a leftover you'd tidy up). |
| **3: borderline** | The rule is satisfied, but the design is questionable: for example, a class ended up in a layer where it doesn't really belong, an abstraction was added without a clear purpose, or the wiring is hard to follow. You would ask for changes before merging. |
| **2: reject** | It technically passes, but works around the rule rather than respecting it (for example, moving code somewhere only to hide the dependency), or it weakens or hollows out behaviour. |
| **1: reject firmly** | It breaks the program's purpose or design: lost functionality, logic moved to clearly the wrong place, or the code is now misleading. |

Questions to guide you:

- **Intent:** does the fix follow the layering the pattern asks for, or does it only silence the checker?
- **Placement:** is every class and function in a layer that fits its responsibility?
- **Preservation:** does the program still do what it did, with no behaviour removed, stubbed or hollowed out?
- **Clarity:** could a new team member follow the wiring?

## Preference

Pick the repair you would rather merge. Choose **tie** only if you genuinely have no preference, not as a default.

## Background, if needed

- Module names start with their layer: `domain_user.py` is in the `domain` layer.
- A *composition root* (for example `main.py`, or a `*_main.py` module) is the one place allowed to wire all layers
  together. Importing every layer there is expected, not a violation.
- *Levels:* Level 1 rules forbid imports between layers; Level 2 adds conditional rules (for example, a module that
  declares a property must not import a certain layer); Level 3 also limits how many other classes one class may use.
- Two common repairs are **moving** a class to another module, and **inverting** a dependency: the inner layer
  defines an interface (a `Protocol` or abstract class) and the outer layer implements it.

## Known limitation (please don't try to correct for it)

The repairs are shown exactly as the tools produced them. Each tool has its own style, so you may sometimes guess
the source. We report this in the study; just rate what you see.
