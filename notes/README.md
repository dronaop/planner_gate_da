# Detailed Study PDF Authoring Guide

Use this guide when creating or updating a study-notes PDF in this repository. The goal is to make the material accurate, teachable, easy to revise, and readable on screen or on paper.

## 1. Understand the request and the source material

- Identify the exact topic, lecture range, audience, language, and intended depth before writing.
- Read the existing notes and inspect the actual annotated lecture PDFs. Treat handwritten marks, worked examples, warnings, and question patterns as useful signals about what the instructor emphasizes.
- Check the references cited by the instructor when they help explain a derivation or confirm a definition. Prefer the cited source over a generic web summary.
- Keep a short source list while researching: document title, lecture or page, URL if available, and which claims or examples it supports.
- Separate required syllabus material from useful extensions. Label extensions clearly so readers know what they are expected to learn.
- Do not call a document “complete” unless its coverage matches the stated lecture range. State important exclusions, such as kernels or multiclass methods, when they are outside scope.

## 2. Build the explanation before laying out pages

Use a teaching order that moves from intuition to formal work:

1. State the problem and give a small, plain-language picture of it.
2. Define the objects and notation before using them in equations.
3. Explain what each equation means and why it follows from the previous step.
4. Show the derivation in small steps. Do not jump from a primal objective to a dual objective without showing the substitutions or conditions used.
5. Work at least one example all the way through. Show intermediate values, checks, and the final interpretation.
6. Explain edge cases and common exam traps next to the rule they qualify.
7. End with a concise formula map, problem-solving sequence, or revision checklist.

For optimization topics, state the objective, constraints, variable domains, and the meaning of each parameter. Distinguish assumptions from conclusions. If an example uses a candidate model only to illustrate a definition, say that it is not a solved optimum.

Before designing pages, make a coverage table for the requested lecture range. For each topic, record the source lecture or slide, the explanation to write, the example or question pattern to include, and whether it has been checked. This makes omissions visible before the PDF is exported.

## 3. Write Hinglish explanations consistently

- Keep the requested notes language consistent. For Hinglish notes, use clear Roman-script Hindi for explanations and retain standard English technical terms where students will see them in lectures or exams.
- Explain a technical term in plain Hinglish the first time it appears, then use the same term consistently. Do not switch between several translations for one concept.
- Write short, natural sentences. Avoid word-for-word translations that sound unnatural, and do not assume that a formula explains itself.
- Keep equations and standard symbols intact while explaining their meaning in words. For example, state what a margin score means before using it to classify a point.
- Use the same voice throughout: friendly and direct, but still precise enough for exam preparation.
- Read paragraphs aloud or review them as a student would. If a sentence requires rereading to understand, rewrite it.

## 4. Make notation natural and readable

- Avoid code-like math such as `x_i`, `w^T`, `alpha_i`, or `sum_i` in the finished PDF. Use readable mathematical notation such as *xᵢ*, *wᵀ*, *αᵢ*, and *∑ᵢ*, or proper typeset subscripts and superscripts.
- In ReportLab paragraphs, use `<sub>...</sub>` and `<super>...</super>` where those tags render more reliably than Unicode modifier characters.
- Use Greek symbols consistently and define each one the first time it appears. Do not switch between spellings such as `alpha_i` and `αᵢ` in the same document.
- Explain unfamiliar notation in words. For example, define the signed margin score before using it in a slack-variable table.
- Keep equations short enough to read at normal zoom. Break long equations across lines or introduce them in stages.
- Choose a font with the required glyphs. Render-check Greek letters, arrows, inequality signs, subscripts, superscripts, and accented text; a missing glyph can appear as an empty box.
- Use consistent conventions for labels, indices, vector notation, transposes, norms, and averages. Check that every formula uses the same convention.
- Never run broad, unguarded text replacements on a document to convert notation. A replacement such as `mu` to `μ` can corrupt ordinary words such as “maximum” or “multiplier.” Replace only a known math token, preferably in a structured equation field, then inspect the diff and extracted PDF text for accidental changes.
- After formatting equations, search the exported text for code-like leftovers such as `_i`, `^T`, and `sum_i`, as well as Greek letters embedded inside ordinary words.

## 5. Design pages for studying

