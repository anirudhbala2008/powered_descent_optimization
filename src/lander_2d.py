import numpy as np
import cvxpy as cp
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

g = 9.81            # gravity (m/s^2)
m = 1000.0          # rocket mass, kept constant for now (kg)
Isp = 300.0         # specific impulse (s)
T_max = 20000.0     # strongest engine push (N)
tf = 30.0           # total flight time (s)
N = 120             # number of time steps
dt = tf / N

thrust = cp.Variable((N, 2))    # engine push at each step: columns are (Tx, Ty)
pos = cp.Variable((N + 1, 2))   # position at each moment: (x, y)
vel = cp.Variable((N + 1, 2))   # velocity at each moment: (vx, vy)

gvec = np.array([0.0, -g])      # gravity pulls down

constraints = [
    pos[0] == [300.0, 1000.0],  # start: 300 m to the side, 1000 m up
    vel[0] == [0.0, 0.0],       # start at rest
    pos[N] == [0.0, 0.0],       # end: on the landing spot
    vel[N] == [0.0, 0.0],       # end at rest
    vel[1:] == vel[:-1] + (thrust / m + gvec) * dt,   # speed rule
    pos[1:] == pos[:-1] + vel[:-1] * dt,              # position rule
    cp.norm(thrust, 2, axis=1) <= T_max,              # engine limit
    thrust[:, 1] >= 0,                                # engine can't push downward
    pos[:, 1] >= 0,                                   # stay above the ground
]

objective = cp.Minimize(cp.sum(cp.norm(thrust, 2, axis=1)) * dt)

problem = cp.Problem(objective, constraints)
problem.solve()

fuel = problem.value / (Isp * 9.81)
print("status:", problem.status)
print("approx fuel burned (kg):", round(fuel, 1))
print("max thrust used (N):", round(np.linalg.norm(thrust.value, axis=1).max()))
print("final position:", np.round(pos.value[-1], 3))
print("final velocity:", np.round(vel.value[-1], 3))


(ROOT / "data").mkdir(exist_ok=True)
np.savez(ROOT / "data" / "lander_solution.npz", thrust=thrust.value, tf=tf)
t = np.linspace(0, tf, N + 1)
fig, axs = plt.subplots(1, 3, figsize=(14, 4))
axs[0].plot(pos.value[:, 0], pos.value[:, 1])
axs[0].set_title("Path"); axs[0].set_xlabel("x (m)"); axs[0].set_ylabel("y (m)")
axs[1].plot(t[:-1], thrust.value[:, 0], label="Tx")
axs[1].plot(t[:-1], thrust.value[:, 1], label="Ty")
axs[1].legend(); axs[1].set_title("Thrust (N)"); axs[1].set_xlabel("t (s)")
axs[2].plot(t, vel.value[:, 0], label="vx")
axs[2].plot(t, vel.value[:, 1], label="vy")
axs[2].legend(); axs[2].set_title("Velocity (m/s)"); axs[2].set_xlabel("t (s)")
plt.tight_layout()
(ROOT / "plots").mkdir(exist_ok=True)
plt.savefig(ROOT / "plots" / "lander_2d.png", dpi=120)
plt.show()
