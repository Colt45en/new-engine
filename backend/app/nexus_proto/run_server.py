from __future__ import annotations

import argparse
import uvicorn
from nexus_proto.server import create_app


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", type=str, default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--log", type=str, default=None)
    ap.add_argument("--store", type=str, default=None, help="SQLite db path to enable persistence")
    ap.add_argument("--run", type=str, default=None, help="run_id to load/create")
    args = ap.parse_args()

    app = create_app(seed=args.seed, log_path=args.log, store_path=args.store, run_id=args.run)
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
