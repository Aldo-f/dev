# AGENTS.md — MkDocs Template

Python MkDocs theme/plugin template with custom hooks for multirepo documentation sites. ~47 Python source files.

## STRUCTURE
```
.
├── mkdocs_pivot_table/   # Pivot table plugin package
├── hooks/                # MkDocs live hooks (run on each build)
│   ├── lightbox.py
│   ├── slugmap.py
│   ├── projects_from_nav_repos.py
│   ├── chat.py
│   ├── blanky.py
│   ├── dynamic_repo.py
│   ├── socialmedia.py
│   ├── build_info.py
│   ├── related_posts.py
│   ├── about_org_table.py
│   └── mermaid_entities.py
├── overrides/            # Jinja2 template overrides
├── plugins/              # Additional MkDocs plugins
├── pyproject.toml        # Package config + dependencies
└── tests/                # Plugin tests
```

## WHERE TO LOOK
| Task | Location |
|------|----------|
| Hook logic | hooks/ — each hook is a standalone Python module |
| Theme overrides | overrides/ — Jinja2 templates extending the base theme |
| Plugin source | mkdocs_pivot_table/ and mkdocs_raw_markdown/ |
| Config | mkdocs.yml (not in repo — generated or external) |

## CONVENTIONS
- Python 3.11+, uv for dependency management
- Hooks implement the MkDocs `on_page_markdown` / `on_config` lifecycle
- Each hook is independent — don't create cross-hook dependencies
- Templates use Jinja2 with the MkDocs theme context
- The `blanky` dependency handles external link opening

## ANTI-PATTERNS
- Don't add heavy dependencies — MkDocs plugins should be lightweight
- Don't mutate the MkDocs config object in unexpected ways
- Don't use synchronous HTTP calls in hooks — they block the build

## COMMANDS
```bash
uv run mkdocs build          # build the docs site
uv run mkdocs serve          # dev server with live reload
uv run pytest tests/         # run tests
```
