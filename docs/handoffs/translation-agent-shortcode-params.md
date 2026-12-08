# Translation agent: shortcode parameters (5 Dec 2026)

For the translation agent's developer. Found by the Health and Recovery Agent on blog.aspose.cloud.

## What happened

The retranslation commit dd5ec6ab4c ("Email Sending using Aspose.Email Cloud in Heroku Java App", 20 files) wrote the
Hebrew abbreviation for email as `דוא"ל` inside a figure shortcode:

```
{{< figure align=center src="images/…-1.jpg" alt="שליחת דוא"ל באמצעות Aspose.Email Cloud ב Heroku Java App">}}
```

The plain `"` ends the `alt` value early. Hugo 0.101 stopped the production build:

```
index.he.md:25:122": got positional parameter 'ל'. Cannot mix named and positional parameters
```

No deploy went out until it was fixed (b9ab0b50f4: `"` → gershayim `״`, U+05F4).

## The same family, older and quieter

Translations where the parameter **name** was translated, so the theme never reads it (no caption, empty alt), the build
still passes:

| Blog | Items | Examples |
|---|---|---|
| blog.aspose.cloud | 50 | `alt=""כיתוב="Image 2 …"` (he), `alt="" キャプション="…"` (ja) |
| blog.conholdate.com | 49 | `alt=""keterangan="First Image"` (id), `alt=""キャプション="First Image"` (ja) |

## Asked of the agent

1. Inside `{{< … >}}` / `{{% … %}}` translate only the **values** of `alt`, `caption`, `title`; never parameter names,
   the shortcode name, `src` or other values.
2. Never write a plain `"` inside a quoted value: use the language's own mark (Hebrew gershayim `״`, `“ ”`, `« »`) or
   `&quot;`.
3. Guard before commit: parse each shortcode of the translation and compare its parameter names with the English
   file's shortcode at the same position; reject on a difference (as the existing shortcode-damage guard does).

Our check: `post_shortcode_param_broken` in `core/audit/repo.py` (repo audit, every post file).
