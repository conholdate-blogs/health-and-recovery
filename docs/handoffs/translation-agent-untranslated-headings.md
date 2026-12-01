# Translation agent: headings left in English (1 Dec 2026)

For: the developer of `conholdate/blog-translation-agent` (checked against its `master` at a2578f1, 28 Nov 2026).
Found by the Health and Recovery Agent while checking the translation runs since the code-block fix (28 Nov 12:00 to
1 Dec): 529 translated files, 34 commits, on blog.aspose.cloud, blog.conholdate.com and blog.groupdocs.cloud.

**Good news first:** code blocks, conflict markers, shortcodes, front matter, images, links and length were all clean
in those 529 files. The 28 Nov fixes hold.

## What happens

**51 headings in 51 files stayed in English** while the text around them was translated. That is about 2–3% of
headings. It happens at random, in 18 languages (vi 5, ko 5, th 4, ru 4, ja 4, ...).

| Blog | Files checked | Files with an English heading |
|---|---|---|
| blog.aspose.cloud | 252 | 32 |
| blog.groupdocs.cloud | 107 | 14 |
| blog.conholdate.com | 170 | 5 |

Most frequent:

| Heading (English, kept as is in the translation) | Files |
|---|---|
| `## See Also` | 7 |
| `## Related Articles` | 7 |
| `### Free HTML to Word Converter{#html-to-word-app}` | 6 |
| `## Combine Excel Files in C# .NET{#Combine-Excel-Files-in-Csharp}` | 5 (da, de, es, it, vi) |
| `## Merge Excel Files using cURL Commands {#Merge-Excel-Files-using-cURL-Commands}` | 4 |
| `## **Word to HTML Viewer REST API and PHP SDK** {#Word-to-HTML-Viewer-...}` | 3 |
| `## Free Autodesk FBX to Wavefront OBJ Converter` | 3 (ko, ru, ...) |
| `## Key Takeaways`, `## Useful Links`, `### Step 4: Verify the Output`, ... | 1–2 each |

Example, German, `content/Aspose.Cloud/cells/2024-01-12-combine-excel-files-in-csharp/index.de.md` (commit
0926676124, 30 Nov):

    ## Combine Excel Files in C# .NET{#Combine-Excel-Files-in-Csharp}      <- still English
    Wir haben gelernt, dass Sie durch das Verstehen und Nutzen der ...      <- translated

## Technical headings that are fine in English (do not flag these)

A heading whose words are all keep-in-English terms is correct as it is. These rules match the agent's own
CRITICAL_RULES and our check (`core/audit/keep_terms.py` in health-and-recovery):

- product names (`Aspose.Cells Cloud`, `GroupDocs.Conversion for .NET`), brand names;
- abbreviations and file formats: `PDF`, `DOCX`, `REST`, `API`, `SDK`, `C#`, `C++`, `HTML5`;
- platforms and languages: `.NET`, `Java`, `Python`, `PHP`, `Node.js`, `Excel`, `Word`, `Cloud`;
- code, URLs, paths; the `{#anchor}` part;
- connectors around them: `to`, `in`, `for`, `and`.

So `## ODT to DOCX in C# .NET`, `## REST API`, `## Aspose.Cells Cloud SDK for .NET` and `## FAQs` stay English.
A heading counts as **untranslated** only when, after removing all of that, at least 2 words remain and one of them has
4+ letters (`Combine ... Files`, `See Also`, `Related Articles`, `Free ... Converter`). One-word headings such as
`Conclusion` are left out because the word is often the same in the target language (French).

## Why it happens (two paths in `tools/translation_agent/translator.py`)

`_translate_markdown` splits the body at blank lines, so a chunk is "one paragraph". Then `_appears_translated` or
`_analyze_translation_validity` decides whether the chunk was translated.

**Path 1, heading glued to its text (35 of the 51):** the heading has no blank line below it, so heading + paragraph
(or heading + list) are one chunk. The model translates the paragraph and leaves the heading. `_appears_translated`
measures word change over the whole chunk (`change_percent > 20`); the translated paragraph passes it, so the English
heading goes through unchecked. Example: the English post has

    ## Combine Excel Files in C# .NET{#Combine-Excel-Files-in-Csharp}
    We have learned that by understanding and harnessing ...

**Path 2, heading alone in its chunk (16 of the 51):** the result is identical to the source, so
`_appears_translated` returns False and the AI validity check runs. Its prompt says to return VALID for "technical
terminology, or product names"; for a heading like `Combine Excel Files in C# .NET` or `See Also` it most likely
answered VALID, and the chunk was accepted (the run log's "untranslated, accepted" note would confirm it; we read
only the commits, not the run logs).

## Fix (requested)

1. **Check every heading on its own.** After a chunk comes back, pair each heading line of the source chunk with the
   heading line at the same position in the output (same count of lines starting with `#`). Strip `#`, `*`, `_` and
   the `{#anchor}`; if the output heading equals the source heading **and** it has translatable words by the rule
   above, the chunk is not translated: retry it, with the retry prompt naming the heading ("translate this heading
   too: ..."). This catches path 1.
2. **Decide headings by rule, not by the AI.** For a chunk that is only a heading, use the same rule before asking the
   AI: translatable words left -> retry; none -> accept (technical heading). The AI check stays for normal paragraphs.
   This catches path 2.
3. **After the retries, keep the translated chunk** (its paragraph is fine) and add a note such as
   "1 heading kept in English", so the queue row shows it. Do not put the whole English chunk back.
4. **Keep the anchor unchanged.** `{#Combine-Excel-Files-in-Csharp}` is the target of the table-of-contents links
   (`(#Combine-Excel-Files-in-Csharp)`); check that every `{#...}` of the source heading is in the output heading,
   character for character.
5. **Tests** (`tests/test_translator_guards.py`):
   - heading glued to a translated paragraph, heading left English -> rejected (path 1);
   - heading alone, left English: `## See Also`, `## Combine Excel Files in C# .NET{#x}` -> rejected (path 2);
   - technical headings left English: `## ODT to DOCX in C# .NET`, `## REST API`,
     `## Aspose.Cells Cloud SDK for .NET`, `## FAQs` -> accepted;
   - one-word `## Conclusion` identical in French -> accepted;
   - translated heading with the anchor changed or translated -> rejected.

## After the fix: what to retranslate

Nothing needs a retranslation for this alone: the pages work, they only show one English heading. The Health and
Recovery Agent fixes the 51 headings in place when the posts are touched next (or in a small batch, if Shoaib Khan
wants it), and checks new runs with `scripts/ops/translation_commit_check.py --tenant <t> --since <date>`
(check `heading_untranslated`).

## How to verify

- Retranslate one affected post, e.g. blog.aspose.cloud `cells/2024-01-12-combine-excel-files-in-csharp` (de, es,
  it, vi had the English heading): every heading translated, anchors unchanged.
- In health-and-recovery: `.venv/bin/python scripts/ops/translation_commit_check.py --tenant aspose.cloud --since
  <date of the run>` reports no `heading_untranslated` for the new files.
