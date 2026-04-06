import random
from datetime import datetime, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from backend.strategies.models import Trader, Strategy, StrategyRule
from backend.backtesting.models import BacktestResult, Trade
from backend.alerts.models import Alert


class Command(BaseCommand):
    help = "Seed database with demo traders, strategies, backtest results, and alerts"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")

        self._create_traders()
        self._create_strategies()
        self._create_backtest_results()
        self._create_alerts()

        self.stdout.write(self.style.SUCCESS("Database seeded successfully!"))

    def _create_traders(self):
        traders_data = [
            {
                "name": "Raja Banks",
                "bio": "Known for his Liquidity Sweep and Smart Money Concepts approach to trading Gold (XAUUSD). Focuses on session-based setups and order block entries.",
                "youtube_channel_url": "https://youtube.com/@rajabanks",
                "subscriber_count": "520K+",
                "is_featured": True,
            },
            {
                "name": "Booming Bull",
                "bio": "Break of Structure (BOS) specialist. Teaches a systematic approach to identifying trend shifts and order flow entries on Gold.",
                "youtube_channel_url": "https://youtube.com/@boomingbull",
                "subscriber_count": "380K+",
                "is_featured": True,
            },
            {
                "name": "ICT",
                "bio": "The Inner Circle Trader. Creator of ICT methodology including Silver Bullet, Killzones, Fair Value Gaps, and Optimal Trade Entry concepts.",
                "youtube_channel_url": "https://youtube.com/@ict",
                "subscriber_count": "1.2M+",
                "is_featured": True,
            },
            {
                "name": "MentFX",
                "bio": "Combines Fibonacci retracements with order block analysis. Known for high R:R swing trade setups on Gold and major forex pairs.",
                "youtube_channel_url": "https://youtube.com/@mentfx",
                "subscriber_count": "290K+",
                "is_featured": False,
            },
            {
                "name": "TradeWithPat",
                "bio": "EMA-based pullback strategy trader. Simplifies trading with moving average confluence and clean price action entries.",
                "youtube_channel_url": "https://youtube.com/@tradewithpat",
                "subscriber_count": "180K+",
                "is_featured": False,
            },
            {
                "name": "SMC Trader",
                "bio": "Pure Smart Money Concepts trader focusing on institutional order flow, supply/demand zones, and liquidity pools on Gold.",
                "youtube_channel_url": "https://youtube.com/@smctrader",
                "subscriber_count": "420K+",
                "is_featured": True,
            },
        ]

        for data in traders_data:
            Trader.objects.update_or_create(name=data["name"], defaults=data)
            self.stdout.write(f"  Trader: {data['name']}")

    def _create_strategies(self):
        strategies_data = [
            {
                "trader": "Raja Banks",
                "name": "Liquidity Sweep Entry",
                "description": "Wait for price to sweep previous session highs/lows, then enter on the market structure shift with an order block entry. Stop loss below the sweep, take profit at the next liquidity pool.",
                "market": "XAUUSD",
                "timeframes": ["15m", "1h"],
                "style": "day_trade",
                "session": "london",
                "is_mechanical": True,
                "is_featured": True,
                "video_source_url": "https://youtube.com/watch?v=example1",
                "rules": [
                    ("filter", "Identify previous session high/low (Asian range)"),
                    ("filter", "Wait for price to sweep (take out) that level"),
                    ("entry", "Look for Break of Structure (BOS) after the sweep"),
                    ("entry", "Place limit order at the order block in the reversal zone"),
                    ("stop_loss", "Set stop loss below/above the liquidity sweep wick"),
                    ("take_profit", "Target the next liquidity zone (opposing session high/low)"),
                ],
            },
            {
                "trader": "Raja Banks",
                "name": "Asian Session Trap",
                "description": "Identifies false breakouts of the Asian session range during London open. Enters on the reversal with tight risk for a move back through the range.",
                "market": "XAUUSD",
                "timeframes": ["5m", "15m"],
                "style": "scalping",
                "session": "london",
                "is_mechanical": True,
                "is_featured": False,
                "video_source_url": "https://youtube.com/watch?v=example2",
                "rules": [
                    ("filter", "Mark the Asian session high and low"),
                    ("filter", "Wait for London open to break one side"),
                    ("entry", "If price quickly reverses back inside the range, enter"),
                    ("stop_loss", "Stop loss 2-3 pips beyond the false breakout wick"),
                    ("take_profit", "Target the opposite side of the Asian range"),
                ],
            },
            {
                "trader": "Booming Bull",
                "name": "Break of Structure Entry",
                "description": "Systematic trend-following approach. Wait for a clear Break of Structure, then enter on the pullback to the last order block. Works best in trending sessions.",
                "market": "XAUUSD",
                "timeframes": ["15m", "1h", "4h"],
                "style": "day_trade",
                "session": "new_york",
                "is_mechanical": True,
                "is_featured": True,
                "video_source_url": "https://youtube.com/watch?v=example3",
                "rules": [
                    ("filter", "Identify the current market structure (HH/HL or LH/LL)"),
                    ("filter", "Wait for a clear Break of Structure (swing point violation)"),
                    ("entry", "Enter on pullback to the order block that caused the BOS"),
                    ("entry", "Confirm with a lower timeframe entry pattern (engulfing/pin bar)"),
                    ("stop_loss", "Stop loss below/above the order block"),
                    ("take_profit", "Target the next swing high/low or 1:3 risk-reward"),
                ],
            },
            {
                "trader": "ICT",
                "name": "Silver Bullet Strategy",
                "description": "ICT's time-based setup that targets specific 1-hour windows (10-11 AM, 2-3 PM NY time) where institutional moves commonly occur. Uses Fair Value Gaps as entry.",
                "market": "XAUUSD",
                "timeframes": ["5m", "15m"],
                "style": "day_trade",
                "session": "new_york",
                "is_mechanical": True,
                "is_featured": True,
                "video_source_url": "https://youtube.com/watch?v=example4",
                "rules": [
                    ("filter", "Only trade during Silver Bullet windows: 10-11 AM or 2-3 PM NY time"),
                    ("filter", "Identify the draw on liquidity (where price is likely heading)"),
                    ("entry", "Wait for a Fair Value Gap (FVG) to form in the direction of the draw"),
                    ("entry", "Enter at the 50% level of the FVG (consequent encroachment)"),
                    ("stop_loss", "Stop loss beyond the FVG boundaries"),
                    ("take_profit", "Target the liquidity pool identified in step 2"),
                ],
            },
            {
                "trader": "ICT",
                "name": "Optimal Trade Entry (OTE)",
                "description": "Uses the 62-79% Fibonacci retracement zone combined with order blocks for high-probability reversal entries. A cornerstone of ICT methodology.",
                "market": "XAUUSD",
                "timeframes": ["1h", "4h"],
                "style": "swing",
                "session": "all",
                "is_mechanical": False,
                "is_featured": False,
                "video_source_url": "https://youtube.com/watch?v=example5",
                "rules": [
                    ("filter", "Identify a strong impulsive move (displacement)"),
                    ("filter", "Draw Fibonacci from the swing low to swing high (or vice versa)"),
                    ("entry", "Wait for price to retrace to the 62-79% zone (OTE zone)"),
                    ("entry", "Look for an order block or FVG within the OTE zone for confirmation"),
                    ("stop_loss", "Stop loss below the swing low (beyond the 100% Fib level)"),
                    ("take_profit", "Target -27% to -62% Fibonacci extension levels"),
                ],
            },
            {
                "trader": "MentFX",
                "name": "Fibonacci Order Block Confluence",
                "description": "Combines Fibonacci golden zone (61.8-78.6%) with institutional order blocks. When both align, it creates high-probability reversal zones for swing entries.",
                "market": "XAUUSD",
                "timeframes": ["4h", "1d"],
                "style": "swing",
                "session": "all",
                "is_mechanical": False,
                "is_featured": False,
                "video_source_url": "https://youtube.com/watch?v=example6",
                "rules": [
                    ("filter", "Identify the higher timeframe trend direction on Daily chart"),
                    ("filter", "Draw Fibonacci from the major swing points"),
                    ("entry", "Find where 61.8-78.6% Fib zone overlaps with an order block"),
                    ("entry", "Enter on lower timeframe confirmation (4H engulfing candle)"),
                    ("stop_loss", "Stop loss below the order block / beyond 100% Fib"),
                    ("take_profit", "Target previous highs/lows or Fib extension levels"),
                ],
            },
            {
                "trader": "TradeWithPat",
                "name": "EMA Pullback Strategy",
                "description": "Simple and effective trend-following strategy using 20 and 50 EMA. Enter when price pulls back to the EMA zone in a trending market. Great for beginners.",
                "market": "XAUUSD",
                "timeframes": ["1h", "4h"],
                "style": "day_trade",
                "session": "all",
                "is_mechanical": True,
                "is_featured": False,
                "video_source_url": "https://youtube.com/watch?v=example7",
                "rules": [
                    ("filter", "20 EMA must be above 50 EMA for buys (below for sells)"),
                    ("filter", "Price must be trending — making HH/HL or LH/LL"),
                    ("entry", "Wait for price to pull back and touch the 20 or 50 EMA"),
                    ("entry", "Enter on a bullish/bearish rejection candle at the EMA"),
                    ("stop_loss", "Stop loss below the 50 EMA or recent swing low"),
                    ("take_profit", "Target previous swing high/low or 1:2 risk-reward"),
                ],
            },
            {
                "trader": "SMC Trader",
                "name": "Supply & Demand Zone Entry",
                "description": "Identifies institutional supply and demand zones where banks placed large orders. Enters when price returns to these zones with confirmation.",
                "market": "XAUUSD",
                "timeframes": ["1h", "4h"],
                "style": "day_trade",
                "session": "london",
                "is_mechanical": True,
                "is_featured": True,
                "video_source_url": "https://youtube.com/watch?v=example8",
                "rules": [
                    ("filter", "Identify fresh supply/demand zones (unmitigated)"),
                    ("filter", "Zone must have caused a strong impulsive move away"),
                    ("entry", "Wait for price to return to the zone for the first time"),
                    ("entry", "Enter with a limit order at the edge of the zone"),
                    ("stop_loss", "Stop loss beyond the opposite edge of the zone"),
                    ("take_profit", "Target the opposing zone or 1:3 risk-reward minimum"),
                ],
            },
        ]

        for data in strategies_data:
            trader = Trader.objects.get(name=data.pop("trader"))
            rules_data = data.pop("rules")
            strategy, _ = Strategy.objects.update_or_create(
                trader=trader, name=data["name"], defaults=data
            )

            if not strategy.rules.exists():
                for i, (rule_type, description) in enumerate(rules_data, 1):
                    StrategyRule.objects.create(
                        strategy=strategy,
                        step_number=i,
                        rule_type=rule_type,
                        description=description,
                    )

            self.stdout.write(f"  Strategy: {strategy.name} ({trader.name})")

    def _create_backtest_results(self):
        backtest_profiles = {
            "Liquidity Sweep Entry": {
                "win_rate": 72.4, "profit_factor": 2.14, "total_pnl": 4230,
                "max_drawdown": 8.2, "avg_rr": 2.3, "trades": 289,
                "session_best": "london",
            },
            "Asian Session Trap": {
                "win_rate": 64.8, "profit_factor": 1.67, "total_pnl": 1850,
                "max_drawdown": 11.5, "avg_rr": 1.8, "trades": 312,
                "session_best": "london",
            },
            "Break of Structure Entry": {
                "win_rate": 68.1, "profit_factor": 1.89, "total_pnl": 3810,
                "max_drawdown": 12.4, "avg_rr": 3.1, "trades": 341,
                "session_best": "new_york",
            },
            "Silver Bullet Strategy": {
                "win_rate": 65.7, "profit_factor": 1.95, "total_pnl": 2950,
                "max_drawdown": 9.8, "avg_rr": 2.8, "trades": 198,
                "session_best": "new_york",
            },
            "Optimal Trade Entry (OTE)": {
                "win_rate": 61.3, "profit_factor": 1.72, "total_pnl": 2100,
                "max_drawdown": 14.1, "avg_rr": 2.5, "trades": 156,
                "session_best": "new_york",
            },
            "Fibonacci Order Block Confluence": {
                "win_rate": 58.9, "profit_factor": 1.58, "total_pnl": 1620,
                "max_drawdown": 15.7, "avg_rr": 3.4, "trades": 124,
                "session_best": "london",
            },
            "EMA Pullback Strategy": {
                "win_rate": 54.3, "profit_factor": 1.32, "total_pnl": -280,
                "max_drawdown": 18.3, "avg_rr": 1.9, "trades": 402,
                "session_best": "all",
            },
            "Supply & Demand Zone Entry": {
                "win_rate": 63.2, "profit_factor": 1.78, "total_pnl": 2540,
                "max_drawdown": 10.6, "avg_rr": 2.1, "trades": 267,
                "session_best": "london",
            },
        }

        now = timezone.now()
        period_end = now.date()
        period_start = period_end - timedelta(days=180)

        for strategy_name, profile in backtest_profiles.items():
            try:
                strategy = Strategy.objects.get(name=strategy_name)
            except Strategy.DoesNotExist:
                continue

            total = profile["trades"]
            wins = int(total * profile["win_rate"] / 100)
            losses = total - wins

            months = []
            for m in range(6):
                month_date = (now - timedelta(days=30 * (5 - m))).strftime("%b %Y")
                m_trades = total // 6 + random.randint(-3, 3)
                m_wins = int(m_trades * (profile["win_rate"] / 100) + random.uniform(-5, 5))
                m_wins = max(0, min(m_trades, m_wins))
                m_losses = m_trades - m_wins
                m_wr = round(m_wins / m_trades * 100, 1) if m_trades else 0
                m_pnl = round(profile["total_pnl"] / 6 + random.uniform(-300, 300), 2)
                months.append({
                    "month": month_date, "trades": m_trades,
                    "wins": m_wins, "losses": m_losses,
                    "win_rate": m_wr, "pnl": m_pnl,
                })

            best_month = max(months, key=lambda x: x["pnl"])["month"]
            worst_month = min(months, key=lambda x: x["pnl"])["month"]

            session_data = {}
            for sess in ["london", "new_york", "asian"]:
                if sess == profile["session_best"]:
                    s_wr = profile["win_rate"] + random.uniform(2, 6)
                else:
                    s_wr = profile["win_rate"] - random.uniform(5, 15)
                session_data[sess] = {
                    "win_rate": round(max(40, min(90, s_wr)), 1),
                    "trades": total // 3 + random.randint(-10, 10),
                }

            day_data = {}
            for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]:
                d_wr = profile["win_rate"] + random.uniform(-10, 10)
                day_data[day] = {
                    "win_rate": round(max(40, min(85, d_wr)), 1),
                    "trades": total // 5 + random.randint(-5, 5),
                }

            equity = []
            balance = 10000
            for d in range(180):
                date = (period_start + timedelta(days=d)).isoformat()
                change = random.uniform(-80, 120) * (1 if profile["total_pnl"] > 0 else -0.3)
                balance += change
                balance = max(8000, balance)
                equity.append({"date": date, "balance": round(balance, 2)})

            bt, _ = BacktestResult.objects.update_or_create(
                strategy=strategy,
                is_latest=True,
                defaults={
                    "period_start": period_start,
                    "period_end": period_end,
                    "total_trades": total,
                    "winning_trades": wins,
                    "losing_trades": losses,
                    "win_rate": Decimal(str(profile["win_rate"])),
                    "profit_factor": Decimal(str(profile["profit_factor"])),
                    "total_pnl": Decimal(str(profile["total_pnl"])),
                    "max_drawdown": Decimal(str(profile["max_drawdown"])),
                    "avg_rr_ratio": Decimal(str(profile["avg_rr"])),
                    "sharpe_ratio": Decimal(str(round(random.uniform(0.8, 2.2), 2))),
                    "best_month": best_month,
                    "worst_month": worst_month,
                    "monthly_breakdown": months,
                    "session_breakdown": session_data,
                    "day_breakdown": day_data,
                    "equity_curve_data": equity,
                },
            )

            if not bt.trades.exists():
                self._generate_trades(bt, strategy, profile, period_start, period_end)

            self.stdout.write(f"  Backtest: {strategy_name} — {profile['win_rate']}% win rate")

    def _generate_trades(self, backtest, strategy, profile, start, end):
        sessions = ["london", "new_york", "asian"]
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        num_sample = min(50, profile["trades"])

        for i in range(num_sample):
            is_win = random.random() < (profile["win_rate"] / 100)
            direction = random.choice(["long", "short"])
            base_price = Decimal(str(round(random.uniform(2280, 2400), 2)))
            risk = Decimal(str(round(random.uniform(3, 12), 2)))

            if direction == "long":
                entry = base_price
                sl = entry - risk
                if is_win:
                    rr = Decimal(str(round(random.uniform(1.5, 4.0), 2)))
                    tp = entry + risk * rr
                    exit_price = entry + risk * rr * Decimal(str(random.uniform(0.7, 1.1)))
                else:
                    tp = entry + risk * 2
                    exit_price = sl - Decimal(str(random.uniform(0, 2)))
                    rr = Decimal(str(round(random.uniform(-1.2, -0.3), 2)))
            else:
                entry = base_price
                sl = entry + risk
                if is_win:
                    rr = Decimal(str(round(random.uniform(1.5, 4.0), 2)))
                    tp = entry - risk * rr
                    exit_price = entry - risk * rr * Decimal(str(random.uniform(0.7, 1.1)))
                else:
                    tp = entry - risk * 2
                    exit_price = sl + Decimal(str(random.uniform(0, 2)))
                    rr = Decimal(str(round(random.uniform(-1.2, -0.3), 2)))

            pnl = float(exit_price - entry) if direction == "long" else float(entry - exit_price)
            days_offset = random.randint(0, (end - start).days)
            entry_time = timezone.now() - timedelta(days=days_offset, hours=random.randint(0, 23))

            Trade.objects.create(
                backtest=backtest,
                strategy=strategy,
                direction=direction,
                entry_price=entry,
                stop_loss=sl,
                take_profit=tp,
                exit_price=exit_price,
                pnl=Decimal(str(round(pnl, 2))),
                rr_ratio=abs(rr),
                result="win" if is_win else "loss",
                entry_time=entry_time,
                exit_time=entry_time + timedelta(minutes=random.randint(15, 480)),
                session=random.choice(sessions),
                day_of_week=random.choice(days),
            )

    def _create_alerts(self):
        strategies = Strategy.objects.filter(status="active")[:4]
        signals = [
            ("buy", Decimal("2341.50"), Decimal("2332.00"), Decimal("2356.00"), 82, "active"),
            ("sell", Decimal("2389.75"), Decimal("2396.00"), Decimal("2365.00"), 76, "triggered"),
            ("buy", Decimal("2312.30"), Decimal("2305.00"), Decimal("2328.00"), 71, "triggered"),
            ("sell", Decimal("2355.80"), Decimal("2362.00"), Decimal("2338.00"), 68, "expired"),
        ]

        results = [None, "win", "win", "loss"]
        exit_prices = [None, Decimal("2367.40"), Decimal("2326.80"), Decimal("2361.50")]

        for i, strategy in enumerate(strategies):
            signal = signals[i]
            Alert.objects.update_or_create(
                strategy=strategy,
                entry_price=signal[1],
                defaults={
                    "symbol": "XAUUSD",
                    "timeframe": "15m",
                    "signal_type": signal[0],
                    "stop_loss": signal[2],
                    "take_profit": signal[3],
                    "confidence_score": signal[4],
                    "status": signal[5],
                    "result": results[i] or "pending",
                    "exit_price": exit_prices[i],
                    "triggered_at": timezone.now() - timedelta(minutes=random.randint(10, 480)),
                },
            )
            self.stdout.write(f"  Alert: {strategy.name} — {signal[0].upper()} @ {signal[1]}")
