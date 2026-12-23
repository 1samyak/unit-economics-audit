"""Audit acquisition cohorts using observed retention, contribution and explicit CAC ranges."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: expected a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label}: expected a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{label}: expected a finite number")
    return result


def nonnegative(value, label):
    result = number(value, label)
    if result < 0:
        raise ValueError(f"{label}: cannot be negative")
    return result


def iso(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if str(parsed) != value:
        raise ValueError("date must be YYYY-MM-DD")
    return parsed


def identifier(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")
    return value.strip()


def count(value,label):
    amount=nonnegative(value,label)
    if amount!=amount.to_integral_value():
        raise ValueError(f"{label}: whole customer count required")
    return int(amount)


def analyze(data):
    cohorts=data["cohorts"]
    if not isinstance(cohorts,list) or not cohorts:
        raise ValueError("cohorts must be a nonempty list")
    names=set()
    output=[]
    for cohort in cohorts:
        key=identifier(cohort["name"],"cohort")
        if key in names:
            raise ValueError("duplicate cohort")
        names.add(key)
        acquired=count(cohort["acquired"],"acquired")
        if acquired<1:
            raise ValueError("acquired must be positive")
        low=nonnegative(cohort["acquisition_spend_low"],"acquisition spend low")
        high=nonnegative(cohort["acquisition_spend_high"],"acquisition spend high")
        if low>high:
            raise ValueError("spend range reversed")
        months=cohort["months"]
        if not isinstance(months,list) or not months:
            raise ValueError("monthly records required")
        total=Decimal(0)
        timeline=[]
        previous=acquired
        low_payback=high_payback=None
        for idx,row in enumerate(months,1):
            if count(row["month"],"month")!=idx:
                raise ValueError("monthly records must be consecutive, starting at 1")
            active=count(row["active"],"active")
            if active>acquired or active>previous:
                raise ValueError("active cohort count increased; reactivation is outside this model")
            if active==0 and nonnegative(row["revenue"],"revenue")>0:
                raise ValueError("revenue with zero active customers")
            net=nonnegative(row["revenue"],"revenue")-nonnegative(row["variable_cost"],"variable_cost")
            total+=net
            if total>=low and low_payback is None:low_payback=idx
            if total>=high and high_payback is None:high_payback=idx
            timeline.append({"month":idx,"retention":Decimal(active)/acquired,"contribution":net,
                             "cumulative_contribution_per_acquired":total/acquired})
            previous=active
        output.append({"cohort":key,"acquired":acquired,"cac_low":low/acquired,
                       "cac_high":high/acquired,"observed_contribution_per_acquired":total/acquired,
                       "first_payback_month_low_spend":low_payback,"first_payback_month_high_spend":high_payback,
                       "observed_net_after_low_spend":total-low,"observed_net_after_high_spend":total-high,
                       "timeline":timeline})
    return {"cohorts":output,"note":"Observed cohort economics only; no extrapolated lifetime value."}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON input file, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, parse_float=Decimal)
        else:
            with open(args.input, encoding="utf-8") as stream:
                data = json.load(stream, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        report = analyze(data)
        print(json.dumps(report, default=str, indent=2, sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
