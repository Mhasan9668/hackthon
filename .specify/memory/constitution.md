# AI-Native Unified Book Constitution

## Core Principles

### I. Specification-First Development
All content and code must originate from written specifications before implementation begins. No development work occurs without a corresponding spec that defines requirements, acceptance criteria, and validation methods. This ensures deterministic, auditable AI outputs and prevents undocumented assumptions.

### II. AI as Collaborative Author
AI serves as a collaborative partner in the authoring process, not an autonomous agent. Human oversight is maintained throughout content creation, with clear separation between content, specifications, and runtime artifacts. All AI contributions are versioned and traceable.

### III. Content Integrity and Grounding
All RAG responses must be strictly grounded in indexed book content only. No hallucinated content outside indexed sources is permitted. Selected-text queries must limit context to user-provided text, with clear refusal behavior when context is insufficient.

### IV. Security and Context Isolation
Security and context isolation are designed by default. The architecture enforces strict boundaries between frontend, backend, and data stores. No direct frontend access to databases or vector stores is allowed, maintaining secure separation of concerns.

### V. Deterministic and Auditable Outputs
All prompts, specifications, and outputs must be versioned and traceable through the development lifecycle. The project must remain understandable, extendable, and auditable via specifications alone, ensuring reproducible builds and transparent decision-making.

### VI. Modular and Maintainable Architecture
Technical content follows modular structure aligned with book chapters. The system maintains clear separation of concerns between frontend (Docusaurus), backend (FastAPI), AI layer (OpenAI Agents), and data stores (Qdrant, Neon Postgres).

## Technical Standards

### Technology Stack Requirements
- Frontend: Docusaurus (static, GitHub Pages compatible)
- Backend: FastAPI
- AI Layer: OpenAI Agents / ChatKit SDKs
- Vector Store: Qdrant Cloud (Free Tier)
- Database: Neon Serverless Postgres
- No direct frontend access to databases or vector stores

### Content Quality Standards
- Technical, instructional tone maintained throughout
- All examples must be conceptually correct and reproducible
- Content must be modular and aligned with book chapter structure
- No undocumented assumptions or hidden logic allowed

### RAG System Constraints
- Full-book vs selected-text modes must be explicitly enforced
- Responses must cite source material when possible
- System must gracefully handle insufficient context scenarios
- Content grounding verification required for all responses

## Development Workflow

### Specification Process
- All features begin with written specifications in the specs/ directory
- Specifications include clear acceptance criteria and validation methods
- Implementation strictly follows specification without deviation
- Changes to implementation require specification updates first

### Quality Assurance
- All code changes must pass automated tests
- Content accuracy verified against specifications
- RAG functionality tested with ground-truth datasets
- Deployment pipeline includes security and content integrity checks

### Review Process
- Specifications reviewed before implementation begins
- Code reviews verify compliance with architectural constraints
- Content accuracy validated by subject matter experts
- RAG behavior tested against edge cases and security concerns

## Governance

The constitution supersedes all other development practices and architectural decisions. Amendments require formal documentation, stakeholder approval, and migration planning. All pull requests and code reviews must verify compliance with constitutional principles. Complexity must be justified with clear benefits that outweigh maintenance overhead.

**Version**: 1.0.0 | **Ratified**: 2026-02-04 | **Last Amended**: 2026-02-04
