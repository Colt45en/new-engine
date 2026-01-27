"""Off-policy Q + Preference Reward example

Runnable minimal script demonstrating:
- Replay buffer + DQN-style off-policy Q-learning
- Reward model trained from pairwise preferences (Bradley–Terry)
- Optional switch to use learned reward for Q updates

Run:
    pip install torch
    python tools/offpolicy_pref_rl.py

"""
from argparse import Namespace
import random
from dataclasses import dataclass
from typing import List

import torch
import torch.nn as nn
import torch.nn.functional as F


# -----------------------------
# Repro / device
# -----------------------------
def set_seed(seed: int = 1337) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


DEVICE: str = "cuda" if torch.cuda.is_available() else "cpu"


# -----------------------------
# Toy world (state, transition)
# -----------------------------
@dataclass
class WorldState:
    # shape [B,1]
    position: torch.Tensor
    energy: torch.Tensor


def init_world(batch_size: int) -> WorldState:
    pos: torch.Tensor = torch.zeros(batch_size, 1, device=DEVICE)
    energy: torch.Tensor = torch.ones(batch_size, 1, device=DEVICE) * 1.0
    return WorldState(pos, energy)


def step_world(s: WorldState, action_value: torch.Tensor) -> WorldState:
    """
    Deterministic transition:
      pos += action
      energy decays, plus move cost
    action_value shape [B,1], in [-1,1]
    """
    a: torch.Tensor = action_value.clamp(-1.0, 1.0)
    new_pos: torch.Tensor = s.position + a
    move_cost: torch.Tensor = a.abs() * 0.05
    new_energy: torch.Tensor = (s.energy - 0.01 - move_cost).clamp(min=0.0)
    return WorldState(new_pos, new_energy)


def true_reward(s: WorldState, a_value: torch.Tensor, s_next: WorldState) -> torch.Tensor:
    """
    "Ground truth" evaluator. Reward shape [B]
    Goal: reach pos ~ +5, keep energy high, avoid huge moves.
    """
    target = 5.0
    pos_term: torch.Tensor = -((s_next.position.squeeze(-1) - target) ** 2) * 0.02
    energy_term: torch.Tensor = s_next.energy.squeeze(-1) * 0.3
    move_pen: torch.Tensor = -a_value.squeeze(-1).abs() * 0.02
    return pos_term + energy_term + move_pen


def state_vec(s: WorldState) -> torch.Tensor:
    return torch.cat([s.position, s.energy], dim=-1)  # [B,2]


# -----------------------------
# Discrete action space (for Q-learning clarity)
# -----------------------------
ACTION_VALUES: torch.Tensor = torch.tensor([-1.0, -0.5, 0.0, 0.5, 1.0], device=DEVICE)  # [A]
NUM_ACTIONS: int = ACTION_VALUES.numel()


def action_index_to_value(a_idx: torch.Tensor) -> torch.Tensor:
    """
    a_idx: [B] long
    returns: [B,1] float
    """
    return ACTION_VALUES[a_idx].unsqueeze(-1)


# -----------------------------
# Replay buffer
# -----------------------------
@dataclass
class Transition:
    s: torch.Tensor      # [2]
    a: int               # action index
    r_true: float
    s_next: torch.Tensor # [2]
    done: float          # 0.0 or 1.0


class ReplayBuffer:
    def __init__(self, capacity: int) -> None:
        self.capacity: int = capacity
        self.data: List[Transition] = []
        self.i = 0

    def push(self, tr: Transition) -> None:
        if len(self.data) < self.capacity:
            self.data.append(tr)
        else:
            self.data[self.i] = tr
        self.i: int = (self.i + 1) % self.capacity

    def sample(self, batch_size: int) -> List[Transition]:
        return random.sample(self.data, batch_size)

    def __len__(self) -> int:
        return len(self.data)

    def sample_segment(self, seg_len: int) -> List[Transition]:
        """
        Sample a contiguous segment by picking a random start and taking seg_len steps.
        If the buffer is small, falls back to random picks.
        """
        if len(self.data) < seg_len + 1:
            return random.sample(self.data, min(seg_len, len(self.data)))
        start: int = random.randint(0, len(self.data) - seg_len)
        return self.data[start:start + seg_len]


# -----------------------------
# Q Network + target
# -----------------------------
class QNet(nn.Module):
    def __init__(self, hidden: int = 128) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(2, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, NUM_ACTIONS),
        )

    def forward(self, s: torch.Tensor) -> torch.Tensor:
        # s: [B,2] -> Q: [B,A]
        return self.net(s)


