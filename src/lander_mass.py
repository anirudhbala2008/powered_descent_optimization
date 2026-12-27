import numpy as np
import cvxpy as cp
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

g = 9.81
g0 = 9.81
m0 = 1000.0         # starting mass (kg)
Isp = 300.0
T_max = 20000.0
tf = 24.0
N = 120
dt = tf / N
alpha = 1.0 / (Isp * g0)    # fuel burned per newton of thrust per second

u = cp.Variable((N, 2))        # thrust divided by mass (an acceleration)
sigma = cp.Variable(N)         # an upper limit on the size of u
z = cp.Variable(N + 1)         # natural log of the mass
pos = cp.Variable((N + 1, 2))
vel = cp.Variable((N + 1, 2))

gvec = np.array([0.0, -g])

tk = np.arange(N + 1) * dt
z0 = np.log(m0 - alpha * T_max * tk)   # log of the mass if the engine ran at full power the whole time

constraints = [
    pos[0] == [300.0, 1000.0],
    vel[0] == [0.0, 0.0],
    pos[N] == [0.0, 0.0],
    vel[N] == [0.0, 0.0],
    z[0] == np.log(m0),
    vel[1:] == vel[:-1] + (u + gvec) * dt,
    pos[1:] == pos[:-1] + vel[:-1] * dt,
    z[1:] == z[:-1] - alpha * sigma * dt,
    cp.norm(u, 2, axis=1) <= sigma,
    sigma <= cp.multiply(T_max * np.exp(-z0[:-1]), 1 - (z[:-1] - z0[:-1])),
    z >= z0,
    z <= np.log(m0),
    u[:, 1] >= 0,
    pos[:, 1] >= 0,
]

objective = cp.Minimize(cp.sum(sigma) * dt)
problem = cp.Problem(objective, constraints)
problem.solve()

mass = np.exp(z.value)
mid_mass = np.sqrt(mass[:-1] * mass[1:])      # mass in the middle of each step
thrust = u.value * mid_mass[:, None]          # turn acceleration back into newtons
fuel = m0 - mass[-1]

print("status:", problem.status)
print("fuel burned (kg):", round(fuel, 1))
print("max thrust used (N):", round(np.linalg.norm(thrust, axis=1).max()))
print("final position:", np.round(pos.value[-1], 3))
print("final velocity:", np.round(vel.value[-1], 3))

(ROOT / "data").mkdir(exist_ok=True)
np.savez(ROOT / "data" / "lander_mass_solution.npz", thrust=thrust, tf=tf)

t = np.linspace(0, tf, N + 1)
fig, axs = plt.subplots(1, 3, figsize=(14, 4))
axs[0].plot(pos.value[:, 0], pos.value[:, 1])
axs[0].set_title("Path"); axs[0].set_xlabel("x (m)"); axs[0].set_ylabel("y (m)")
axs[1].plot(t[:-1], thrust[:, 0], label="Tx")
axs[1].plot(t[:-1], thrust[:, 1], label="Ty")
axs[1].legend(); axs[1].set_title("Thrust (N)"); axs[1].set_xlabel("t (s)")
axs[2].plot(t, mass); axs[2].set_title("Mass (kg)"); axs[2].set_xlabel("t (s)")
plt.tight_layout()
(ROOT / "plots").mkdir(exist_ok=True)
plt.savefig(ROOT / "plots" / "lander_mass.png", dpi=120)
plt.show()
