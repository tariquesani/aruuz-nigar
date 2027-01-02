# AGENTS.md

## Repository-specific Codex instructions.

When creating worktrees for this repository, place them under:

`~/Projects/aruuz/worktrees/<task-name>`

Do not create worktrees under:

`~/.codex/worktrees`

Prefer descriptive task names for worktree folders, such as:

- `feature-login`
- `fix-auth-timeout`
- `refactor-parser`

## Package boundary

`aruuz/` is the installable library. Keep it free of frontend and presentation code.

Allowed in `aruuz/`:

- scansion, meters, rhyme, and dictionary lookup
- `aruuz/database/*.db`
- `aruuz/database/*.pkl`
- `aruuz/database/*.json`

Keep outside `aruuz/`:

- Flask/UI, Studio, brand assets, and HTML/JS/CSS in `nigar/`
- corpus browsers, poet indexes, atlas views, and feedback forms
- presentation helpers such as taqti display and word notes
- corpus JSON, runtime caches, and feedback logs

`pyproject.toml` packages `aruuz` and its subpackages, so any module placed under `aruuz/` is installed with the library. Desktop builds also bundle the whole `aruuz/` folder.

Do not write runtime files into the package directory.
