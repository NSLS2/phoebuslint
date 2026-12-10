# Rules

Each rule has a code, a severity, and may have an automatic fix:

- **Safe** fixes are applied with `--fix`.
- **Unsafe** fixes may change behavior or delete things and are only applied
  with `--unsafe-fixes`.

See [Usage](usage.md#automatic-fixes) for how fixes are applied. To list the
rules enabled for a run, use `phoebuslint --show-rules`.

## Summary

| Code | Name | Severity | Fix |
|------|------|----------|-----|
| [S101](#s101) | ScreenNotParsable | ERROR | — |
| [S103](#s103) | TopLevelTagNotDisplay | CRITICAL | — |
| [S104](#s104) | ExtraTagsInDisplay | WARNING | — |
| [S105](#s105) | TitleEmptyOrNotSet | WARNING | — |
| [S106](#s106) | DefaultTitleSet | WARNING | Safe |
| [S107](#s107) | EmptyScreen | WARNING | Unsafe |
| [S108](#s108) | ScreenHeightOrWidthZeroOrNegative | WARNING | — |
| [S109](#s109) | ExcessiveScreenHeightOrWidth | WARNING | Safe |
| [W101](#w101) | WidgetHeightOrWidthZeroOrNegative | WARNING | — |
| [W102](#w102) | WidgetOutOfBounds | WARNING | Safe |
| [W106](#w106) | TextUpdateWithNoDefinedPV | WARNING | — |
| [W115](#w115) | PVNamePropertyNotSet | ERROR | — |
| [W116](#w116) | DuplicateWidgetNames | WARNING | Safe |
| [W117](#w117) | FGAndBGColorAreIdentical | WARNING | — |
| [W118](#w118) | WidgetNotVisibleAndNoRules | WARNING | Unsafe |
| [W119](#w119) | WidgetFontTooLargeForHeight | WARNING | Safe |
| [W120](#w120) | WidgetHasInvalidDecimalFontSize | WARNING | Safe |
| [W121](#w121) | LabelControlMisaligned | WARNING | Unsafe |
| [W122](#w122) | SetpointReadbackMisaligned | WARNING | Unsafe |
| [W123](#w123) | InconsistentColumnLayout | WARNING | Unsafe |
| [W124](#w124) | ByteMonitorLabelsMisaligned | WARNING | Unsafe |
| [L101](#l101) | EmptyLabel | WARNING | Unsafe |
| [L102](#l102) | LabelWithExcessiveTextLength | WARNING | — |
| [AB101](#ab101) | ActionButtonHasNoActions | WARNING | Safe |
| [AB102](#ab102) | ActionButtonHasTooManyActions | WARNING | — |
| [G101](#g101) | TransparentGraphicWithZeroLineWidth | WARNING | Safe |
| [M101](#m101) | UndefinedMacrosInScreenTransition | ERROR | — |
| [P101](#p101) | DisplayFilePathNotSet | ERROR | — |
| [P102](#p102) | DisplayFilePathDoesNotExist | ERROR | Unsafe |
| [P103](#p103) | DisplayFilePathNotBobOrOpiFile | WARNING | — |
| [P104](#p104) | DisplayFileIsOpiFile | WARNING | Unsafe |
| [P105](#p105) | OpenFileActionPathDoesNotExist | WARNING | Unsafe |
| [P106](#p106) | OpenWebpageActionInvalidUrl | WARNING | — |
| [P107](#p107) | ScriptFilePathDoesNotExist | WARNING | — |

## Screen rules

### S101

**ScreenNotParsable**: the file couldn't be parsed as a Phoebus display.
Nothing else is checked in that file. This check is built into the linter and
is always reported.

### S103

**TopLevelTagNotDisplay**: the root XML element isn't `<display>`.

### S104

**ExtraTagsInDisplay**: `<display>` contains an element that is neither a
`<widget>` nor a known display property.

### S105

**TitleEmptyOrNotSet**: the display has no `<name>`, or it is blank.

### S106

**DefaultTitleSet**: the display name is still the default, `Display`.

*Safe fix:* sets the name to the file name without its extension.

### S107

**EmptyScreen**: the screen contains no widgets.

*Unsafe fix:* deletes the `.bob` file.

### S108

**ScreenHeightOrWidthZeroOrNegative**: the display width or height is zero or
negative.

### S109

**ExcessiveScreenHeightOrWidth**: the display is more than 10 px wider or
taller than its outermost widget needs. Width and height are reported
separately.

*Safe fix:* shrinks the flagged dimension to the outermost widget plus 10 px.

## Widget rules

### W101

**WidgetHeightOrWidthZeroOrNegative**: a widget's width or height is zero or
negative.

### W102

**WidgetOutOfBounds**: a widget extends past its container. Widgets inside a
group or tab are positioned relative to it, so they are checked against the
group or tab rather than the screen.

*Safe fix:* moves widgets with a negative position to `0`, then grows the
screen or group to fit its widgets plus a 10 px margin. Widgets inside tabs are
only moved, not resized.

### W106

**TextUpdateWithNoDefinedPV**: a Text Update has no PV name.

### W115

**PVNamePropertyNotSet**: a widget that takes a PV has none set. Action buttons,
Text Updates (covered by `W106`), and widgets whose items don't come from a PV
are skipped.

### W116

**DuplicateWidgetNames**: two or more widgets in the screen share a name.

*Safe fix:* renames the duplicates by appending `_1`, `_2`, and so on.

### W117

**FGAndBGColorAreIdentical**: a widget's foreground and background colors are
the same, so its text can't be read. Transparent widgets and groups with no
style are skipped. For groups with a title bar, the foreground is compared with
the line color.

### W118

**WidgetNotVisibleAndNoRules**: a widget is hidden and no rule changes its
`visible` property.

*Unsafe fix:* deletes the widget. A script may still show it at runtime, so
check before applying.

### W119

**WidgetFontTooLargeForHeight**: the font of a Label, Text Update, Text Entry or
Action Button is too large to fit the widget's height. The rendered line height
is estimated as 1.14 × the font size.

*Safe fix:* reduces the font size to the largest that fits.

### W120

**WidgetHasInvalidDecimalFontSize**: a font size is fractional, such as `12.5`.
Phoebus only accepts whole numbers. Screens converted from other display
managers often have these.

*Safe fix:* rounds the size to the nearest whole number (halves round up).

### W121

**LabelControlMisaligned**: a Label isn't lined up with the control beside it
(Text Update, Text Entry, LED, Action Button, Combo Box, Spinner or Check Box),
or is closer than 5 px to it. A label is paired with the nearest control within
50 px that a horizontal line passes through both of. Rows count as aligned when
their vertical centers are within 15 px.

*Unsafe fix:* moves the control so that its vertical center matches the label's
and there is at least a 5 px gap.

### W122

**SetpointReadbackMisaligned**: a setpoint (Text Entry or Combo Box) isn't lined
up with the Text Update readback beside it. Pairing and alignment work the same
way as `W121`.

*Unsafe fix:* moves the readback into line with the setpoint and keeps a 5 px
gap.

### W123

**InconsistentColumnLayout**: three or more similar widgets (Labels, Text
Updates, Text Entries, LEDs, Action Buttons, Combo Boxes or Spinners) stacked in
a column are laid out unevenly. Widgets whose horizontal centers are within
10 px form a column, and a vertical gap larger than 60 px starts a new one. A
column is reported if:

- the widget centers differ by more than 2 px,
- widgets of the same type have different widths or heights,
- the vertical gaps differ by more than 2 px,
- any gap is less than 5 px or more than 25 px.

*Unsafe fix:* gives each widget type its most common size, centers the widgets
on the most common center line, and spaces them evenly using the median gap
(limited to 5–25 px).

### W124

**ByteMonitorLabelsMisaligned**: the labels beside a vertical Byte Monitor
aren't lined up with its bits. Only applies when the number of labels next to
the monitor equals its number of bits. Labels and monitor may be in different
groups.

*Unsafe fix:* moves each label to the center of its bit and keeps a 5 px gap
from the monitor.

## Label rules

### L101

**EmptyLabel**: a Label has no text and no rule sets its text.

*Unsafe fix:* deletes the label. Empty labels are sometimes used as colored
boxes or filled in by scripts, so check before applying.

### L102

**LabelWithExcessiveTextLength**: a Label's text is estimated to be wider than
the label. The width is estimated from the font size and typical character
widths of a sans-serif font, and each macro such as `$(P)` counts as one
character. Labels with auto-size or word wrap turned on are skipped.

## Action button rules

### AB101

**ActionButtonHasNoActions**: an Action Button has no actions.

*Safe fix:* removes the button.

### AB102

**ActionButtonHasTooManyActions**: an Action Button has more than 15 actions,
which makes its menu hard to use.

## Graphics rules

### G101

**TransparentGraphicWithZeroLineWidth**: a graphic has a transparent fill and a
line width of 0, so it can't be seen. Widgets with a rule on `visible`,
`line_width` or `transparent` are skipped.

*Safe fix:* sets the line width to 1.

## Macro rules

### M101

**UndefinedMacrosInScreenTransition**: a link to another screen (embedded
display, open-display action, navigation tab or template instance) doesn't
provide every macro the target screen uses without a default.

A macro counts as provided if it is:

- passed with the link,
- used by the source screen itself, which means the source must already receive
  it,
- or has a default value in the target.

If the target can also navigate back to the source, both screens are part of a
navigation cycle. Macros used anywhere in that cycle are assumed to come from
whatever opens the cycle, and aren't reported.

## Path rules

Paths containing macros, such as `$(DIR)/detail.bob`, can't be checked without
knowing the macro values, so they are skipped by `P102`, `P103`, `P105`, `P106`
and `P107`.

### P101

**DisplayFilePathNotSet**: an embedded display, open-display action, navigation
tab or template instance has no file set.

### P102

**DisplayFilePathDoesNotExist**: a display file reference points to a file that
doesn't exist. Relative paths are resolved from the screen's directory.

*Unsafe fix:* repoints the reference to a `.bob` file with the same name found
under the current directory, choosing the closest one to the screen. The
violation is only fixable when such a file exists.

### P103

**DisplayFilePathNotBobOrOpiFile**: a display file reference doesn't end in
`.bob` or `.opi`.

### P104

**DisplayFileIsOpiFile**: a display file reference points to a BOY `.opi` file
rather than a `.bob` file.

*Unsafe fix:* repoints the reference to a `.bob` file with the same name, found
the same way as for `P102`.

### P105

**OpenFileActionPathDoesNotExist**: an Open File action points to a file that
doesn't exist.

*Unsafe fix:* the same as `P102`. Only possible when the target is a `.bob` file.

### P106

**OpenWebpageActionInvalidUrl**: an Open Webpage action's URL is empty or doesn't
start with `http://` or `https://`.

### P107

**ScriptFilePathDoesNotExist**: a widget script points to a file that doesn't
exist. Scripts embedded in the display aren't checked.
