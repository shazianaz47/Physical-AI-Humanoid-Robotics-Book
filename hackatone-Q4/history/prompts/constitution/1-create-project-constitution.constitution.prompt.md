---
id: "1"
title: "Create Project Constitution"
stage: "constitution"
date_iso: "2025-12-11"
surface: "agent"
model: "Claude Sonnet 4"
feature: "none"
branch: "main"
user: "user"
command: "/sp.constitution"
labels: ["constitution", "setup", "project-governance"]
spec: null
ticket: null
adr: null
pr: null
files_yaml:
  - ".specify/memory/constitution.md"
  - "history/prompts/constitution/1-create-project-constitution.constitution.prompt.md"
tests_yaml: []
links: []
outcome: "Successfully created the project constitution for AI-Native Spec-Driven Book Creation project with core principles and governance structure."
evaluation: "The constitution was successfully generated with all requested principles and requirements. The file was validated to have proper structure, no remaining placeholders, and consistent formatting."
---

# Prompt History Record: Create Project Constitution

## User Prompt

```
/sp.constitution Project Title:
AI-Native Spec-Driven Book Creation Using Docusaurus, Spec-Kit Plus & Claude Code

Core Principles

Simplicity

Accuracy

Minimalism

Academic Clarity & Accessibility

Fast builds

Free tier architecture

RAG answers ONLY from book text

All instructions, examples, CLI commands, workflows, and code must be reproducible by any developer using Docusaurus + GitHub Pages.

Key Standards
1. Sources & Verification

Docusaurus textbook

RAG chatbot (Qdrant + Neon +FastAPI )

Official documentation (OpenAI, GitHub, Docusaurus, React)

Academic blogs with citations

Research repositories and conference papers

Every factual claim must be traceable to a source.

2. Writing & Structure

APA citation format

Writing clarity target: Flesch-Kincaid Grade 10–12

Each chapter must include:

Learning Objectives

Core Concepts

Step-by-Step Implementation

Linking/Navigation (Docusaurus style)

Examples and illustrations

References section

3. Book must be built and deployed using:

Docusaurus for Documentation

GitHub Pages

Markdown + MDX modules

Constraints:

No heavy GPU usage
Minimal embedding

File Format Output:

Docusaurus website build

Accurate chatbot

Full GitHub repository structure and smooth Github Pages deployment

Success Criteria

✔ Book compiles successfully in Docusaurus locally & on GitHub Pages

✔ Smooth navigation structure: Sidebar, edit-this-page links, TOC

✔ All commands, tools, and examples tested & reproducible

✔ Clean UI

✔ Accurate chatbot
```

## Assistant Response

Created the project constitution for "AI-Native Spec-Driven Book Creation" with the following elements:

- Core Principles: Simplicity, Accuracy, Minimalism, Academic Clarity & Accessibility, Fast builds, Free tier architecture, RAG answers ONLY from book text
- Technology Stack Requirements: Docusaurus, GitHub Pages, Markdown + MDX modules, Qdrant + Neon + FastAPI for RAG
- Sources & Verification standards: All claims must be traceable to reliable sources
- Writing & Structure requirements: APA format, Flesch-Kincaid Grade 10-12, structured chapters
- Constraints: No heavy GPU usage, minimal embeddings
- Success Criteria: Successful compilation, smooth navigation, reproducible examples, clean UI, accurate chatbot

The constitution was saved to `.specify/memory/constitution.md` with version 1.0.0, ratified on 2025-12-11.