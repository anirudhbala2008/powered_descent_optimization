import cvxpy as cp

x = cp.Variable()
y = cp.Variable()

objective = cp.Minimize((x - 3)**2 + (y - 2)**2)
constraints = [x + y <= 4]

problem = cp.Problem(objective, constraints)
problem.solve()

print("x =", x.value)
print("y =", y.value)
print("minimum value =", problem.value)
