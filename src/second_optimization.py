import cvxpy as cp

u = cp.Variable(5)

objective = cp.Minimize(cp.sum_squares(u))
constraints = [cp.sum(u) == 10, u >= 0]

problem = cp.Problem(objective, constraints)
problem.solve()

print(u.value)
