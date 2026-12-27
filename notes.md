# Thrust experiments

Rocket: 1000 kg start mass, starting at 1000 m, Isp = 300 s.

| Thrust (N) | Result |
|---|---|
| 0 | Free fall. Lands at about 14.3 s at about -140 m/s. Mass constant. |
| 8000 | Slower fall. Lands at about 36 s at about -50 m/s. Burns about 100 kg of fuel. |
| 9810 | Hovers at first, then climbs as the rocket gets lighter. Never lands. |
| 12000 | Climbs from the start and accelerates more over time. Never lands. |

Key observation: a constant thrust cannot give a soft landing, because the rocket's mass keeps changing as fuel burns.

## Delayed burn (engine off, then 20000 N from a start time)

start height 1000 m, mass 1000 kg, Isp = 300 s, solver max_step = 0.0002.

| Start time (s) | Result |
|---|---|
| 10.20 | does not land, lowest height reached at 18.5m |
| 10.25 | does not land, lowest height reached at 8.9m |
| 10.29 | does not land, lowest height reached at 1.3m |
| 10.295 | does not land, lowest height reached at 0.3m |
| 10.297 | lands, very soft landing with vertical velocity vy=-1.30m/s|
| 10.30 | lands, very soft landing with vertical velocity vy=-3.87m/s|

Takeaways:
- The window for a soft landing is only about 0.001 s wide.
- a solver step that is too coarse (0.1 s) made results noisy, because the engine switch-on time got rounded
- Hand-tuning works for one case, but breaks if mass, thrust or height changes. An optimizer should find this automatically.

## Block minimum-fuel problem (move a block 0 to 10, at rest at both ends)

- Baseline (T = 10 s, u_max = 1): total push 2.256, with a short push, a long coast and a short brake.
- u_max = 0.5: longer push phases and a higher total push, because a weaker engine needs more time to build speed.
- T = 20 s: shorter push phases and a lower total push, because more time allows a slower and cheaper cruise.


## 2D lander optimization (constant mass, fixed flight time)

- tf = 24 s: optimal with about 81 kg of fuel, using a short burst, a coast and a long final burn.
- tf = 30 s: optimal with about 100 kg of fuel, because a longer flight means fighting gravity for longer.
- The optimizer chose the "coast, then burn" plan on its own, matching the delayed burn found by hand.
- Limits of this model: constant mass and a fixed flight time.

## Validation of the 2D lander in an independent simulation

- Constant mass: the optimizer's thrust plan lands at (0, 0) with zero velocity, confirming the optimizer's physics matches the simulation.
- Variable mass: the same plan ends 94.65 m above the ground and still rising at 15.88 m/s, because the rocket gets lighter and over-brakes.
- Next: put the changing mass inside the optimization so the plan works for a real, fuel-burning rocket.

## 2D lander with changing mass (convexified)

- Changing variables to acceleration (thrust divided by mass) and the log of the mass makes the problem convex again, and the optimizer reports a fuel burn of 78.0 kg at 24 s.
- Validation with the mass dropping as fuel burns: the plan lands at (0.00, -0.01) m with zero velocity, compared with a 43 m miss for the constant-mass plan.
- Remaining simplifications: fixed flight time, and the engine can switch fully off, which a real engine often cannot.
