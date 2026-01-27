# Ollama Agent Runtime - Documentation Index

Welcome! Pick where to start:

## 🚀 Quick Start (5 Minutes)

**New here?** Start with [QUICKSTART.md](QUICKSTART.md)
- Install Ollama
- Install agent
- Make first request
- Done!

## 📖 Core Documentation

| Document | Purpose | Read Time |
|----------|---------|-----------|
| [SETUP.md](SETUP.md) | Overview + next steps | 5 min |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup guide | 3 min |
| [README.md](README.md) | Full API + examples | 10 min |
| [CONFIG.md](CONFIG.md) | Environment + customization | 10 min |
| [WE_INTEGRATION.md](WE_INTEGRATION.md) | Wire World Engine | 10 min |

## 🎯 Choose Your Path

### Path 1: Get Running Fast
1. [QUICKSTART.md](QUICKSTART.md) - Install & start
2. Test with curl
3. Done!

### Path 2: Customize for Your Setup
1. [SETUP.md](SETUP.md) - Overview
2. [CONFIG.md](CONFIG.md) - Configure everything
3. [README.md](README.md) - Deep dive

### Path 3: Integrate World Engine
1. [SETUP.md](SETUP.md) - Overview
2. [WE_INTEGRATION.md](WE_INTEGRATION.md) - Choose option 1 or 2
3. Wire your WE server

### Path 4: Understand Architecture
1. [README.md](README.md) - Full guide
2. [CONFIG.md](CONFIG.md) - Configuration details
3. [WE_INTEGRATION.md](WE_INTEGRATION.md) - Integration patterns

## 💻 Files

- **app.py** - FastAPI server (HTTP `/ask` endpoint)
- **agent.py** - OllamaAgent class (tool calling loop)
- **tools_docs.py** - LocalKB (TF-IDF search)
- **tools_terminal.py** - TerminalTool (safe execution)
- **tools_we.py** - WETwitter (World Engine calls)
- **requirements.txt** - Dependencies (5 packages)
- **kb/** - Your documentation goes here

## 🔧 Common Tasks

### "I want to start now"
→ [QUICKSTART.md](QUICKSTART.md)

### "I want to understand the system"
→ [README.md](README.md)

### "I need to configure something"
→ [CONFIG.md](CONFIG.md)

### "I want to wire World Engine"
→ [WE_INTEGRATION.md](WE_INTEGRATION.md)

### "I want to add my own docs"
→ Drop `.md` files in `kb/` folder, then ask agent

### "I want to run terminal commands"
→ Agent calls with `approved=true` after you approve

### "I want to extend with more tools"
→ Edit `agent.py` `_tools_schema()` and `_dispatch()`

## ✅ Checklist

Before you start:

- [ ] Have Ollama installed? [ollama.ai](https://ollama.ai)
- [ ] Have Python 3.9+? `python --version`
- [ ] Have pip? `pip --version`

After setup:

- [ ] Ollama running? `curl http://localhost:11434/api/health`
- [ ] Agent running? `curl http://localhost:8090/health`
- [ ] KB populated? Docs in `kb/` folder?
- [ ] Ready to use? Try `/ask` endpoint

## 🆘 Need Help?

### Agent won't start
- Check Ollama: `curl http://localhost:11434/api/health`
- Check dependencies: `pip list` (should have fastapi, pydantic, etc.)
- Check port: `netstat -an | findstr 8090`
- See: [CONFIG.md](CONFIG.md) - Troubleshooting section

### Agent is slow
- First request warms up model (~5-10s)
- Use smaller model: `qwen2.5-coder`
- See: [CONFIG.md](CONFIG.md) - Performance section

### Can't find docs in KB
- Add files to `kb/` folder
- Verify: `.md` or `.txt` files
- See: [README.md](README.md) - Adding Docs section

### World Engine not working
- Start WE server on port 8081
- Or configure `WE_HTTP` env var
- See: [WE_INTEGRATION.md](WE_INTEGRATION.md)

## 📚 Recommended Reading Order

1. **First time?** → [QUICKSTART.md](QUICKSTART.md) (3 min)
2. **Got it working?** → [README.md](README.md) (10 min)
3. **Want to customize?** → [CONFIG.md](CONFIG.md) (10 min)
4. **Want WE?** → [WE_INTEGRATION.md](WE_INTEGRATION.md) (10 min)
5. **Ready to extend?** → Edit `agent.py` directly

## 🎓 Learning Goals

After reading these docs, you'll understand:

- How to install and run the agent
- How to add your own docs
- How to call it from your app
- How to configure it
- How to integrate World Engine
- How to add custom tools
- How to deploy it

## 🚀 Ready?

**Start here**: [QUICKSTART.md](QUICKSTART.md)

**Questions?** Check the relevant doc above or edit the code to see how it works.

**Happy building!** 🎉
