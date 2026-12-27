# Transcript Cleaning (auto-captions, subtitle files, unpunctuated meeting text)

Adapted from second-brain-os (MIT). Do this before Step 1, because pages compiled from caption dumps are noticeably worse.

Clean, never summarise: nothing is cut. Add punctuation and paragraphs, label speakers, fix mangled technical terms, keep a timestamp every few minutes, and propose split points when the recording covers separate topics. Keep filler that carries meaning, such as hedging or a speaker correcting themselves. List anything you could not resolve rather than guessing. If it is too garbled to clean reliably, say so and do not produce a plausible reconstruction.

Write the cleaned copy as a **new** dated file in the same `data/raw/` subdirectory and leave the original alone. Compile the cleaned file.