# -----------------------------
# Reward Model trained from preferences
# r_phi(s,a,s') -> scalar
# -----------------------------
class RewardModel(nn.Module):
    def __init__(self, hidden: int = 128) -> None:
        super().__init__()
        # input: s(2) + onehot(a)(A) + s'(2) => 2 + A + 2
        self.in_dim: int = 4 + NUM_ACTIONS
        self.net = nn.Sequential(
            nn.Linear(self.in_dim, hidden),
            nn.Tanh(),
            nn.Linear(hidden, hidden),
            nn.Tanh(),
            nn.Linear(hidden, 1),
        )

    def forward(self, s: torch.Tensor, a_idx: torch.Tensor, s_next: torch.Tensor) -> torch.Tensor:
        """
        s: [B,2], a_idx: [B] long, s_next: [B,2]
        returns: [B] reward
        """
        a_oh: torch.Tensor = F.one_hot(a_idx, NUM_ACTIONS).float()
        x: torch.Tensor = torch.cat([s, a_oh, s_next], dim=-1)
        return self.net(x).squeeze(-1)


def segment_score_rm(rm: RewardModel, seg: List[Transition]) -> torch.Tensor:
    """
    Returns scalar tensor R_phi(seg) = sum r_hat
    """
    if len(seg) == 0:
        return torch.tensor(0.0, device=DEVICE)

    s: torch.Tensor = torch.stack([torch.tensor(t.s, device=DEVICE) for t: Transition in seg], dim=0)          # [T,2]
    a: torch.Tensor = torch.tensor([t.a for t: Transition in seg], device=DEVICE, dtype=torch.long)            # [T]
    s2: torch.Tensor = torch.stack([torch.tensor(t.s_next, device=DEVICE) for t: Transition in seg], dim=0)   # [T,2]
    r_hat = rm(s, a, s2)  # [T]
    return r_hat.sum()


# -----------------------------
# Training helpers
# -----------------------------
@torch.no_grad()
def epsilon_greedy_action(qnet: QNet, s: torch.Tensor, eps: float) -> int:
    """
    s: [2] tensor
    """
    if random.random() < eps:
        return random.randrange(NUM_ACTIONS)
    q = qnet(s.unsqueeze(0))  # [1,A]
    return int(q.argmax(dim=-1).item())


def soft_update(target: nn.Module, online: nn.Module, tau: float) -> None:
    for tp, p in zip(target.parameters(), online.parameters()):
        tp.data.mul_(1.0 - tau).add_(p.data, alpha=tau)


