# Design system "Textbook style"

The folder `project/` is the source of a design system for the Claude app. A deck, a dashboard or a design canvas reads the look from it. The skill works without it.

## Make it in your account

1. Open a chat in the Claude app, and give Claude the folder `design-system/project` (attach its files, or connect the repository folder).
2. Write: `Make a design system with the name "Textbook style" from these files. Keep each path under project/.`
3. Claude creates the design system and uploads the two SVG files of `assets/Ornaments/`.

## What to know

- The skill asks for a design system with the name "Textbook style". Keep this name.
- An organization can have a default design system. Then Claude uses "Textbook style" only when the request or the skill names it.
- The colour values are in two files: `project/tokens.json` here and `skills/textbook-style/assets/tokens.json`. Change the two files together. `./install.sh test` compares them.

## Files

| Path | Content |
| --- | --- |
| `project/README.md` | Usage rules of the look: content, colour, type, layout, figures, marks |
| `project/tokens.json` | Colour, type, spacing and radius values |
| `project/components/` | Six components with a preview and a guideline each, the cover, and `bundle.css` |
| `project/assets/Ornaments/` | The pointing hand and the frame of the capital |
