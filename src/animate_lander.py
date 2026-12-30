import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from scipy.integrate import solve_ivp
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

g = 9.81
g0 = 9.81
Isp = 300.0
m0 = 1000.0

data = np.load(ROOT / "data" / "lander_mass_solution.npz")
thrust = data["thrust"]
tf = float(data["tf"])
N = len(thrust)
dt = tf / N


def make_dynamics(Tx, Ty):
    def dynamics(t, s):
        x, y, vx, vy, m = s
        T = np.hypot(Tx, Ty)
        return [vx, vy, Tx / m, Ty / m - g, -T / (Isp * g0)]
    return dynamics


# simulate the flight and record the rocket's position often (5 points per step)
state = np.array([300.0, 1000.0, 0.0, 0.0, m0])
xs, ys, Txs, Tys, ts = [state[0]], [state[1]], [thrust[0, 0]], [thrust[0, 1]], [0.0]
for k in range(N):
    sol = solve_ivp(make_dynamics(*thrust[k]), (0, dt), state,
                    t_eval=np.linspace(0, dt, 6)[1:], rtol=1e-9, atol=1e-9)
    for i in range(sol.y.shape[1]):
        xs.append(sol.y[0, i]); ys.append(sol.y[1, i])
        Txs.append(thrust[k, 0]); Tys.append(thrust[k, 1])
        ts.append(k * dt + sol.t[i])
    state = sol.y[:, -1]
xs, ys, Txs, Tys, ts = map(np.array, (xs, ys, Txs, Tys, ts))

fig, ax = plt.subplots(figsize=(6, 7))
ax.set_xlim(-60, 360)
ax.set_ylim(-40, 1100)
ax.set_xlabel("x (m)")
ax.set_ylabel("height (m)")
ax.axhline(0, color="saddlebrown", lw=3)
ax.plot([0], [0], marker="x", color="green", ms=12, mew=3)
ax.text(8, 25, "landing spot", color="green")
trail, = ax.plot([], [], color="steelblue", lw=1)
rocket, = ax.plot([], [], marker="o", color="black", ms=9)
flame, = ax.plot([], [], color="orange", lw=4)
label = ax.text(0.03, 0.96, "", transform=ax.transAxes, va="top")


def update(i):
    trail.set_data(xs[:i + 1], ys[:i + 1])
    rocket.set_data([xs[i]], [ys[i]])
    scale = 80.0 / 20000.0
    flame.set_data([xs[i], xs[i] - Txs[i] * scale], [ys[i], ys[i] - Tys[i] * scale])
    label.set_text(f"t = {ts[i]:.1f} s")
    return trail, rocket, flame, label


anim = FuncAnimation(fig, update, frames=len(ts), interval=40, blit=False)
(ROOT / "plots").mkdir(exist_ok=True)
anim.save(ROOT / "plots" / "landing.gif", writer=PillowWriter(fps=25), dpi=80)
print("saved plots/landing.gif")