- Use a clear hierarchy: document title, section headings, smaller subheadings, body text, equations, examples, and callout boxes.
- Keep body text comfortably readable at normal zoom. Avoid shrinking a whole page to fit one long table or derivation.
- Give each page one main idea. Use explicit page breaks when a new section should start on a fresh page, and remove duplicate breaks that create blank pages.
- Use diagrams only when they explain a relationship. Label axes, boundaries, margins, data classes, and important points directly.
- When the provided annotated lecture notes contain a useful instructor diagram, tree, or flowchart, include that visual near its explanation when the user wants source-based notes. Preserve the meaningful handwritten annotations, add a short Hinglish caption telling the reader what to notice, and cite the lecture and slide/page. Recreate it only when the original is unreadable or a fresh diagram will explain it more clearly.
- Keep tables compact but readable. Use short column headings, adequate padding, and repeat the header row when a table spans pages.
- Use consistent margins, colors, spacing, headers, footers, and page numbers. Check that footers do not collide with content.
- Avoid dense walls of text. Use short paragraphs, numbered derivation steps, and small examples.
- Make the PDF useful in grayscale as well as color: do not rely on color alone to distinguish classes or states.

## 6. Handle sources and references carefully

- Attribute borrowed definitions, diagrams, examples, or derivation structure. Add citations close to the relevant material and list references at the end.
- Prefer the instructor’s cited sources when they are relevant, and verify that each link opens the intended document.
- Preserve meaningful source details such as lecture title, author or institution, page or slide number, and a stable URL.
- Do not paste long passages from a source. Explain the idea in your own words and quote only when a short quotation is necessary.
- Make links clickable in the PDF and confirm that they remain clickable after export.

## 7. Generate and organize the PDF

- Use ReportLab for new PDFs and a PDF reader such as PyMuPDF or `pdfplumber` to inspect existing files. Use `pypdf` for page-level PDF operations when needed.
- Before editing, preserve the source PDF or ensure the output can be regenerated. Use temporary files for drafts and intermediate renders.
- Follow the project’s output convention. Keep a stable, descriptive filename. If updating an existing notes PDF, write to the requested notes path; otherwise, put generated deliverables in the project’s designated output folder.
- Keep reusable generation scripts separate from the final PDF, and do not leave scratch images or temporary PDFs mixed into the notes collection.
- If the PDF authoring skill is active, follow its artifact-operation marker instructions before the first authoring command.

## 8. Verify the exported file before sharing

Always inspect the final PDF, not just the source script.

- Reopen the exported file and confirm that it is a valid PDF with the expected page count.
- Extract text from every page. Check that pages contain the expected headings and that important equations, table labels, and references are searchable.
- Proofread the extracted text for language mistakes and accidental corruption, not just missing pages. Search for leftover placeholders, raw underscores, unexpected Greek letters inside words, broken ligatures, and missing-glyph characters.
- Render every page to an image and visually inspect the full document. Do not inspect only the first page or a single sample page.
- Look specifically for blank pages, clipped text, crowded formulas, broken line wraps, overlapping labels, tiny tables, missing symbols, unreadable diagrams, and inconsistent page numbers.
- Check that every cited hyperlink points to the intended source.
- Make a final correction pass, regenerate, and inspect the changed pages again. Do not deliver an intermediate render.

## 9. Detailed-notes coverage checklist

Before calling a study PDF detailed or complete, confirm that it contains the relevant items below. Not every topic needs every item; omit an item only when it does not fit the requested scope.

- **Orientation:** topic, audience, prerequisites, lecture range, and a short roadmap.
- **Intuition:** a plain-language explanation or diagram that gives the reader a mental model.
- **Definitions:** important terms, assumptions, variables, labels, units, and notation.
- **Derivations:** intermediate steps, the reason each step is valid, and the conditions under which it applies.
- **Examples:** at least one fully worked representative example with intermediate calculations and a final check. Include a second example for a substantially different case when the topic requires it.
- **Cases and edge conditions:** boundary cases, parameter effects, exceptions, and how to interpret each region or outcome.
- **Exam use:** recurring question patterns, common traps, and a repeatable solve-this-question sequence.
- **Revision:** a compact formula summary, concept map, or quick checklist that agrees with the detailed explanation.
- **Scope and sources:** topics intentionally left for another lecture and references used to build or verify the notes.

## 10. Final handoff

In the handoff, state where the PDF was saved, what changed, and what was checked. Mention any real scope limits, such as a lecture topic that the source material did not cover. Keep the summary short enough that the reader can quickly find and use the document.
