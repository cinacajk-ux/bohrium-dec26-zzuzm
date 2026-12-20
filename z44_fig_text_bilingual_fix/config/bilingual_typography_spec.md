# Bilingual typography specification (z44)

## Language modes
- `zh`: every label in Chinese. Keep established symbols (`μm`, `°C`, `pH`) as they are written in Chinese scientific figures.
- `en`: every label in English.
- `bilingual`: each label carries both languages. Default order follows the case; if none is given use Chinese first, English second, separated by a space or a line break, in the same font size class.

## Width planning
Display width counts a CJK glyph as 2 cells and a Latin character as 1. A short Chinese label such as `温度` (width 4) becomes `Temperature` (width 11), ratio 2.75, so it needs room or a wrap. Bilingual labels are the sum of both parts.
Rules of thumb:
- ratio up to 1.45: keep one line;
- ratio above 1.45 or length above 28: two lines or a 1-2 pt smaller font;
- rotated axis titles: wrap before shrinking.

## Layout rules
1. Keep the label's anchor (centre or left edge) the same as the original.
2. Keep line spacing about 1.2 times the font size.
3. Never let text touch or cross a data marker, axis line or arrow.
4. Use one sans-serif family per figure; do not mix serif and sans.

## Do not
Translate a term that the case leaves in the source language, change numbers, convert units, or introduce a language version that was not requested.