# -----------------------------
# Main: Off-policy Q + Preference reward learning
# -----------------------------
def train(
    steps: int = 50_000,
    batch_size: int = 128,
    gamma: float = 0.97,
    replay_capacity: int = 200_000,
    warmup_steps: int = 2_000,
    env_batch: int = 1,  # number of parallel envs (kept 1 for clarity)
    eps_start: float = 1.0,
    eps_end: float = 0.05,
    eps_decay_steps: int = 20_000,
    target_tau: float = 0.01,
    q_lr: float = 3e-4,
    rm_lr: float = 3e-4,
    pref_train_every: int = 500,
    pref_updates: int = 200,
    seg_len: int = 12,
    use_learned_reward_after: int = 15_000,  # switch reward source after this many steps
    mix_true_reward: float = 0.0,            # 0.0 => pure learned, 0.2 => 20% true + 80% learned
) -> tuple[QNet, RewardModel]:
    set_seed(1337)

    q: QNet = QNet().to(DEVICE)
    q_tgt: QNet = QNet().to(DEVICE)
    q_tgt.load_state_dict(q.state_dict())

    rm: RewardModel = RewardModel().to(DEVICE)

    opt_q = torch.optim.AdamW(q.parameters(), lr=q_lr)
    opt_rm = torch.optim.AdamW(rm.parameters(), lr=rm_lr)

    buf = ReplayBuffer(replay_capacity)

    # single env state
    s_env: WorldState = init_world(env_batch)

    def eps_schedule(t: int) -> float:
        if t >= eps_decay_steps:
            return eps_end
        frac: float = t / eps_decay_steps
        return eps_start + frac * (eps_end - eps_start)

    for t: int in range(1, steps + 1):
        q.train()

        # ---- Collect one transition (behavior policy = epsilon-greedy over Q)
        sv: torch.Tensor = state_vec(s_env).squeeze(0)  # [2]
        eps: float = eps_schedule(t)
        a_idx: int = epsilon_greedy_action(q, sv, eps)
        a_val: torch.Tensor = action_index_to_value(torch.tensor([a_idx], device=DEVICE))  # [1,1]

        s_next: WorldState = step_world(s_env, a_val)
        r: int | float | bool = true_reward(s_env, a_val, s_next).item()

        # done if energy hits 0, then reset
        done: float = 1.0 if float(s_next.energy.item()) <= 0.0 else 0.0

        tr = Transition(
            s=sv.detach().cpu().tolist(),
            a=a_idx,
            r_true=float(r),
            s_next=state_vec(s_next).squeeze(0).detach().cpu().tolist(),
            done=float(done),
        )
        buf.push(tr)

        s_env: WorldState = s_next
        if done > 0.0:
            s_env: WorldState = init_world(env_batch)

        # ---- Learn (off-policy) once replay is warm
        if len(buf) < warmup_steps:
            continue

        batch: List[Transition] = buf.sample(batch_size)
        s: torch.Tensor = torch.tensor([b.s for b: Transition in batch], device=DEVICE, dtype=torch.float32)         # [B,2]
        a: torch.Tensor = torch.tensor([b.a for b: Transition in batch], device=DEVICE, dtype=torch.long)            # [B]
        s2: torch.Tensor = torch.tensor([b.s_next for b: Transition in batch], device=DEVICE, dtype=torch.float32)   # [B,2]
        done_t: torch.Tensor = torch.tensor([b.done for b: Transition in batch], device=DEVICE, dtype=torch.float32) # [B]
        r_true_t: torch.Tensor = torch.tensor([b.r_true for b: Transition in batch], device=DEVICE, dtype=torch.float32)  # [B]

        # reward source: true early, learned later
        if t >= use_learned_reward_after:
            with torch.no_grad():
                r_hat = rm(s, a, s2)  # [B]
            r_used = mix_true_reward * r_true_t + (1.0 - mix_true_reward) * r_hat
        else:
            r_used: torch.Tensor = r_true_t

        # Q(s,a)
        q_sa = q(s).gather(1, a.unsqueeze(1)).squeeze(1)  # [B]

        # target: r + gamma * max_a' Q_tgt(s',a') * (1-done)
        with torch.no_grad():
            q_next = q_tgt(s2).max(dim=1).values  # [B]
            y = r_used + gamma * (1.0 - done_t) * q_next

        q_loss: torch.Tensor = F.mse_loss(q_sa, y)

        opt_q.zero_grad(set_to_none=True)
        q_loss.backward()
        nn.utils.clip_grad_norm_(q.parameters(), 1.0)
        opt_q.step()

        soft_update(q_tgt, q, target_tau)

        # ---- Preference model training periodically
        # We generate preference labels from TRUE return (simulated judge),
        # then fit RewardModel to match those preferences.
        if t % pref_train_every == 0 and len(buf) > seg_len * 10:
            rm.train()
            for _: int in range(pref_updates):
                seg_a: List[Transition] = buf.sample_segment(seg_len)
                seg_b: List[Transition] = buf.sample_segment(seg_len)

                # True preference label from true rewards (sum over segment)
                Ra_true: float | int = sum(x.r_true for x: Transition in seg_a)
                Rb_true: float | int = sum(x.r_true for x: Transition in seg_b)
                y_pref: float = 1.0 if Ra_true > Rb_true else 0.0  # A preferred?

                # Predicted scores from reward model
                Ra_hat: torch.Tensor = segment_score_rm(rm, seg_a)
                Rb_hat: torch.Tensor = segment_score_rm(rm, seg_b)

                # Bradley–Terry probability: P(A>B) = sigmoid(Ra-Rb)
                logit: torch.Tensor = Ra_hat - Rb_hat
                y_t: torch.Tensor = torch.tensor(y_pref, device=DEVICE)

                pref_loss: torch.Tensor = F.binary_cross_entropy_with_logits(logit, y_t)

                opt_rm.zero_grad(set_to_none=True)
                pref_loss.backward()
                nn.utils.clip_grad_norm_(rm.parameters(), 1.0)
                opt_rm.step()

        # ---- Logging
        if t % 1000 == 0:
            with torch.no_grad():
                test: torch.Tensor = torch.tensor([[0.0, 1.0]], device=DEVICE)
                qvals = q(test).squeeze(0)
                best = int(qvals.argmax().item())
                best_val = float(ACTION_VALUES[best].item())
                mode: str = "LEARNED_R" if t >= use_learned_reward_after else "TRUE_R"
                print(
                    f"t={t:6d} eps={eps:.3f} mode={mode} "
                    f"q_loss={q_loss.item():.4f} best_action={best_val:+.2f} "
                    f"buffer={len(buf)}"
                )

    return q, rm


def cli_main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Off-policy Q + Preference Reward example")
    parser.add_argument("--steps", type=int, default=50000, help="Total training steps")
    parser.add_argument("--smoke", action="store_true", help="Run a short smoke test (quick)")
    parser.add_argument("--seed", type=int, default=1337, help="Random seed")
    parser.add_argument("--mix_true_reward", type=float, default=0.1, help="Mixing factor for true reward (0.0 = pure learned)")
    args: Namespace = parser.parse_args()

    if args.smoke:
        # short, fast run suitable for CI or local smoke test
        train(
            steps=300,
            batch_size=8,
            warmup_steps=20,
            replay_capacity=1000,
            pref_train_every=1000,
            use_learned_reward_after=100000,
            mix_true_reward=args.mix_true_reward,
        )
    else:
        train(
            steps=args.steps,
            use_learned_reward_after=max(1, int(args.steps * 0.3)),
            mix_true_reward=args.mix_true_reward,
        )


if __name__ == "__main__":
    cli_main()
