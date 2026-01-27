# WE Agent Runtime - Knowledge Base

This folder (`kb/`) is where you place your local documentation files (`.md` or `.txt`).

The agent uses TF-IDF retrieval to search these documents and cite them in responses.

## Example Usage

Place your docs here:

```
kb/
  ├── SETUP.md          # Setup guide
  ├── ARCHITECTURE.md   # System design
  ├── API.md           # API documentation
  └── CHANGELOG.md     # Changes
```

Then ask the agent:

```
POST /ask
{
  "message": "Search my docs for 'optimize' and summarize with citations."
}
```

The agent will:
1. Search `kb/` for relevant chunks
2. Return results with stable citations like `[1] ARCHITECTURE.md#chunk5`
3. Integrate them into its response

## Adding Docs

- Copy any `.md` or `.txt` file into this directory
- The agent automatically indexes them on first search (or on `/docs/rebuild`)
- Citations are deterministic: same query → same chunk ordering

## Knowledge Base Indexing

The LocalKB uses:
- **TF-IDF** with smooth IDF: `log((1+N)/(1+df[w])) + 1`
- **Cosine similarity** on normalized vectors
- **Chunk overlap** to preserve context (default: 120 chars)
- **Vocab deduplication** for fast retrieval

No external indices needed—all in-memory NumPy.
