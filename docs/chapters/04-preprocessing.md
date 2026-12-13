# 04. Document preprocessing: clean data without destroying meaning

Preprocessing happens after extraction and before chunking. Its purpose is to improve the quality and consistency of the text that will be embedded.

## Why is it needed?

Real documents contain noise:
- repeated page headers and footers;
- page numbers mixed into sentences;
- irregular whitespace and line breaks;
- encoding problems;
- duplicate pages;
- navigation links and boilerplate;
- OCR errors.

If noise is embedded, it can affect semantic similarity and retrieval quality.

## Common preprocessing operations

1. Normalize Unicode and line endings.
2. Remove null bytes and invalid control characters.
3. Collapse repeated spaces where appropriate.
4. Normalize excessive blank lines.
5. Remove repeated boilerplate headers/footers if reliably identified.
6. Detect empty pages and duplicate content.
7. Repair extraction artifacts where safe.
8. preserve document title, headings, page number and source metadata.
9. keep table structure, code blocks and list relationships.

## What must not be removed?

Be careful with:
- negation: "not allowed" is different from "allowed";
- version numbers and dates;
- API names, variable names and error codes;
- punctuation in source code;
- table headers and relationships;
- units, currency values and legal wording;
- identifiers such as `ERR_AUTH_401`.

Over-aggressive cleaning can change the meaning of the source.

## Example

Raw extraction:

```text
INTERNAL ENGINEERING GUIDE                 Page 14

Deployment procedure


1. Build the container image.
2. Scan the image for vulnerabilities.
3. Push the approved image to the registry.


INTERNAL ENGINEERING GUIDE                 Page 14
```

A cleaned passage might be:

```text
Deployment procedure

1. Build the container image.
2. Scan the image for vulnerabilities.
3. Push the approved image to the registry.
```

Keep the source filename and page number in metadata even if repeated page text is removed.

## Tables need special care

A table should not become an unordered list of disconnected cell values. Transform it into a representation that retains the relationship:

```text
Environment: Production
Approval owner: Platform lead
Approval required: Yes
Deployment window: Approved maintenance window
```

For complex tables, preserve a structured representation or use a layout-aware document extraction system.

## Preprocessing code example

```python
import re
import unicodedata

def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\\x00", " ")
    text = text.replace("\\r\\n", "\\n").replace("\\r", "\\n")
    text = re.sub(r"[ \\t]+", " ", text)
    text = re.sub(r"\\n{3,}", "\\n\\n", text)
    return text.strip()
```

This is only a baseline. It does not intelligently remove page headers, repair OCR or preserve table layout automatically.

## How do you know preprocessing is good?

Compare the source with extracted and cleaned text. Inspect examples from different document types. Build tests for important identifiers, negation, table values and headings. Measure downstream retrieval quality, not only the number of characters removed.

## Interview answer

"Preprocessing removes extraction noise and normalizes the text before chunking. I remove repeated boilerplate and unnecessary whitespace, but preserve headings, page references, code, identifiers, negation and table relationships because those can be important for retrieval."
