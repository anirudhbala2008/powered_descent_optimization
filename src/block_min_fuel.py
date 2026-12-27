import numpy as np
import cvxpy as cp
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

N = 50
T = 20.0
dt = T / N
u_max = 1.0

u = cp.Variable(N)
p = cp.Variable(N + 1)
v = cp.Variable(N + 1)

constraints = [
    p[0] == 0, v[0] == 0,
    p[N] == 10, v[N] == 0,
    cp.abs(u) <= u_max,
    p[1:] == p[:-1] + v[:-1] * dt,
    v[1:] == v[:-1] + u * dt,
]

objective = cp.Minimize(cp.sum(cp.abs(u)) * dt)

problem = cp.Problem(objective, constraints)
problem.solve()

print("status:", problem.status)
print("total push used:", round(problem.value, 3))
print("pushes:", np.round(u.value, 2))

t = np.linspace(0, T, N + 1)
fig, axs = plt.subplots(1, 3, figsize=(14, 4))
axs[0].plot(t, p.value);  axs[0].set_title("Position"); axs[0].set_xlabel("t (s)")
axs[1].plot(t, v.value);  axs[1].set_title("Speed");    axs[1].set_xlabel("t (s)")
axs[2].step(t[:-1], u.value, where="post"); axs[2].set_title("Push"); axs[2].set_xlabel("t (s)")
plt.tight_layout()
(ROOT / "plots").mkdir(exist_ok=True)
plt.savefig(ROOT / "plots" / "block_min_fuel.png", dpi=150)
plt.show()
