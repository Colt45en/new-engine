# World Engine Model Integration Guide

How to wire your **real WE-v1 model** into the HTTP server.

---

## What We Have

**we_server/app.py** comes with:

✅ Deterministic **stub mode** (zeros) - works without model  
✅ Ready-to-import **WorldEngineTG_GAT** class  
✅ Safe endpoint that accepts empty edges, multiple devices, etc.  

**Your job**: Make `world_engine_tg_gat.WorldEngineTG_GAT` importable.

---

## Step 1: Locate Your WE Code

### Option A: WE is in same project (sibling folder)

```
new-engine/
  ├── we_server/
  ├── ollama_we_agent/
  └── world_engine/          ← your WE code
      └── world_engine_tg_gat.py
```

**Solution**: Add to path:

```bash
cd we_server
export PYTHONPATH=$PYTHONPATH:..
python app.py
```

### Option B: WE is in separate repo

```bash
# Clone/navigate to WE repo
git clone <your-we-repo>
cd world_engine

# Install editable so we_server can import
pip install -e .
```

Then from we_server:

```bash
cd ../we_server
pip install -r requirements.txt  # includes the editable install
uvicorn app:app --port 8081
```

### Option C: WE is installed via pip

If WE is published on PyPI:

```bash
pip install world-engine  # (or whatever package name)
```

Then app.py just imports it.

---

## Step 2: Verify Import Works

Test the import independently:

```bash
python -c "from world_engine_tg_gat import WorldEngineTG_GAT; print('✅ Imported successfully')"
```

If this fails, your PYTHONPATH or install isn't correct.

---

## Step 3: Update app.py (if needed)

### If your module/class name differs

Edit **app.py line 15**:

```python
# BEFORE:
try:
    from world_engine_tg_gat import WorldEngineTG_GAT  # type: ignore
except Exception:
    WorldEngineTG_GAT = None

# AFTER (example):
try:
    from my_we_package.models import WEModel as WorldEngineTG_GAT  # type: ignore
except Exception:
    WorldEngineTG_GAT = None
```

### If your model init signature differs

Edit `_load_model()` function around line 74:

```python
def _load_model(req: WEEncodeRequest):
    if WorldEngineTG_GAT is None:
        return None
    
    # BEFORE:
    m = WorldEngineTG_GAT(
        vocab_size=req.vocab_size,
        d_model=req.d_model,
        k_feats=req.k_feats,
        n_pos=req.n_pos,
        n_rels=req.n_rels,
    )
    
    # AFTER (if your init is different):
    m = WorldEngineTG_GAT(
        vocab_size=req.vocab_size,
        hidden_dim=req.d_model,        # if you call it hidden_dim
        # ... match your __init__ signature exactly
    )
    m.eval()
    return m
```

### If your forward() signature differs

Edit the `/we/encode` endpoint around line 142:

```python
with torch.no_grad():
    # BEFORE:
    out = model(tok, pos, feat, lengths, ei, et)
    
    # AFTER (if different):
    out = model.encode(tok, pos, feat, lengths)  # or whatever method
```

---

## Step 4: Check Model Output Shape

Your model's output must match this contract:

```python
# model(tok, pos, feat, lengths, ei, et) returns dict with:
{
    "z": torch.Tensor,              # shape [B, d_model]
    "feat_hat": torch.Tensor,       # shape [B, k_feats]
    "role_logits": torch.Tensor,    # shape [B, N, n_roles]
    "mask": torch.Tensor,           # shape [B, N] bool
}
```

If your model returns different keys/shapes:

```python
# In /we/encode, remap outputs:
with torch.no_grad():
    raw_out = model(tok, pos, feat, lengths, ei, et)

# Remap if needed:
out = {
    "z": raw_out["embeddings"],          # if you call it embeddings
    "feat_hat": raw_out["feat_recon"],   # if you call it feat_recon
    "role_logits": raw_out["logits"],    # etc.
    "mask": (torch.arange(N) < lengths.unsqueeze(1)).to(device),  # compute if missing
}
```

---

## Step 5: Verify Import & Run

Check version endpoint:

```bash
# Start server
uvicorn app:app --reload --port 8081

# In another terminal:
curl http://localhost:8081/we/version
```

**Before** (stub):
```json
{"version":"1.0","model":"WorldEngineTG_GAT","we_available":false,"device":"cpu"}
```

**After** (model loaded):
```json
{"version":"1.0","model":"WorldEngineTG_GAT","we_available":true,"device":"cuda"}
```

