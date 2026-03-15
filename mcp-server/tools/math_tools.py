from typing import Union
import json

try:
    import sympy
    from sympy import (
        symbols, sympify, simplify, expand, factor, solve,
        diff, integrate, limit, series, Matrix,
        latex, pretty, N, oo, pi, E, I,
        sqrt, Rational, Symbol, Eq,
        parse_expr,
    )
    from sympy.parsing.sympy_parser import (
        parse_expr,
        standard_transformations,
        implicit_multiplication_application,
    )
    SYMPY_AVAILABLE = True
except ImportError:
    SYMPY_AVAILABLE = False


def _no_sympy() -> dict:
    return {
        "success": False,
        "error": "sympy not installed. Run: pip install sympy",
        "result": None,
    }


def _parse(expr_str: str):
    transformations = standard_transformations + (implicit_multiplication_application,)
    return parse_expr(expr_str, transformations=transformations)


def solve_math(expression: str, operation: str = "simplify", variable: str = "x") -> dict:
    """
    Perform symbolic math operations.
    Operations: simplify | expand | factor | solve | diff | integrate | limit | series | matrix_det | evaluate | latex_render
    """
    if not SYMPY_AVAILABLE:
        return _no_sympy()

    try:
        var = Symbol(variable)

        if operation == "evaluate":
            expr = _parse(expression)
            val = N(expr)
            return {
                "success": True,
                "operation": operation,
                "input": expression,
                "result": str(val),
                "result_latex": latex(val),
                "steps": [f"Numerical evaluation of {expression}", f"= {val}"],
            }

        if operation == "simplify":
            expr = _parse(expression)
            result = simplify(expr)
            return _format(expression, result, operation, [
                f"Input: {expression}",
                f"Simplified: {result}",
            ])

        if operation == "expand":
            expr = _parse(expression)
            result = expand(expr)
            return _format(expression, result, operation, [
                f"Input: {expression}",
                f"Expanded: {result}",
            ])

        if operation == "factor":
            expr = _parse(expression)
            result = factor(expr)
            return _format(expression, result, operation, [
                f"Input: {expression}",
                f"Factored: {result}",
            ])

        if operation == "solve":
            expr = _parse(expression)
            solutions = solve(expr, var)
            return {
                "success": True,
                "operation": "solve",
                "input": expression,
                "variable": variable,
                "solutions": [str(s) for s in solutions],
                "solutions_latex": [latex(s) for s in solutions],
                "steps": [
                    f"Solve: {expression} = 0  for {variable}",
                    f"Solutions: {solutions}",
                ],
            }

        if operation == "diff":
            expr = _parse(expression)
            result = diff(expr, var)
            return _format(expression, result, operation, [
                f"d/d{variable} ({expression})",
                f"= {result}",
            ])

        if operation == "integrate":
            expr = _parse(expression)
            result = integrate(expr, var)
            return _format(expression, result, operation, [
                f"∫ ({expression}) d{variable}",
                f"= {result} + C",
            ])

        if operation == "limit":
            # expression format: "expr, point"  e.g. "sin(x)/x, 0"
            parts = expression.split(",")
            if len(parts) < 2:
                return {"success": False, "error": "For limit, use format: 'expr, point'  e.g. 'sin(x)/x, 0'"}
            expr = _parse(parts[0].strip())
            point = _parse(parts[1].strip())
            result = limit(expr, var, point)
            return _format(expression, result, operation, [
                f"lim ({variable} → {point}) {parts[0].strip()}",
                f"= {result}",
            ])

        if operation == "series":
            # format: "expr, point, order"  defaults to x=0, order=6
            parts = [p.strip() for p in expression.split(",")]
            expr = _parse(parts[0])
            point = _parse(parts[1]) if len(parts) > 1 else 0
            order = int(parts[2]) if len(parts) > 2 else 6
            result = series(expr, var, point, order)
            return _format(expression, result, operation, [
                f"Taylor series of {parts[0]} around {variable}={point} up to order {order}",
                f"= {result}",
            ])

        if operation == "latex_render":
            expr = _parse(expression)
            return {
                "success": True,
                "operation": "latex_render",
                "input": expression,
                "latex": latex(expr),
                "pretty": pretty(expr),
            }

        return {"success": False, "error": f"Unknown operation: {operation}. Choose from: simplify, expand, factor, solve, diff, integrate, limit, series, evaluate, latex_render"}

    except Exception as e:
        return {"success": False, "error": str(e), "input": expression}


def _format(inp: str, result, operation: str, steps: list) -> dict:
    return {
        "success": True,
        "operation": operation,
        "input": inp,
        "result": str(result),
        "result_latex": latex(result),
        "result_pretty": pretty(result),
        "steps": steps,
    }
