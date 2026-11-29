<!--
Sync Impact Report:
- Version change: 0.0.0 (unratified template) → 1.0.0
- List of modified principles:
  - [PRINCIPLE_1_NAME] → I. Data Science Rigor & Reproducibility (NON-NEGOTIABLE)
  - [PRINCIPLE_2_NAME] → II. Clean Code & Modular Architecture
  - [PRINCIPLE_3_NAME] → III. Python & R Standards and Idiomatic Engineering
  - [PRINCIPLE_4_NAME] → IV. Purposeful Data Visualization & Integrity
  - [PRINCIPLE_5_NAME] → V. Strict Git Discipline & Explicit Staging (NON-NEGOTIABLE)
- Added sections:
  - Data & Architectural Constraints (Section 2)
  - Development Workflow & Quality Gates (Section 3)
- Removed sections: None
- Follow-up TODOs: None
-->

# New York Airbnb Constitution

## Core Principles

### I. Data Science Rigor & Reproducibility (NON-NEGOTIABLE)
All data transformations, feature engineering pipelines, statistical analyses, and model runs MUST be deterministic and reproducible. Developers MUST set explicit random seeds for any stochastic operation (splits, initializations, resamplings, cross-validations). Data leakage between training, validation, and test partitions is strictly forbidden; all feature transformers and scalers MUST be fit solely on training data. Data inputs, pipeline configurations, and intermediate/final outputs MUST be tracked with reproducible parameters and versioned definitions. Experiments MUST define an explicit baseline metric, hypothesis, and objective evaluation criteria before drawing conclusions.

### II. Clean Code & Modular Architecture
System architecture MUST enforce clean boundaries and high cohesion. Core domain logic, feature transformations, statistical modeling, data ingestion, and presentation layers MUST be strictly separated. Code MUST prioritize pure functions, clear boundaries, and single-responsibility components. Jupyter notebooks are exploratory and presentation artifacts only; no production pipeline or business logic may live solely inside a notebook. Reusable logic, data loaders, feature extractors, and model wrappers MUST be extracted into modular packages under `src/` with clear contracts, minimal side effects, and comprehensive test coverage.

### III. Python & R Standards and Idiomatic Engineering
Codebases MUST adhere to idiomatic language best practices for Python and R:
- **Python**: Follow PEP 8 and modern Python practices. Format with `black` / `ruff`, sort imports with `isort` / `ruff`, and enforce type annotations verified by `mypy`. Leverage vectorized computing (`numpy`, `pandas`) rather than imperative loops. All public functions, classes, and modules MUST include docstrings documenting parameters, return values, and exceptions. Dependency management MUST be pinned and locked using modern tooling (`uv` / `pyproject.toml`).
- **R**: When R is utilized for specialized statistical analysis or visualization, follow Tidyverse style conventions and standard packaging practices. Prefer functional, vectorized operations over manual iterations. Dependencies MUST be captured and isolated using `renv`. Use explicit namespaces (`package::function`) to eliminate ambiguous function shadowing.

### IV. Purposeful Data Visualization & Integrity
Data visualizations MUST convey insights accurately, ethically, and with high visual clarity:
- **Data Integrity**: Axes MUST be labeled clearly with dimensions and units. Baseline zero MUST NOT be misleadingly truncated on bar charts. Dual axes that obscure relative scale MUST be avoided.
- **Visual Design**: Maximize the data-to-ink ratio (Edward Tufte principle). Eliminate chart junk, redundant grid lines, and decorative elements that do not inform the user.
- **Accessibility & Color**: Colormaps MUST be perceptually uniform and accessible to colorblind audiences (e.g., Viridis, Cividis, Plasma). Rainbow and high-saturation default palettes are forbidden for continuous scales.
- **Context & Hierarchy**: Every explanatory chart MUST feature a self-contained title communicating the key takeaway, informative subtitles, and direct data labeling where practical to reduce reliance on distant legends. Distinguish clearly between exploratory figures (fast discovery) and publication-ready explanatory visualizations.

### V. Strict Git Discipline & Explicit Staging (NON-NEGOTIABLE)
Git commits MUST represent intentional, isolated, and atomic units of change:
- **Explicit Staging**: Developers and automation tools MUST NEVER run `git add .` or `git add -A`. All file additions MUST be explicitly targeted by path (e.g., `git add src/pipeline.py tests/test_pipeline.py`) or staged interactively via `git add -p`.
- **Commit Messages**: Commits MUST follow conventional commit specifications (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`, `perf:`) with concise, imperative summaries.
- **Clean History & Safety**: Untracked cache directories, local notebook checkpoints (`.ipynb_checkpoints`), credential files, virtual environments, and raw data dumps MUST NEVER be committed. Commits MUST be self-contained and leave the repository in a passing, runnable state.

## Data & Architectural Constraints

- **Dependency & Environment Isolation**: All Python dependencies are governed by `pyproject.toml` and locked via `uv.lock`. Virtual environments MUST be isolated. No globally installed packages shall be assumed.
- **Data Governance & Privacy**: Raw datasets containing sensitive personal information, credentials, or proprietary identifiers MUST NOT be checked into version control. Intermediate data artifacts generated during processing MUST be stored in dedicated, git-ignored data cache paths.
- **Stateless Pipeline Stages**: Pipeline stages (clean, transform, feature, train, evaluate) MUST be stateless, idempotent, and executed via deterministic CLI or entry point interfaces.

## Development Workflow & Quality Gates

- **Quality Gates**: Every pull request or merge candidate MUST pass static analysis (`ruff`, `mypy`), automated unit and integration tests (`pytest`), and code formatting checks before acceptance.
- **Notebook Hygiene**: Notebooks MUST be executed end-to-end (Restart & Run All) with all cell outputs in a clean, reproducible state before review. Heavy computations in notebooks MUST be refactored into tested `src/` modules.
- **Peer Review & Reproducibility Verification**: Code reviews MUST verify adherence to reproducibility requirements (random seeds, split hygiene, parameter tracking) and visual integrity standards for any graphical deliverables.

## Governance

This Constitution is the authoritative governing document for the New York Airbnb project. All design specifications, implementation plans, code reviews, and automated agent workflows MUST conform to these principles. Proposed amendments to this constitution require:
1. An explicit description of the proposed change and its rationale.
2. A migration or alignment plan for existing code and artifacts.
3. An updated semantic version number (`MAJOR` for removals or redefinitions, `MINOR` for additions, `PATCH` for minor refinements).
4. Documentation in the Sync Impact Report at the head of this file.

**Version**: 1.0.0 | **Ratified**: 2026-11-29 | **Last Amended**: 2026-11-29