If `we_available` is still `false`:

1. Check import: `python -c "from world_engine_tg_gat import ..."`
2. Check exception: Add print in try/except
3. Verify PYTHONPATH

---

## Step 6: Test Encoding

Send a real request:

```bash
curl -X POST http://localhost:8081/we/encode \
  -H "Content-Type: application/json" \
  -d '{
    "tok_ids": [[1, 2, 3, 4, 5]],
    "pos_ids": [[0, 1, 2, 3, 4]],
    "feat_rows": [[[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]]],
    "lengths": [5],
    "vocab_size": 1000,
    "d_model": 256,
    "k_feats": 12,
    "n_pos": 20,
    "n_rels": 8,
    "device": "cpu"
  }'
```

**Good response** (real WE):
```json
{
  "z": [[-0.123, 0.456, ...]],
  "feat_hat": [[0.1, 0.2, ...]],
  "role_logits": [[[...], [...], [...]]],
  "mask": [[true, true, true, true, true]]
}
```

---

## Troubleshooting Integration

### "ImportError: No module named 'world_engine_tg_gat'"

**Fix**:

1. Is WE on PYTHONPATH?
   ```bash
   export PYTHONPATH=$PYTHONPATH:/path/to/we_code
   ```

2. Or install editable:
   ```bash
   pip install -e /path/to/we_repo
   ```

3. Test import:
   ```bash
   python -c "from world_engine_tg_gat import WorldEngineTG_GAT"
   ```

### "TypeError: forward() got unexpected keyword argument 'lengths'"

Your model's forward signature differs. Edit `_load_model()` or the encode endpoint to match your model.

### "Output keys don't match: got 'embeddings' not 'z'"

Remap in `/we/encode`:

```python
with torch.no_grad():
    raw = model(...)

out = {
    "z": raw["embeddings"],
    "feat_hat": raw.get("feat_hat", torch.zeros(...)),
    "role_logits": raw.get("role_logits", torch.zeros(...)),
    "mask": raw.get("mask", torch.ones(..., dtype=torch.bool)),
}
```

### "CUDA out of memory"

Device mismatch. Either:

1. Use CPU: `"device": "cpu"` in request
2. Reduce batch size: `tok_ids: [[...]]` (B=1 instead of larger)
3. Reduce sequence length: `pos_ids: [[0, 1, 2]]` (N=3 instead of larger)

### Model is slow

- First call loads model (~5-10s)
- Subsequent calls use cached model
- GPU is faster than CPU

---

## Integration Checklist

- [ ] WE code is on PYTHONPATH or installed
- [ ] `python -c "from world_engine_tg_gat import WorldEngineTG_GAT"` works
- [ ] app.py import line points to correct module/class
- [ ] Model `__init__` signature matches `_load_model()`
- [ ] Model forward() accepts (tok, pos, feat, lengths, ei, et)
- [ ] Model output dict has keys: z, feat_hat, role_logits, mask
- [ ] `curl http://localhost:8081/we/version` shows `we_available: true`
- [ ] Test request returns real embeddings (not all zeros)

---

## Full Example: My WE Code

Say your WE lives here:

```
new-engine/
  ├── world_engine/
  │   └── models.py          # has MyWEModel class
  └── we_server/
      └── app.py
```

### Step A: Update app.py

```python
# Line 15
try:
    from world_engine.models import MyWEModel as WorldEngineTG_GAT
except Exception as e:
    print(f"WE import failed: {e}")
    WorldEngineTG_GAT = None
```

### Step B: Set PYTHONPATH

```bash
cd we_server
export PYTHONPATH=$PYTHONPATH:..
```

### Step C: Start server

```bash
uvicorn app:app --reload --port 8081
```

### Step D: Verify

```bash
curl http://localhost:8081/we/version
# Should show: "we_available": true
```

---

## Next: Wire Agent to WE

Once WE server is running:

```bash
# In another terminal, start Ollama agent
cd ../ollama_we_agent
export WE_HTTP=http://localhost:8081
uvicorn app:app --reload --port 8090
```

Then test end-to-end:

```bash
curl -X POST http://localhost:8090/ask \
  -d '{"message":"Encode a graph with World Engine"}'
```

Agent will call `/we/encode` on WE server. ✅

---

**Status**: Ready to integrate your WE model!

Any questions about your specific WE signature? Let me know and I'll update the server code.
