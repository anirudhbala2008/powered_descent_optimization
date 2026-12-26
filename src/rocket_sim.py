import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

g = 9.81       # gravity, m/s^2
g0 = 9.81      # standard gravity for the Isp formula
Isp = 300.0    # specific impulse, s

def thrust(t):
    #change these return values for horizontal and vertical thrust Tx, Ty for thrust experiments
    
    if t > 10.297:
        return 0.0, 20000.0
    return 0.0, 0.0

def dynamics(t, state):
    x, y, vx, vy, m = state
    Tx, Ty = thrust(t)
    T = np.sqrt(Tx**2 + Ty**2)

    
    dx = vx
    dy = vy
    ax=Tx/m
    ay=(Ty/m)-g
    dvx = ax
    dvy = ay
    dm = -T/(Isp*g0)
    return [dx, dy, dvx, dvy, dm]

def hit_ground(t, state):
    return state[1]          # stops when height y reaches 0
hit_ground.terminal = True
hit_ground.direction = -1

# starting state: x, y, vx, vy, mass
state0 = [0.0, 1000.0, 0.0, 0.0, 1000.0]

sol = solve_ivp(dynamics, (0, 30), state0, events=hit_ground, max_step=0.001)

t = sol.t
x, y, vx, vy, m = sol.y

fig, axs = plt.subplots(1, 3, figsize=(14, 4))
axs[0].plot(x, y);  axs[0].set_title("Trajectory");      axs[0].set_xlabel("x (m)"); axs[0].set_ylabel("y (m)")
axs[1].plot(t, vy); axs[1].set_title("Vertical velocity"); axs[1].set_xlabel("t (s)")
axs[2].plot(t, m);  axs[2].set_title("Mass");             axs[2].set_xlabel("t (s)")
plt.tight_layout()
(ROOT / "plots").mkdir(exist_ok=True)
plt.savefig(ROOT / "plots" / "free_fall.png", dpi=150)
plt.show()

if sol.status == 1:
    print(f"LANDED at t = {t[-1]:.2f} s with vy = {vy[-1]:.2f} m/s")
else:
    print(f"DID NOT LAND. Ended at t = {t[-1]:.2f} s with vy = {vy[-1]:.2f} m/s")
print(f"lowest height reached: {y.min():.1f} m")
plt.show()
