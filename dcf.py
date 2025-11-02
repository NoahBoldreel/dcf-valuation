#!/usr/bin/env python3
# ------------- DCF Valuation model ------------- #

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence, Tuple
import argparse
import math
import sys


# -------------Data container ------------- #

@dataclass
class DCFInputs:
    """
    The inputs required, for the DCF:

    Inputs:
    ----------
    fcfs : list[float]
        Free cash flow forecast (years 1..T). Needs to be same currency, or the result will be inaccurate.
    wacc : float
        WACC, your "Weighted Average Cost of Capital". Input must be a decimal and >0.
    g : float
        Your terminal growth rate, must be a decimal and must be < wacc. (Gordon model)
    net_debt : float
        Your net debt, subtracted from the EV to arrive at a equity value.
    shares_outstanding : float
        Numbers of shares, it's used to convert the equity value into value per share.
    minority_interests : float
        Optional adjustment if your EV includes any minorities you don't own. (Subtracted from EV)
    currency_label : str
        Your currency label that you want to appear in the report.
    """
    fcfs: List[float]
    wacc: float
    g: float
    net_debt: float = 0.0
    shares_outstanding: float = 1.0
    minority_interests: float = 0.0
    currency_label: str = "DKK m"

    def validate(self) -> None:
        if not self.fcfs or len(self.fcfs) < 3:
            raise ValueError("Provide at least 3 years of FCF for a meaningful DCF.")
        if any(not isinstance(x, (int, float)) or math.isnan(x) for x in self.fcfs):
            raise ValueError("All FCF values must be numeric.")
        if self.wacc <= 0:
            raise ValueError("WACC must be > 0.")
        if self.g >= self.wacc:
            raise ValueError("Terminal growth rate g must be < WACC for use of the Gordon model.")
        if self.shares_outstanding <= 0:
            raise ValueError("Shares outstanding must be > 0.")


# ------------- Core math ------------- #

def present_value_series(cashflows: Sequence[float], discount: float) -> float:
    """
    Discount a series of cash flows occurring at the end of each year.

    PV = Σ CF_t / (1 + r)^t
    """
    return sum(cf / ((1 + discount) ** t) for t, cf in enumerate(cashflows, start=1))
def terminal_value_gordon(fcf_T: float, g: float, wacc: float) -> float:
    """
    Gordon Growth terminal value at the end of year T:

        TV_T = FCF_{T+1} / (WACC - g)  with  FCF_{T+1} = FCF_T * (1 + g)

    This will return the value at time T, therefore not discounted back to today.
    """
    fcf_T_plus_1 = fcf_T * (1 + g)
    return fcf_T_plus_1 / (wacc - g)
def dcf_ev(inputs: DCFInputs) -> Tuple[float, float, float]:
    """
    Compute Enterprise Value and return a tuple:
        (EV, PV_of_explicit_FCF, PV_of_terminal_value)

    The terminal value is made using the Gordon Growth model and then discounted back.
    """
    inputs.validate()

    # Your present value of the forecast period.
    pv_fcfs = present_value_series(inputs.fcfs, inputs.wacc)

    # Terminal value at T, then is discounted back T years.
    tv_T = terminal_value_gordon(inputs.fcfs[-1], inputs.g, inputs.wacc)
    T = len(inputs.fcfs)
    pv_tv = tv_T / ((1 + inputs.wacc) ** T)

    ev = pv_fcfs + pv_tv
    return ev, pv_fcfs, pv_tv
def equity_value_from_ev(ev: float, net_debt: float, minority_interests: float = 0.0) -> float:

    return ev - net_debt - minority_interests

def price_per_share(equity_value: float, shares_outstanding: float) -> float:
    """Remember to keep units consistent"""
    return equity_value / shares_outstanding


# ------------- Presentation ------------- #

def fmt_money(x: float) -> str:
    """Readable money formatting."""
    return f"{x:,.0f}".replace(",", " ")


def print_report(inputs: DCFInputs) -> None:
   
    ev, pv_fcfs, pv_tv = dcf_ev(inputs)
    eq = equity_value_from_ev(ev, inputs.net_debt, inputs.minority_interests)
    pps = price_per_share(eq, inputs.shares_outstanding)

    cur = inputs.currency_label

    print("=== DCF RESULT ===")
    print(f"PV of explicit FCFs : {fmt_money(pv_fcfs)} {cur}")
    print(f"PV of terminal value: {fmt_money(pv_tv)} {cur}")
    print(f"Enterprise Value    : {fmt_money(ev)} {cur}")
    print(f"Equity Value        : {fmt_money(eq)} {cur}")
    print(f"Value per share     : {pps:,.2f}\n")


