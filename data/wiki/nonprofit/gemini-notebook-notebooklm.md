---
title: Gemini Notebook (NotebookLM)
aliases: [NotebookLM, Gemini Notebook]
tags: [nonprofit, reference]
summary: Google's AI notebook that answers from sources you add, with passage citations, and turns them into audio, reports and other formats, with starter tips, limits and what to verify.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-blog-google-innovation-and-ai-products-notebooklm-beginner-t-a3178eb3.md
  - data/raw/web/2027-01-02-learnprompting-org-blog-notebooklm-guide-85fb0a54.md
  - data/raw/web/2027-01-02-www-datacamp-com-tutorial-notebooklm-24260431.md
  - data/raw/web/2027-01-02-blog-google-innovation-and-ai-products-gemini-notebook-noteb-f8da2c94.md
---

# Gemini Notebook (NotebookLM)

A research notebook from Google. You create a notebook for a topic or project, add sources, ask questions about them and turn them into other formats. Answers carry citations that open the passage they came from. None of the four sources behind this page is written for nonprofits.

Google announced the rename in its own post: "Today, we’re renaming NotebookLM to Gemini Notebook." DataCamp's tutorial dates it to July 16, 2026 (the captured text of Google's post, read 2027-01-02, carries no date) and adds that the interface was redesigned and the old web address redirects to the new one. Google's beginner-tips blog post and the Learn Prompting guide use the old name and describe an earlier version (Gemini 1.5 and 2.0 models). Where they differ from DataCamp on the interface or features, the DataCamp account is the later one.

## What Google's rename post says

Everything here is Google on its own product (Google's rename announcement, self-reported), as captured 2027-01-02.

- **Still its own product.** It "remains a standalone product focused on being your premier research tool", and will also do more inside the Gemini app and Google Search.
- **Code execution.** Google said it had started giving every notebook "a secure cloud computer", so it can write and run code to analyze your sources. At the announcement this was available to Google AI Ultra users and to Workspace business customers with "AI Ultra Access and AI Expanded Access", with all Pro users on the web to follow "over the coming weeks".
- **Gemini app and Search.** Notebooks could already be opened and created in the Gemini app, with full syncing between it and Gemini Notebook. Bringing them into AI Mode in Search was announced as coming "soon".
- **History and reach.** It was introduced at Google I/O 2023 as Project Tailwind, and Google says more than 30 million people and over 600,000 organizations use it.

## Grounding and its limits

- **Web and Drive are on by default.** DataCamp says the chat can also reach the web and your Google Drive. For answers from your sources only, open the sliders icon beside the chat bar and switch off both.
- **Citations are for checking.** The app itself warns that AI output is not always right. Click through to the source, especially for complex data or sensitive topics (DataCamp).
- **Bad sources give bad answers.** It treats fictional sources the same as true ones (DataCamp).
- **Saved notes become sources.** A saved chat answer appears as a note in the Sources panel and can feed later answers, so generated text can end up supporting further generated text. Untick a note to leave it out (DataCamp).
- **Drive copies can go stale.** The Learn Prompting guide, describing the earlier version, says changes to an original Drive file are not picked up until you sync by hand.

In one DataCamp test on the "National Assessment of Educational Progress (NAEP) 2022 Mathematics Report Card", asking for a haiku about the problem and solutions got the reply that the report proposes no solutions, with an offer to search the web. That is a single example, not a measure of how often it declines.

## Getting started

Sign in with a Google account, choose "New notebook", then "Add sources". The current layout has three panels: Sources, chat and Studio (DataCamp).

Google's beginner-tips post passes on tips from Steven Johnson, who works on the product (vendor advice, self-reported):

1. Load your 10 most recent documents into one notebook, even if unrelated, and ask questions to see what it can do.
2. Keep one general "everything" notebook for material you use most days, plus separate notebooks per topic or project.
3. Use it to pull together material scattered across folders, tabs and documents.
4. Start from the suggested questions if you do not know what to ask.
5. Try several output formats, for your own learning and for presenting to others.
6. At the end of a long chat, ask for a summary of the key points as one note, so you can pick up later.

DataCamp adds: choose relevant and reliable sources, ask specific questions, and vary the prompt (for example, compare two documents or two policies, or list pros and cons of the options).

## Sources and limits

| Item | Reported value | Who says it |
|---|---|---|
| Sources per notebook | 50 on a free account; paid Google AI plans raise it | DataCamp; the Learn Prompting author saw a default of 50 and 300 with paid capacity |
| Size per source | 500,000 words, or 200MB for an uploaded file | DataCamp |
| Total words per notebook | Up to 25 million across 50 sources (earlier version) | Google beginner-tips post (self-reported) |
| Accepted | PDF, Word, PowerPoint, text, Markdown, CSV, ePub, images, audio, websites, public YouTube videos, Google Docs, Slides and Sheets, Play Books (text only), pasted text | DataCamp |
| Not accepted | Excel files (convert to Sheets or CSV); paywalled articles | DataCamp |
| Websites | Only visible text is imported | DataCamp |

Sources can also be found from inside the notebook with a web search (Fast Research or Deep Research). DataCamp says the tool is free to start and paid plans raise usage limits; Google AI Pro and Ultra subscribers also get a cloud computer that lets a notebook write and run code on their sources.

## Outputs

| Output | What it is |
|---|---|
| Audio Overview | Two AI hosts discuss the key points; not a reading of the text. Formats: Deep Dive, Brief, Immersive (beta). You set language, length, which sources to use and a focus |
| Interactive mode | Ask the hosts questions while they talk |
| Video Overview | The sources as an explainer video |
| Reports | Briefing Doc, Study Guide, Blog Post or a format you describe; replaced the earlier FAQ, Study Guide and Briefing Doc buttons |
| Other Studio items | Slide Deck, Mind Map, Flashcards, Quiz, Infographic, Sites, Comics |

The hosts choose what seems most important unless you give a focus, so an Audio Overview does not cover everything. In DataCamp's run, a default-length English Deep Dive on the assessment report came out at 11 minutes 44 seconds.

Uses named by Learn Prompting include asking meeting notes for the budget discussion, searching a set of research papers for a topic and getting titles or angles for a draft. DataCamp also suggests drafting a proposal or a short email from the documents.

## Privacy

Google's beginner-tips post says "your private information is never shared or used to train the model" (self-reported). DataCamp likewise describes it as not training a model on your files, without showing an independent check. The four sources say nothing about retention, who in an organization can see a notebook or admin controls, so they are not enough to decide whether donor or client data may go in. That is a question for the organization's [[Nonprofit AI Use Policy]].

## Open questions

- Do the training statement and the file limits hold for every account type? The sources do not separate personal, workplace and nonprofit accounts.

## See Also
- [[Researching And Writing With AI For Nonprofits]] — related (research and drafting with your own documents as context)
- [[Rolling Out AI Across A Nonprofit Team]] — related (team adoption, written for Claude)
- [[Nonprofit Data Handling With AI]] — related (what data may go into an AI tool; covers Claude only)
