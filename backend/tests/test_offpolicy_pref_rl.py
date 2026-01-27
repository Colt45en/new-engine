import importlib
import pytest


@pytest.mark.smoke
def test_import_offpolicy_pref_rl() -> None:
    """Import-only smoke check (fast)."""
    m: importlib.ModuleType = importlib.import_module("tools.offpolicy_pref_rl")
    assert hasattr(m, "train")


def test_offpolicy_pref_rl_smoke_run_fast() -> None:
    """Quick basic run to sanity-check training loop (keeps it short).

    Skips if torch is not available in the environment so CI without torch
    won't fail this test suite.
    """
    pytest.importorskip("torch")

    m: importlib.ModuleType = importlib.import_module("tools.offpolicy_pref_rl")

    # Keep this short and avoid triggering preference training or learned-reward
    q, rm = m.train(
        steps=200,
        batch_size=8,
        warmup_steps=20,
        replay_capacity=1000,
        pref_train_every=1000,  # disable preference updates during this quick run
        use_learned_reward_after=100000,
        mix_true_reward=0.0,
    )

    # Basic sanity asserts
    assert q is not None
    assert rm is not None
    assert hasattr(q, "forward")
    assert hasattr(rm, "forward")