def sensitivity_ev(inputs: DCFInputs,
                   wacc_values: Sequence[float],
                   g_values: Sequence[float]) -> List[List[float]]:
    matrix: List[List[float]] = []
    for w in wacc_values:
        row: List[float] = []
        for gg in g_values:
            try:
                tmp = DCFInputs(
                    fcfs=inputs.fcfs,
                    wacc=w,
                    g=gg,
                    net_debt=inputs.net_debt,
                    shares_outstanding=inputs.shares_outstanding,
                    minority_interests=inputs.minority_interests,
                    currency_label=inputs.currency_label,
                )
                ev, _, _ = dcf_ev(tmp)
                row.append(ev)
            except ValueError:
                row.append(float("nan"))
        matrix.append(row)
    return matrix


def print_sensitivity_table(inputs: DCFInputs,
                            wacc_values: Sequence[float],
                            g_values: Sequence[float]) -> None:
    print("Sensitivity (EV) — rows=WACC, cols=g")
    header = "          " + "".join([f" g={g:>4.1%} " for g in g_values])
    print(header)
    for i, w in enumerate(wacc_values):
        row_evs = sensitivity_ev(inputs, [w], g_values)[0]
        formatted = "".join(f"{fmt_money(v):>8} " if not math.isnan(v) else f"{'n/a':>8} "
                            for v in row_evs)
        print(f"WACC={w:>4.1%}  {formatted}")
    print()


# -------------CLI plumbing ------------- #

def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simple, readable DCF valuation (FCFF + Gordon terminal)."
    )
    parser.add_argument("--demo", action="store_true",
                        help="Run with a little built-in example.")
    parser.add_argument("--fcfs", type=str, default="",
                        help="Comma separated FCFs, examples: 90,95,100,105,110")
    parser.add_argument("--wacc", type=float, default=0.08,
                        help="WACC as decimal (Example: 0,1 for 10%).")
    parser.add_argument("--g", type=float, default=0.02,
                        help="Terminal growth also as a decimal (Example: 0.2 for 20%).")
    parser.add_argument("--net-debt", type=float, default=500.0,
                        help="Net debt (same units as FCFs).")
    parser.add_argument("--shares", type=float, default=100.0,
                        help="Shares outstanding (same units as your equity value units).")
    parser.add_argument("--minorities", type=float, default=0.0,
                        help="Minority interests to subtract from EV (completely optional).")
    parser.add_argument("--currency", type=str, default="DKK m",
                        help='Label for currency units, example: "DKK m".')
    parser.add_argument("--sens", action="store_true",
                        help="Print a small EV sensitivity table for WACC×g.")
    return parser.parse_args(argv)


def inputs_from_args(ns: argparse.Namespace) -> DCFInputs:
    if ns.demo:
        fcfs = [90, 95, 100, 105, 110]  # simple and realistic growth
        wacc = 0.08
        g = 0.02
        net_debt = 500.0
        shares = 100.0
        minorities = 0.0
        currency = "DKK m"
    else:
        fcfs = [float(x.strip()) for x in ns.fcfs.split(",")] if ns.fcfs else []
        wacc = ns.wacc
        g = ns.g
        net_debt = ns.net_debt
        shares = ns.shares
        minorities = ns.minorities
        currency = ns.currency

    return DCFInputs(
        fcfs=fcfs,
        wacc=wacc,
        g=g,
        net_debt=net_debt,
        shares_outstanding=shares,
        minority_interests=minorities,
        currency_label=currency,
    )


def main(argv: Sequence[str] | None = None) -> int:
    ns = parse_args(sys.argv[1:] if argv is None else argv)
    inputs = inputs_from_args(ns)

    try:
        print_report(inputs)
        if ns.sens or ns.demo:
            wacc_vals = [round(x, 3) for x in (inputs.wacc - 0.02,
                                               inputs.wacc - 0.01,
                                               inputs.wacc,
                                               inputs.wacc + 0.01,
                                               inputs.wacc + 0.02)]
            g_vals = [round(x, 3) for x in (inputs.g - 0.01,
                                            inputs.g - 0.005,
                                            inputs.g,
                                            inputs.g + 0.005,
                                            inputs.g + 0.01)]
            g_vals = [x for x in g_vals if x > -0.001]
            print_sensitivity_table(inputs, wacc_vals, g_vals)
        return 0
    except ValueError as e:
        print(f"[Input error] {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())