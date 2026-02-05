---
id: 1
title: Update Project Constitution
stage: constitution
date: 2026-02-04
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: claude
command: /sp.constitution
labels: [constitution, spec-driven-development, ai-book]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
---

## Prompt

```
/sp.constitution

Project: AI-Native Unified Book with Embedded RAG Chatbot

Objective:
Design, author, and deploy an AI-native technical book using spec-driven development, published with Docusaurus on GitHub Pages, and enhanced with an embedded Retrieval-Augmented Generation (RAG) chatbot.

Core Principles:
- Specification-first development (no content or code without a spec)
- AI as a collaborative author, not an autonomous agent
- Clear separation of content, specs, and runtime artifacts
- Deterministic, auditable AI outputs
- Security and context isolation by design

Key Standards:
- All book content must originate from Spec-Kit Plus specifications
- Docusaurus content must be Markdown/MDX and static-deployable
- RAG responses must be grounded in indexed book content only
- Selected-text queries must strictly limit context to user-provided text
- Prompts, specs, and outputs must be versioned and traceable

Architecture Constraints:
- Frontend: Docusaurus (static, GitHub Pages compatible)
- Backend: FastAPI
- AI Layer: OpenAI Agents / ChatKit SDKs
- Vector Store: Qdrant Cloud (Free Tier)
- Database: Neon Serverless Postgres
- No direct frontend access to databases or vector stores

Content Constraints:
- Technical, instructional tone
- Modular structure aligned with book chapters
- No undocumented assumptions or hidden logic
- All examples must be conceptually correct and reproducible

RAG Constraints:
- No hallucinated content outside indexed sources
- Explicit enforcement of full-book vs selected-text modes
- Clear refusal behavior when context is insufficient

Success Criteria:
- Book is fully authored and deployed on GitHub Pages
- Embedded chatbot answers questions accurately about book content
- Selected-text queries are answered using only that text
- All features trace back to written specifications
- Project can be understood, extended, and audited via specs alone
```

## Response snapshot

Updated the project constitution file at `.specify/memory/constitution.md` to reflect the core principles, technical standards, and governance requirements for the AI-Native Unified Book project. The new constitution establishes specification-first development, AI collaboration, content integrity, security, and auditability as foundational principles.

## Outcome

- ✅ Impact: Updated project constitution with comprehensive principles and standards
- 🧪 Tests: N/A (documentation update)
- 📁 Files: Modified .specify/memory/constitution.md
- 🔁 Next prompts: Continue with spec-driven development workflow
- 🧠 Reflection: Constitution now properly reflects project goals and constraints

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin feature specification process