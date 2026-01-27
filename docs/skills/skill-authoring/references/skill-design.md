# Skill Design Reference

## Anatomy of a Skill
Every skill consists of a required `SKILL.md` file and optional bundled resources:

skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter metadata (required)
│   │   ├── name: (required)
│   │   └── description: (required)
│   └── Markdown instructions (required)
└── Bundled Resources (optional)
    ├── scripts/          - Executable code (Python/Bash/etc.)
    ├── references/       - Documentation to load as needed
    └── assets/           - Output resources (templates, icons, fonts, etc.)

## SKILL.md
Frontmatter rules:
- Use YAML
- Only include `name` and `description`
- Do not add other fields

Body rules:
- Use imperative voice
- Keep it short; link to references for deeper details
- Prefer workflow steps + selection guidance

## Bundled resources
### scripts/
When to include:
- Repeated code is being rewritten often
- Deterministic reliability is needed

Benefits:
- Token efficient
- Deterministic behavior
- Can be executed without loading large docs into context

### references/
Use for:
- Schemas
- APIs
- Policies
- Variant-specific patterns
- Large examples

Best practices:
- Keep references one level deep from SKILL.md
- Add a mini table of contents for long references (>100 lines)
- Avoid duplicating info between SKILL.md and references

### assets/
Use for:
- Templates
- Brand resources
- Boilerplate projects
- Fonts/icons used in outputs

Do not use assets for reference docs; those belong in references/.

## What not to include
Do not add auxiliary docs like:
- README.md
- INSTALLATION_GUIDE.md
- QUICK_REFERENCE.md
- CHANGELOG.md

Only include files that directly support skill functionality.

## Progressive disclosure
Skills load in layers:
1) Metadata: name + description (always)
2) SKILL.md body (when triggered)
3) Bundled resources (only when needed)

Keep SKILL.md short; move variants and deep details to references.

## Skill creation process
1. Understand the skill with concrete examples
2. Plan reusable contents (scripts/references/assets)
3. Initialize the skill directory
4. Implement resources + write SKILL.md
5. Package the skill
6. Iterate based on real usage

## Skill naming
- Use lowercase letters, digits, hyphens only
- Prefer short, verb-led phrases
- Keep under 64 characters
