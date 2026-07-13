# LP Production & Price-Competition Solver

A small Python command-line tool that solves a linear programming
product-mix problem (based on a petroleum production planning
example from my Quantitative Methods coursework), and extends it
with a simple price-competition scenario.

## What it does

1. **Solves the LP** — maximizes profit for a two-product refinery
   (Regular vs Premium gasoline) subject to crude oil and refining
   hour constraints, using `scipy.optimize.linprog`.
2. **Sensitivity analysis** — reports the shadow price of each
   constraint (how much one more unit of crude oil or refining time
   is worth).
3. **Profit-coefficient ranging** — re-solves the LP at nearby
   profit values to show how far a product's margin can move before
   the optimal production plan changes.
4. **Price competition scenario** — models a competitor forcing a
   price cut on one product, and shows how the optimal mix and total
   profit shift in response.

## Example problem

Two products, two constraints:

| | Regular Gasoline | Premium Gasoline | Available |
|---|---|---|---|
| Profit per unit | 30 | 50 | — |
| Crude oil (barrels) | 1 | 1 | 120 |
| Refining hours | 2 | 4 | 300 |

## Running it

```bash
pip install scipy numpy
python3 lp_solver.py
