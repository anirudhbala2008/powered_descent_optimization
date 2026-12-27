import numpy as np
from scipy.integrate import solve_ivp
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

g = 9.81
g0 = 9.81
Isp = 300.0
m0 = 1000.0
VARIABLE_MASS = True   # True = let the mass drop as fuel burns

SOLUTION_FILE = "lander_mass_solution.npz"
data = np.load(ROOT / "data" / SOLUTION_FILE)
thrust = data["thrust"]
tf = float(data["tf"])
N = len(thrust)
dt = tf / N


def make_dynamics(Tx, Ty):
    def dynamics(t, s):
        x, y, vx, vy, m = s
        T = np.hypot(Tx, Ty)
        dm = -T / (Isp * g0) if VARIABLE_MASS else 0.0
        return [vx, vy, Tx / m, Ty / m - g, dm]
    return dynamics


state = np.array([300.0, 1000.0, 0.0, 0.0, m0])
lowest = state[1]
for k in range(N):
    sol = solve_ivp(make_dynamics(thrust[k, 0], thrust[k, 1]), (0, dt), state,
                    rtol=1e-9, atol=1e-9)
    state = sol.y[:, -1]
    lowest = min(lowest, sol.y[1].min())

x, y, vx, vy, m = state
print("variable mass:", VARIABLE_MASS)
print(f"final position: x = {x:.2f} m, y = {y:.2f} m")
print(f"final velocity: vx = {vx:.2f} m/s, vy = {vy:.2f} m/s")
print(f"final mass: {m:.1f} kg")
print(f"lowest height reached: {lowest:.2f} m")
