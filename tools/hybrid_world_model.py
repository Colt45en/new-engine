"""Hybrid world-model example: supervised anchor + simulated RL loop

Lightweight, runnable script to illustrate the pipeline in `docs/SELF_EVOLVING_ML_SYSTEM.md`.
"""

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F


DEVICE: str = "cuda" if torch.cuda.is_available() else "cpu"


def set_seed(seed: int = 1337) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


@dataclass
class WorldState:
    position: torch.Tensor
    energy: torch.Tensor


def init_world(batch_size: int) -> WorldState:
    pos: torch.Tensor = torch.zeros(batch_size, 1, device=DEVICE)
    energy: torch.Tensor = torch.ones(batch_size, 1, device=DEVICE) * 1.0
    return WorldState(position=pos, energy=energy)


def world_step(s: WorldState, action: torch.Tensor) -> WorldState:
    action = action.clamp(-1.0, 1.0)
    new_pos: torch.Tensor = s.position + action
    move_cost: torch.Tensor = action.abs() * 0.05
    new_energy: torch.Tensor = (s.energy - 0.01 - move_cost).clamp(min=0.0)
    return WorldState(position=new_pos, energy=new_energy)


def evaluator_reward(s: WorldState, a: torch.Tensor, s_next: WorldState) -> torch.Tensor:
    target = 5.0
    pos_term: torch.Tensor = -((s_next.position.squeeze(-1) - target) ** 2) * 0.02
    energy_term: torch.Tensor = s_next.energy.squeeze(-1) * 0.3
    move_penalty: torch.Tensor = -a.squeeze(-1).abs() * 0.02
    return pos_term + energy_term + move_penalty


class WorldPolicyModel(nn.Module):
    def __init__(self, hidden: int = 64) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(2, hidden),
            nn.Tanh(),
            nn.Linear(hidden, hidden),
            nn.Tanh(),
        )
        self.mu = nn.Linear(hidden, 1)
        self.log_std = nn.Parameter(torch.tensor([-0.5]))
        self.sup = nn.Linear(hidden, 1)

    def forward(self, state_vec: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        h = self.encoder(state_vec)
        mu = self.mu(h)
        std: torch.Tensor = self.log_std.exp()
        sup_pred = self.sup(h)
        return mu, std, sup_pred

    def sample_action(self, state_vec: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        mu, std, _ = self.forward(state_vec)
        dist = torch.distributions.Normal(mu, std)
        a: torch.Tensor = dist.rsample()
        logp: torch.Tensor = dist.log_prob(a).sum(dim=-1)
        return a.tanh(), logp


def sample_real_batch(batch_size: int) -> Tuple[torch.Tensor, torch.Tensor]:
    pos: torch.Tensor = torch.randn(batch_size, 1, device=DEVICE) * 3.0
    energy: torch.Tensor = torch.rand(batch_size, 1, device=DEVICE)
    x: torch.Tensor = torch.cat([pos, energy], dim=-1)
    target: torch.Tensor = (5.0 - pos) * 0.1 * (0.5 + energy)
    return x, target


def train(steps: int = 2000, batch_size: int = 64, rollout_len: int = 16) -> WorldPolicyModel:
    set_seed(1337)
    model: WorldPolicyModel = WorldPolicyModel(hidden=64).to(DEVICE)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-4)

    baseline = 0.0
    baseline_momentum = 0.98

    for step: int in range(1, steps + 1):
        model.train()
        opt.zero_grad(set_to_none=True)

        x_real, y_real = sample_real_batch(batch_size)
        _, _, sup_pred = model(x_real)
        sup_loss: torch.Tensor = F.mse_loss(sup_pred, y_real)

        s: WorldState = init_world(batch_size)
        logps: List[torch.Tensor] = []
        rewards: List[torch.Tensor] = []

        for _t: int in range(rollout_len):
            state_vec: torch.Tensor = torch.cat([s.position, s.energy], dim=-1)
            a, logp = model.sample_action(state_vec)
            s_next: WorldState = world_step(s, a)
            r: torch.Tensor = evaluator_reward(s, a, s_next)
            logps.append(logp)
            rewards.append(r)
            s: WorldState = s_next

        gamma = 0.97
        returns = []
        G: torch.Tensor = torch.zeros(batch_size, device=DEVICE)
        for r: torch.Tensor in reversed(rewards):
            G: torch.Tensor = r + gamma * G
            returns.append(G)
        returns.reverse()

        logp_all: torch.Tensor = torch.stack(logps, dim=0)
        ret_all: torch.Tensor = torch.stack(returns, dim=0)
        ret_mean: int | float | bool = ret_all.mean().item()
        baseline: float = baseline_momentum * baseline + (1 - baseline_momentum) * ret_mean

        advantage: torch.Tensor = ret_all - baseline
        rl_loss: torch.Tensor = -(logp_all * advantage.detach()).mean()

        loss: torch.Tensor = sup_loss + 0.3 * rl_loss
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()

        if step % 200 == 0:
            with torch.no_grad():
                test: torch.Tensor = torch.tensor([[0.0, 1.0]], device=DEVICE)
                mu, std, pred = model(test)
                print(
                    f"step={step:4d}  loss={loss.item():.4f}  "
                    f"sup={sup_loss.item():.4f}  rl={rl_loss.item():.4f}  "
                    f"mu={mu.item():+.3f} std={std.item():.3f} sup_pred={pred.item():+.3f}  "
                    f"baseline={baseline:+.3f}"
                )

    return model


if __name__ == "__main__":
    train(steps=1000, batch_size=128, rollout_len=8)
