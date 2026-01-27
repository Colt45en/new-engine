from __future__ import annotations

from nexus_proto.runtime import NexusRuntime, RuntimeConfig


def main():
    rt = NexusRuntime(RuntimeConfig(seed=1337, log_path=None))
    rt.set_observer(0, 0, 0)
    rt.step(4)
    print("Status after warmup:")
    print(rt.status())

    # keep stepping until keeper is comfortably above thresholds
    for _ in range(30):
        rt.step(1)

    out = rt.spawn_world("Eden_01")
    print("Spawn world result:", out["ok"])
    rt.step(5)
    print("Agents:", len(rt.list_agents()))
    print("Log tail:", rt.logs_tail(10))


if __name__ == "__main__":
    main()
