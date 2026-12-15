# DESIGN.md format: offline authoring reference

Independent guide to Google's [alpha format at 326ec860e51f](https://github.com/google-labs-code/design.md/blob/326ec860e51fce0241ce4d750df0fe880a374759/docs/spec.md). Use this baseline for syntax, not as a promise about later tools. Project scope and runtime integration are separate design decisions.

## Document

Write a plain Markdown file. Within the document, structured tokens settle exact values; prose explains intent and use. Use YAML front matter at the very start between two lines each containing only `---`, fenced `yaml` blocks among the sections, or both. Combine the mappings into one tree. **Define each top-level key once in the entire file.** Two `colors` blocks are invalid even when their children differ. Do not put illustrative alternative YAML definitions in live token blocks.

Example with metadata and colors in front matter and component tokens in the body:

````markdown
---
version: alpha
name: Field Notes
colors:
  primary: "#24533F"
  on-action: "#FFFFFF"
---

## Overview

Keep field observations legible outdoors. Reserve the darkest green for actions.

## Components

Use a solid action for saving a complete observation. Keep navigation quieter.

```yaml
components:
  save:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-action}"
```
````

Use an optional H1 title. Omit irrelevant sections. Order the H2 headings below as shown; alternatives in parentheses denote the same section. Reject duplicates, including a second spelling of one section. Preserve unfamiliar sections.

1. `Overview` (`Brand & Style`)
2. `Colors`
3. `Typography`
4. `Layout` (`Layout & Spacing`)
5. `Elevation & Depth` (`Elevation`)
6. `Shapes`
7. `Motion & Micro-interaction` (`Motion & Micro-interactions`, `Motion`)
8. `Voice & Content Strategy`
9. `Components`
10. `Do's and Don'ts`

Describe hierarchy, depth, interaction, content conventions and constraints in prose where appropriate. In particular, voice is prose, not a new YAML category.

## Token tree

Use a string `name`. Optional strings: `version` (this baseline: `alpha`) and `description`. Optional `omitted` lists intentionally absent sections to suppress missing-section warnings. Each entry is a section name or a mapping with string `section` and optional string `reason`. Do not use it to disguise broken definitions.

- `colors`: define a `primary` palette at the root of the category or inside a group. Use valid CSS colors, including named, hex, functional, wide-gamut or mixed colors. Quote hex in YAML. Keep the original notation; contrast checks use sRGB.
- `typography`: a named style maps `fontFamily` to a string, `fontSize` and `letterSpacing` to dimensions, `fontWeight` to a number (quoted numeric forms also work), `lineHeight` to a dimension or unitless multiplier, and `fontFeature` and `fontVariation` to CSS settings strings.
- `rounded`: named dimensions. A dimension is a string ending in `px`, `em` or `rem`.
- `spacing`: dimensions or unitless numbers such as grid counts. When consuming an unfamiliar spacing value, preserve it as a string.
- `motion`: map a purpose to `duration` and `delay` in `ms`, and `timingFunction` as CSS easing. Describe choreography and reduced motion in prose.
- `components`: map a component name to property strings or token references. Use `backgroundColor` and `textColor` for colors, `typography` for a type style, and `rounded`, `padding`, `size`, `height`, `width` for dimensions. Keep unknown properties with a warning. Related names can express state variants.

Token names are open, not a prescribed vocabulary. Only `colors`, `typography`, `rounded` and `spacing` support organizational subgroups, up to 20 levels. `dark` and `sm` do not switch modes automatically. Compare dotted paths and generated CSS names: reject duplicate paths and collisions such as `colors.ink.soft` versus `colors.ink-soft`.

Quote references like `"{colors.ink.soft}"`. Follow the dotted path in the combined tree to an actual primitive of the right type, not a group. Component properties may also reference composites such as `"{typography.caption}"`. Report unresolved or circular values rather than inventing fallbacks.

## File references

In prose, only an entire inline code span of the form `@path.ext` or `@path.ext#fragment` is a file reference. Use `/` separators, a file extension and no whitespace. A bare mention, `@media` or a normal Markdown link is not a token or file import.

Resolve on demand from the **original DESIGN.md directory**, even inside referenced files. Reject a leading slash or a target escaping that directory; never follow a link outside it. Check the actual destination before reading. A missing target or missing supported anchor is a warning.

- `.md` or `.markdown`: match a heading slug, e.g. `@design/sources.md#reports`.
- `.html` or `.htm`: match an element ID or a `<!-- COMPONENT: name -->` marker.
- Other types: note the unsupported fragment as informational and use the file as a whole. Do not interpret a CSS selector, source export or data path as an anchor.

For a format check, identify each conflict and its location. Preserve unrelated content. Use an existing authorized validator if available; label a manual check as such and distinguish format findings from runtime differences.
