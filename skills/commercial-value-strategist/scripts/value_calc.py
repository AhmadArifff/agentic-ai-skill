#!/usr/bin/env python3
"""
Zero-dependency Commercial Core-Value & Unit Economics Calculator CLI.

Provides deterministic math for:
  1. `cpm`   : Clip Content Reward / CPM campaign payout & required views modeling
  2. `saas`  : SaaS pricing, gross margin, break-even users, MRR & ARR modeling
  3. `score` : Objective Commercial Core-Value feature prioritization (1-5 scales)

All outputs are transparent mathematical models based strictly on user-supplied
assumptions (never fabricated predictions).

Usage:
  python -B skills/commercial-value-strategist/scripts/value_calc.py cpm --cpm 2.5 --target-payout 500 --clips 20 --cost-per-clip 1.5 --platform-fee-pct 10
  python -B skills/commercial-value-strategist/scripts/value_calc.py cpm --cpm 3.0 --views 350000 --clips 15 --cost-per-clip 2.0 --platform-fee-pct 10 --json
  python -B skills/commercial-value-strategist/scripts/value_calc.py saas --price 19 --api-cost 4.5 --fixed-cost 120 --users 50 --payment-fee-pct 3.5
  python -B skills/commercial-value-strategist/scripts/value_calc.py score --feature "Brief Compliance Gate" --revenue 5 --conversion 5 --differentiation 4 --effort 2
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any, Dict


def _validate_non_negative(name: str, value: float) -> None:
    if value < 0:
        raise ValueError(f"--{name} must be >= 0 (got {value})")


def _validate_pct(name: str, value: float, allow_100: bool = False) -> None:
    upper = 100.0 if allow_100 else 99.99
    if value < 0 or value > upper:
        raise ValueError(f"--{name} must be between 0 and {upper} (got {value})")


def cmd_cpm(args: argparse.Namespace) -> int:
    if args.cpm <= 0:
        raise ValueError("--cpm must be > 0")
    if args.clips <= 0:
        raise ValueError("--clips must be >= 1")
    _validate_non_negative("cost-per-clip", args.cost_per_clip)
    _validate_pct("platform-fee-pct", args.platform_fee_pct, allow_100=False)

    if args.views is None and args.target_payout is None:
        raise ValueError("Provide either --views or --target-payout")
    if args.views is not None and args.target_payout is not None:
        raise ValueError("Provide only one of --views or --target-payout, not both")

    fee_rate = args.platform_fee_pct / 100.0
    production_cost = args.clips * args.cost_per_clip
    net_multiplier = 1.0 - fee_rate

    if args.target_payout is not None:
        _validate_non_negative("target-payout", args.target_payout)
        mode = "target_payout"
        # Target payout is assumed to be net payout received after platform fee (before production cost)
        gross_payout = args.target_payout / net_multiplier
        total_views = math.ceil((gross_payout / args.cpm) * 1000.0)
        payout_after_fee = args.target_payout
    else:
        _validate_non_negative("views", args.views)
        mode = "actual_views"
        total_views = int(args.views)
        gross_payout = (total_views / 1000.0) * args.cpm
        payout_after_fee = gross_payout * net_multiplier

    platform_fee = gross_payout - payout_after_fee
    net_profit = payout_after_fee - production_cost
    avg_views_per_clip = math.ceil(total_views / args.clips)
    breakeven_gross = production_cost / net_multiplier if production_cost > 0 else 0.0
    breakeven_views = math.ceil((breakeven_gross / args.cpm) * 1000.0) if production_cost > 0 else 0
    roi_pct = ((net_profit / production_cost) * 100.0) if production_cost > 0 else None

    result: Dict[str, Any] = {
        "model": "cpm_campaign_reward",
        "mode": mode,
        "currency": args.currency,
        "inputs": {
            "cpm_rate": round(args.cpm, 4),
            "clips": args.clips,
            "cost_per_clip": round(args.cost_per_clip, 4),
            "platform_fee_pct": round(args.platform_fee_pct, 2),
        },
        "metrics": {
            "total_views": total_views,
            "avg_views_per_clip": avg_views_per_clip,
            "gross_payout": round(gross_payout, 2),
            "platform_fee": round(platform_fee, 2),
            "payout_after_fee": round(payout_after_fee, 2),
            "total_production_cost": round(production_cost, 2),
            "net_profit": round(net_profit, 2),
            "roi_pct": round(roi_pct, 2) if roi_pct is not None else None,
            "breakeven_views_total": breakeven_views,
            "breakeven_views_per_clip": math.ceil(breakeven_views / args.clips) if breakeven_views > 0 else 0,
        },
        "note": "Deterministic mathematical model based strictly on supplied assumptions.",
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        c = args.currency
        m = result["metrics"]
        print(f"CPM Campaign Model ({mode}) | Rate: {c} {args.cpm:,.2f} / 1,000 views")
        print("-" * 68)
        print(f"Total Views          : {m['total_views']:,} views ({m['avg_views_per_clip']:,} views/klip x {args.clips} klip)")
        print(f"Gross Payout         : {c} {m['gross_payout']:,.2f}")
        print(f"Platform Fee ({args.platform_fee_pct:.1f}%) : -{c} {m['platform_fee']:,.2f}")
        print(f"Payout After Fee     : {c} {m['payout_after_fee']:,.2f}")
        print(f"Production Cost      : -{c} {m['total_production_cost']:,.2f}")
        print(f"Net Profit           : {c} {m['net_profit']:,.2f}")
        if m["roi_pct"] is not None:
            print(f"ROI                  : {m['roi_pct']:.1f}%")
            print(f"Break-Even Views     : {m['breakeven_views_total']:,} views ({m['breakeven_views_per_clip']:,} views/klip)")
        else:
            print("ROI                  : N/A (production cost = 0)")
    return 0


def cmd_saas(args: argparse.Namespace) -> int:
    if args.price <= 0:
        raise ValueError("--price must be > 0")
    _validate_non_negative("api-cost", args.api_cost)
    _validate_non_negative("fixed-cost", args.fixed_cost)
    _validate_pct("payment-fee-pct", args.payment_fee_pct, allow_100=False)
    if args.users < 0:
        raise ValueError("--users must be >= 0")

    payment_fee_per_user = args.price * (args.payment_fee_pct / 100.0)
    variable_cost_per_user = args.api_cost + payment_fee_per_user
    contribution_per_user = args.price - variable_cost_per_user
    gross_margin_pct = (contribution_per_user / args.price) * 100.0

    mrr = args.price * args.users
    arr = mrr * 12.0
    total_variable = variable_cost_per_user * args.users
    net_monthly_profit = (contribution_per_user * args.users) - args.fixed_cost

    if contribution_per_user > 0:
        breakeven_users = math.ceil(args.fixed_cost / contribution_per_user) if args.fixed_cost > 0 else 0
    else:
        breakeven_users = None

    if gross_margin_pct >= 70.0:
        health = "HEALTHY_SAAS_MARGIN"
    elif gross_margin_pct >= 50.0:
        health = "ACCEPTABLE_AI_MARGIN"
    elif gross_margin_pct > 0.0:
        health = "THIN_MARGIN_WATCH_USAGE"
    else:
        health = "NEGATIVE_UNIT_ECONOMICS"

    result: Dict[str, Any] = {
        "model": "saas_unit_economics",
        "currency": args.currency,
        "inputs": {
            "monthly_price": round(args.price, 2),
            "variable_api_cost_per_user": round(args.api_cost, 2),
            "payment_fee_pct": round(args.payment_fee_pct, 2),
            "monthly_fixed_cost": round(args.fixed_cost, 2),
            "paying_users": args.users,
        },
        "metrics": {
            "payment_fee_per_user": round(payment_fee_per_user, 2),
            "variable_cost_per_user": round(variable_cost_per_user, 2),
            "contribution_per_user": round(contribution_per_user, 2),
            "gross_margin_pct": round(gross_margin_pct, 2),
            "breakeven_paying_users": breakeven_users,
            "mrr": round(mrr, 2),
            "arr": round(arr, 2),
            "monthly_variable_cost": round(total_variable, 2),
            "net_monthly_profit": round(net_monthly_profit, 2),
            "health_status": health,
        },
        "note": "Deterministic unit economics model based strictly on supplied assumptions.",
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        c = args.currency
        m = result["metrics"]
        print(f"SaaS Unit Economics | Price: {c} {args.price:,.2f}/mo | Users: {args.users:,}")
        print("-" * 68)
        print(f"Variable Cost / User : {c} {m['variable_cost_per_user']:,.2f} (API {c} {args.api_cost:,.2f} + Fee {c} {m['payment_fee_per_user']:,.2f})")
        print(f"Contribution / User  : {c} {m['contribution_per_user']:,.2f} ({m['gross_margin_pct']:.1f}% gross margin)")
        print(f"Health Status        : {m['health_status']}")
        be = f"{m['breakeven_paying_users']:,} users" if m["breakeven_paying_users"] is not None else "UNREACHABLE (negative margin)"
        print(f"Break-Even Point     : {be} (fixed cost {c} {args.fixed_cost:,.2f}/mo)")
        print(f"MRR / ARR            : {c} {m['mrr']:,.2f} / mo | {c} {m['arr']:,.2f} / yr")
        print(f"Net Monthly Profit   : {c} {m['net_monthly_profit']:,.2f}")
    return 0


def cmd_score(args: argparse.Namespace) -> int:
    for field in ("revenue", "conversion", "differentiation", "effort"):
        val = getattr(args, field)
        if val < 1 or val > 5:
            raise ValueError(f"--{field} must be an integer between 1 and 5 (got {val})")

    # Weighted value score (max 5.0): Revenue 40%, Conversion/Retention 35%, Differentiation 25%
    value_score = (args.revenue * 0.40) + (args.conversion * 0.35) + (args.differentiation * 0.25)
    # Effort-adjusted ROI index (normalized to 0..100 scale, where value=5 & effort=1 -> 100)
    roi_index = round((value_score / (0.6 + 0.4 * args.effort)) * 20.0, 1)

    if value_score >= 4.0 and roi_index >= 45.0:
        tier = "CORE_MONEY_MAKER"
        action = "Prioritas #1: Wajib kerjakan di fase inti (Core Flow)."
    elif value_score >= 3.2 and roi_index >= 35.0:
        tier = "HIGH_LEVERAGE_UPGRADE"
        action = "Kandidat kuat: Jadwalkan segera setelah alur inti stabil."
    elif args.revenue >= 3 or args.conversion >= 3:
        tier = "SUPPORTING_INFRA"
        action = "Pendukung: Kerjakan jika menjadi prasyarat teknis fitur inti."
    else:
        tier = "DEFER_LOW_ROI"
        action = "Tunda: Dampak uang rendah dibanding biaya pengerjaan."

    result: Dict[str, Any] = {
        "model": "feature_commercial_score",
        "feature": args.feature.strip(),
        "inputs": {
            "revenue_impact": args.revenue,
            "conversion_or_payout_lift": args.conversion,
            "differentiation": args.differentiation,
            "implementation_effort": args.effort,
        },
        "metrics": {
            "weighted_value_score_5": round(value_score, 2),
            "roi_index_100": roi_index,
            "priority_tier": tier,
            "recommended_action": action,
        },
    }

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        m = result["metrics"]
        print(f"Feature Value Score : {result['feature']}")
        print("-" * 68)
        print(f"Weighted Value      : {m['weighted_value_score_5']:.2f} / 5.00")
        print(f"Effort-Adjusted ROI : {m['roi_index_100']:.1f} / 100")
        print(f"Priority Tier       : {m['priority_tier']}")
        print(f"Recommendation      : {m['recommended_action']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="value_calc.py",
        description="Deterministic Commercial Core-Value, CPM Payout & SaaS Unit Economics Calculator",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_cpm = sub.add_parser("cpm", help="Model Clip Content Reward / CPM campaign payout & required views")
    p_cpm.add_argument("--cpm", type=float, required=True, help="CPM payout rate per 1,000 views")
    p_cpm.add_argument("--views", type=int, default=None, help="Actual/projected total views")
    p_cpm.add_argument("--target-payout", type=float, default=None, help="Target net payout after platform fee")
    p_cpm.add_argument("--clips", type=int, default=10, help="Number of clips produced (default: 10)")
    p_cpm.add_argument("--cost-per-clip", type=float, default=0.0, help="Production/API/render cost per clip")
    p_cpm.add_argument("--platform-fee-pct", type=float, default=0.0, help="Platform fee percentage (0..99.99)")
    p_cpm.add_argument("--currency", type=str, default="USD", help="Currency label (default: USD)")
    p_cpm.add_argument("--json", action="store_true", help="Output JSON")
    p_cpm.set_defaults(func=cmd_cpm)

    p_saas = sub.add_parser("saas", help="Model SaaS pricing, margin, break-even users & MRR/ARR")
    p_saas.add_argument("--price", type=float, required=True, help="Monthly subscription price per user")
    p_saas.add_argument("--api-cost", type=float, default=0.0, help="Monthly variable API/infra cost per active user")
    p_saas.add_argument("--fixed-cost", type=float, default=0.0, help="Monthly fixed server/tool cost")
    p_saas.add_argument("--users", type=int, default=10, help="Number of paying users")
    p_saas.add_argument("--payment-fee-pct", type=float, default=3.0, help="Payment gateway fee percentage")
    p_saas.add_argument("--currency", type=str, default="USD", help="Currency label (default: USD)")
    p_saas.add_argument("--json", action="store_true", help="Output JSON")
    p_saas.set_defaults(func=cmd_saas)

    p_score = sub.add_parser("score", help="Score a feature/menu objectively for Commercial Core Value")
    p_score.add_argument("--feature", type=str, required=True, help="Feature or menu name")
    p_score.add_argument("--revenue", type=int, required=True, help="Direct revenue / payout / savings impact (1-5)")
    p_score.add_argument("--conversion", type=int, required=True, help="Views / retention / conversion / speed lift (1-5)")
    p_score.add_argument("--differentiation", type=int, required=True, help="Competitive differentiation (1-5)")
    p_score.add_argument("--effort", type=int, required=True, help="Implementation effort (1=easy, 5=heavy)")
    p_score.add_argument("--json", action="store_true", help="Output JSON")
    p_score.set_defaults(func=cmd_score)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
