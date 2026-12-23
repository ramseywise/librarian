# 0004: Ranking is one ordered list of steps over small modules

Date: 2026-12-23. Status: accepted.

## Context

`retrieval/ranking.py` held candidate selection, the text and cosine blend, the section signal and typed-edge
expansion in one file, with the experiment switches read throughout.

## Decision

Each step has a module (`candidates`, `blend`, `section_signal`, `expansion`) with no knowledge of the experiment
switch. `ranking.py` reads the switches, calls the steps in order, and re-exports the old names. Nothing about the
ranking itself was meant to change, and a change to it must clear all six `make eval-gate` arms.

## What was not decided

No new ranking signal, no vector database, no second retrieval path. Backlinks stay out of ranking.
