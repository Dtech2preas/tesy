# Official Prospectus Extraction Guide (Gemini & NotebookLM)

Use this workflow as the **second-stage fallback** whenever `universityqualifications.co.za` is missing courses, has incomplete requirements, or has wrong data (e.g., UMP), or when verifying annual official prospectus updates.

---

## Step-by-Step Workflow

1. **Upload the official prospectus PDF** to Gemini (Google AI Pro) or Google AI Studio.
2. **Extract one faculty at a time** using the prompt template below. Extracting faculty-by-faculty prevents truncation on 100+ page PDFs.
3. **Merge the JSON** into `universities/<uni_id>/data.json`.
4. **Validate immediately:**
   ```bash
   python3 scripts/scrapers/<uni_id>/validator.py
   node scripts/scrapers/common/run_uni_test.mjs <uni_id>
   ```

---

## Target JSON Schema

Every `universities/<uni_id>/data.json` file is keyed by **Faculty Name**, mapping to an array of course objects:

```json
{
  "Faculty of Science": [
    {
      "course_name": "BSc in Computer Science",
      "course_code": "S2P01Q",
      "duration": "3 years",
      "aps": "30",
      "required_subjects": [
        {
          "subject": "English",
          "level": "5",
          "percentage": "60"
        },
        [
          {
            "subject": "Mathematics",
            "level": "6",
            "percentage": "70"
          },
          {
            "subject": "Technical Mathematics",
            "level": "6",
            "percentage": "70"
          }
        ]
      ],
      "nonAcademicRequirements": [
        "NBT (AQL and MAT) required before registration"
      ],
      "rawRequirements": "English Home Language or First Additional Language: Level 5 (60%). Mathematics or Technical Mathematics: Level 6 (70%). Minimum APS: 30."
    }
  ]
}
```

### Schema Rules
- **Score field:** Include `"aps"` (or `"fps"`, `"aps_range"`, `"min_aps"`, or `"bands"` if the university uses those).
- **`AND` vs `OR` in `required_subjects`:**
  - Mandatory (**AND**) subjects are **objects** in `required_subjects`.
  - Alternative (**OR**) subjects MUST be grouped in a **nested array** `[ { ... }, { ... } ]`. Never flatten `OR` options into separate top-level objects.
- **Both `level` and `percentage`:** Always populate both as strings (`"1"`–`"7"` and `"0"`–`"100"`), converting using standard NSC levels (`1=0, 2=30, 3=40, 4=50, 5=60, 6=70, 7=80`) if only one is stated.
- **Non-academic items:** Put interviews, portfolios, auditions, medical certificates, police clearances, and NBTs in `nonAcademicRequirements`, never in `required_subjects`.

---

## Copy-Paste Gemini Extraction Prompt

````text
You are extracting South African university admission requirements from the attached official prospectus PDF for <UNIVERSITY_NAME>.

Extract ALL undergraduate programmes in the "<FACULTY_NAME>" section ONLY. Do not skip any programmes or truncate the list.

Return ONLY valid JSON matching this exact structure (no markdown commentary outside the JSON block):
{
  "<FACULTY_NAME>": [
    {
      "course_name": "Full programme name",
      "course_code": "Programme code if listed, else empty string",
      "duration": "e.g. 3 years, else empty string",
      "aps": "Minimum APS/FPS number as string (e.g. '30'). If a range or multiple streams exist, use the minimum or describe in rawRequirements.",
      "required_subjects": [
        {
          "subject": "Standard NSC subject name (e.g. English, Mathematics, Mathematical Literacy, Physical Sciences, Life Sciences, Accounting)",
          "level": "NSC level 1-7 as string",
          "percentage": "Minimum percentage as string without % sign (e.g. '60')"
        }
      ],
      "nonAcademicRequirements": [
        "Any interviews, portfolios, auditions, NBTs, medical/police clearances, or work experience"
      ],
      "rawRequirements": "Exact verbatim requirement text from the prospectus"
    }
  ]
}

CRITICAL RULES:
1. If subjects are alternatives (e.g. "Mathematics 5 (60%) OR Mathematical Literacy 6 (70%)"), wrap them in a nested array inside required_subjects:
   [
     { "subject": "Mathematics", "level": "5", "percentage": "60" },
     { "subject": "Mathematical Literacy", "level": "6", "percentage": "70" }
   ]
2. Always provide BOTH "level" and "percentage" using NSC conversion (1=0, 2=30, 3=40, 4=50, 5=60, 6=70, 7=80) if only one is given.
3. Never put non-academic requirements (interviews, portfolios, NBTs, etc.) inside required_subjects.
4. Keep "Life Orientation" out of required_subjects unless the prospectus explicitly requires a specific LO level.
````

---

## NotebookLM Verification Prompts (for `module.js` Scoring Logic)

When writing or auditing `universities/<uni_id>/module.js`, upload the prospectus to NotebookLM and ask:
- *"How does this university calculate APS/FPS? Does it include or exclude Life Orientation, and is it based on 6 or 7 subjects?"*
- *"Are there any subjects with capped or different APS points (e.g., Mathematical Literacy, or 8-point scales like Wits)?"*
- *"Cite the exact page numbers for these rules."*
