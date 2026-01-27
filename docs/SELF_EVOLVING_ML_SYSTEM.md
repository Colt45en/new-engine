# Self-Evolving ML System — Flowchart, Pipeline, and Formalization 🔁

> Concise, document-ready version of the self-evolving model pipeline: structure, learning, simulation, reward, and recursive refinement.

---

## 🚀 Conceptual Flowchart (arrow method)

![Self-Evolving Flow](docs/figures/self_evolving_flow.svg)

_Figure: Flow of the Self‑Evolving ML System (SVG). Source: `docs/figures/self_evolving_flow.tex` (TikZ/LaTeX)._

> Diagram files and rendering instructions: `docs/figures/README.md`. A small helper script to create a local branch and commit these files is `scripts/prepare_diagram_branch.sh` (or `.ps1` on Windows).

---

## ✅ Clean, Labeled Pipeline (for docs / whiteboarding)

1. **Problem Definition** — specify task, objective, constraints.
2. **Data Specification** — input (real/synthetic/self-generated) & outputs.
3. **Model Architecture** — parameterized function f_theta with layers and capacity.
4. **Forward Pass** — compute predictions or simulate world steps.
5. **Loss / Evaluation** — compute scalar loss or reward (task-dependent).
6. **Backpropagation** — compute gradients ∂L/∂θ.
7. **Weight Update** — optimizer step (SGD, Adam, etc.).
8. **Trained Model** — serves responses and can simulate environments.
9. **World / Scenario Simulation** — model generates trajectories or narratives.
10. **Outcome Evaluation** — evaluator E(·) assesses coherence, novelty, constraints.
11. **Reward / Feedback Signal** — scalar or ranking signal for learning.
12. **Model Adjustment** — apply RL / supervised updates; loop back to Architecture / Weights.

> The loop is continuous: data ↔ model ↔ simulation ↔ evaluation ↔ update.

---

## 🔬 Block-by-block Explanation (mathematically grounded)

### Problem Definition

- Define f_θ: X → Y, evaluation metrics and constraints.

### Data Specification

- Inputs x ∈ X (vectors, tokens, symbolic sequences).
- Outputs y ∈ Y (real-valued vectors, discrete distributions, world objects).

### Model Architecture

- Layers and parameters (W, b): h\_{i+1} = σ(W_i h_i + b_i).

### Forward & Loss

- Forward: ŷ = f_θ(x).
- Loss: L(θ) = E*{(x,y)∼D}[ℓ(f*θ(x), y)].

### Backpropagation & Update

- Gradient: g = ∇_θ L(θ).
- Update (SGD): θ ← θ − η g (Adam: adaptive momentum).

---

## 🌍 World Simulation, Evaluation & RL

- Learned transition: s*{t+1} = g*θ(s*t, a_t) or s*{t+1} ∼ p_θ(·|s_t, a_t).
- Reward functional: r*t = E(s_t, a_t, s*{t+1}).
- Objective (return): G*t = ∑ γ^k r*{t+k}.
- Policy gradient (REINFORCE): ∇*θ J(θ) = E[∑ ∇*θ log π_θ(a_t|s_t) (G_t − b(s_t))].

Hybrid objective (real + sim):
min_θ α L_real(θ) + β L_sim(θ) (L_sim can be −J(θ) for reward max).

---

## A) Replay Buffer + Off-Policy (formalism)

```text
A.1 MDP & transitions

World is an MDP (S, A, P, r, γ). Transitions:

(s_t, a_t, r_t, s_{t+1}) ∼ P(· | s_t, a_t)

A replay buffer B stores transitions: B = {(s,a,r,s')} and enables off-policy learning (samples may come from an older behavior policy μ).

A.2 Q-learning (TD regression)

Action-value:

Q_θ(s,a) ≈ E[∑_{k≥0} γ^k r_{t+k} | s_t=s, a_t=a]

TD target (with target network θ̄):

y = r + γ max_{a'} Q_{θ̄}(s', a')

Loss (MSE):

L_Q(θ) = E_{(s,a,r,s')∼B} [(Q_θ(s,a) − y)^2]

Update:

θ ← θ − η ∇_θ L_Q(θ)

Policy (implicit): π(s) = argmax_a Q_θ(s,a) with ε-greedy exploration
```

---

## B) Preference Model (learned reward)

```text
We learn a scalar reward model r̂_φ(s,a,s') from pairwise preferences over short segments σ = {(s_t,a_t,s_{t+1})}_{t=1}^T

Segment score:

R_φ(σ) = ∑_{t=1}^T r̂_φ(s_t,a_t,s_{t+1})

Bradley–Terry preference probability (A preferred over B):

P(A ≻ B) = exp(R_φ(σ_A)) / (exp(R_φ(σ_A)) + exp(R_φ(σ_B)))

Preference loss (negative log-likelihood):

L_pref(φ) = − E[ log P(A ≻ B) ]

After fitting φ we can replace true reward with learned reward in the replay samples:

r_t ← r̂_φ(s_t,a_t,s_{t+1})
```

---

## 🧪 Concrete PyTorch-style Examples (runnable scripts)

- A compact supervised+RL hybrid example: `tools/hybrid_world_model.py`.
- Off-policy Q + learned preference reward (DQN-style + Bradley–Terry): `tools/offpolicy_pref_rl.py`.

Quick run:

```bash
pip install torch
python tools/offpolicy_pref_rl.py
```

Use these scripts as a basis for experimentation and expansion (curriculum, multi-agent, or longer rollouts).

---

## 🔁 Key Insight — why this is not ‘sci‑fi’ magic

The system compresses reality into abstractions by continually optimizing a combination of supervised anchors and simulation-derived reward functions. Over time the model internalizes stable abstractions and uses them to generate higher-quality simulated data, producing an increasingly sophisticated self-refinement loop.

---

If you want, I can:

- Add diagrams (SVG/PNG) and attach them, or
- Create a short notebook demonstrating training and simulation traces, or
- Draft a PR that adds this doc + example into `docs/` and `tools/` and opens a PR template with verification steps.

Which of those would you like next? ✅
