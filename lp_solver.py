"""
Linear Programming Production & Pricing Solver
------------------------------------------------
A command-line tool for solving product-mix LP problems with:
  1. Optimal solution (maximize profit subject to resource constraints)
  2. Sensitivity analysis (shadow prices for each constraint)
  3. Profit coefficient ranging (how much a price can change before
     the optimal mix changes)
  4. A simple price-competition scenario: see how the optimal mix
     shifts if a competitor's price forces you to change your own
     selling price on one product.

Usage:
    python3 lp_solver.py
"""

from dataclasses import dataclass
from scipy.optimize import linprog
import numpy as np


@dataclass
class LPProblem:
    name: str
    product_names: list
    profit_per_unit: list
    constraint_names: list
    constraint_coeffs: list
    constraint_rhs: list


PETROLEUM_BASE = LPProblem(
    name="Petroleum Production (Base Case)",
    product_names=["Regular Gasoline", "Premium Gasoline"],
    profit_per_unit=[30, 50],
    constraint_names=["Crude Oil (barrels available)", "Refining Hours available"],
    constraint_coeffs=[
        [1, 1],
        [2, 4],
    ],
    constraint_rhs=[120, 300],
)


def solve_lp(problem: LPProblem):
    c = [-p for p in problem.profit_per_unit]
    A_ub = problem.constraint_coeffs
    b_ub = problem.constraint_rhs
    bounds = [(0, None)] * len(problem.product_names)
    result = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
    return result


def print_solution(problem: LPProblem, result):
    print(f"\n{'='*60}")
    print(f"  {problem.name}")
    print(f"{'='*60}")
    if not result.success:
        print("No feasible solution found:", result.message)
        return
    profit = -result.fun
    print(f"\nOptimal profit: {profit:,.2f}\n")
    print("Optimal production plan:")
    for name, qty in zip(problem.product_names, result.x):
        print(f"  {name:<25} {qty:>10.2f} units")
    usage = np.dot(problem.constraint_coeffs, result.x)
    print("\nResource usage vs availability:")
    for name, used, available in zip(problem.constraint_names, usage, problem.constraint_rhs):
        status = "BINDING (fully used)" if abs(used - available) < 1e-6 else "slack remaining"
        print(f"  {name:<30} used {used:>8.2f} / {available:>8.2f}  [{status}]")


def shadow_prices(problem: LPProblem, result):
    print("\nShadow prices (value of one more unit of each resource):")
    marginals = result.ineqlin.marginals
    for name, dual in zip(problem.constraint_names, marginals):
        shadow_price = -dual
        if abs(shadow_price) < 1e-9:
            print(f"  {name:<30} $0.00  (not binding — extra units add no value)")
        else:
            print(f"  {name:<30} ${shadow_price:,.2f} per extra unit")


def profit_coefficient_ranging(problem: LPProblem, product_index: int, step=2, num_steps=6):
    product_name = problem.product_names[product_index]
    print(f"\nProfit-coefficient ranging for: {product_name}")
    print(f"{'Coefficient':>12} | {'Optimal Profit':>15} | Production Plan")
    print("-" * 70)
    original = problem.profit_per_unit[product_index]
    for i in range(-num_steps // 2, num_steps // 2 + 1):
        trial_coeff = original + i * step
        if trial_coeff < 0:
            continue
        trial_profits = problem.profit_per_unit.copy()
        trial_profits[product_index] = trial_coeff
        trial_problem = LPProblem(
            name="", product_names=problem.product_names,
            profit_per_unit=trial_profits,
            constraint_names=problem.constraint_names,
            constraint_coeffs=problem.constraint_coeffs,
            constraint_rhs=problem.constraint_rhs,
        )
        result = solve_lp(trial_problem)
        marker = "  <-- current" if trial_coeff == original else ""
        plan = ", ".join(f"{n}={q:.1f}" for n, q in zip(problem.product_names, result.x))
        print(f"{trial_coeff:>12.1f} | {-result.fun:>15,.2f} | {plan}{marker}")


def price_competition_scenario(base: LPProblem, product_index: int, competitor_price_cut: float):
    product_name = base.product_names[product_index]
    new_profits = base.profit_per_unit.copy()
    new_profits[product_index] = max(0, new_profits[product_index] - competitor_price_cut)
    competitive_problem = LPProblem(
        name=f"Price Competition Scenario: {product_name} margin cut by {competitor_price_cut}",
        product_names=base.product_names,
        profit_per_unit=new_profits,
        constraint_names=base.constraint_names,
        constraint_coeffs=base.constraint_coeffs,
        constraint_rhs=base.constraint_rhs,
    )
    original_result = solve_lp(base)
    new_result = solve_lp(competitive_problem)
    print(f"\n{'='*60}")
    print(f"  PRICE COMPETITION: {product_name} margin drops by {competitor_price_cut}")
    print(f"{'='*60}")
    print(f"\nOriginal profit: {-original_result.fun:,.2f}")
    print(f"New profit after price cut: {-new_result.fun:,.2f}")
    print(f"Profit impact: {-new_result.fun - (-original_result.fun):,.2f}")
    print("\nProduction plan shift:")
    for name, old_qty, new_qty in zip(base.product_names, original_result.x, new_result.x):
        change = new_qty - old_qty
        arrow = "no change" if abs(change) < 1e-6 else f"{'+' if change > 0 else ''}{change:.2f}"
        print(f"  {name:<25} {old_qty:>8.2f} -> {new_qty:>8.2f}   ({arrow})")


def main():
    result = solve_lp(PETROLEUM_BASE)
    print_solution(PETROLEUM_BASE, result)
    shadow_prices(PETROLEUM_BASE, result)
    profit_coefficient_ranging(PETROLEUM_BASE, product_index=1, step=5, num_steps=8)
    price_competition_scenario(PETROLEUM_BASE, product_index=0, competitor_price_cut=10)
    price_competition_scenario(PETROLEUM_BASE, product_index=0, competitor_price_cut=25)


if __name__ == "__main__":
    main()
