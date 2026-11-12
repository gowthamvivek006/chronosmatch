"""Intelligent AI Trading Assistant Service for ChronosMatch.

Provides contextual market intelligence, order book analytics, trade guidance,
portfolio valuations, and interactive trading execution assistance.
"""
import re
from typing import Any, Dict, List, Optional
from app.core.companies import get_all_companies, get_company
from app.schemas.assistant import AssistantAction, AssistantChatRequest, AssistantChatResponse
from app.services.order_service import trading_service


class AssistantService:
    """Core AI Trading Copilot providing analytical guidance and engine automation."""

    def __init__(self):
        self._companies = get_all_companies()
        self._symbol_map = {c["symbol"].upper(): c for c in self._companies}
        self._name_map = {c["name"].lower(): c for c in self._companies}

    def process_chat(self, req: AssistantChatRequest) -> AssistantChatResponse:
        """Process incoming chat query with full contextual engine and market state awareness."""
        msg = req.message.strip().lower()
        active_sym = (req.current_symbol or "INFY").strip().upper()
        trader_id = (req.trader_id or "trader_alice").strip()

        # 1. Check if user is asking to Buy / Sell or execute an order
        trade_intent = self._detect_trade_intent(msg, active_sym)
        if trade_intent:
            return self._handle_trade_intent(trade_intent, trader_id)

        # 2. Check if user is querying their Portfolio or Balance
        if any(w in msg for w in ["portfolio", "balance", "cash", "holdings", "position", "net worth", "account"]):
            return self._handle_portfolio_query(trader_id, active_sym)

        # 3. Check educational / HFT architectural questions
        if any(re.search(r'\b' + re.escape(w) + r'\b', msg) for w in ["fifo", "priority", "zero-copy", "zero copy", "latency", "microsecond", "engine", "algorithm"]):
            return self._handle_educational_query(msg)

        if any(re.search(r'\b' + re.escape(w) + r'\b', msg) for w in ["cancelled", "pending", "status", "why cancelled", "market order"]):
            return self._handle_order_mechanics_query(msg, active_sym)

        # 4. Check if user is asking about a Sector / Category of stocks
        sector_intent = self._detect_sector_intent(msg)
        if sector_intent and any(w in msg for w in ["sector", "stocks", "companies", "list", "show me", "top", "what are"]):
            return self._handle_sector_query(sector_intent)

        # 5. Check if user mentioned a specific company or ticker
        mentioned_company = self._detect_company(msg)
        if mentioned_company:
            return self._handle_company_query(mentioned_company, active_sym)

        # 6. Check if user is asking about Order Book / Spread / Liquidity
        if any(w in msg for w in ["spread", "order book", "depth", "liquidity", "bids", "asks", "resting"]):
            return self._handle_order_book_query(active_sym)

        # If sector intent without trigger words
        if sector_intent:
            return self._handle_sector_query(sector_intent)

        # 7. Default smart assistant greeting & capabilities
        return self._handle_general_help(active_sym)

    def _detect_company(self, text: str) -> Optional[Dict[str, Any]]:
        """Identify if a company ticker or name is present in query."""
        tokens = re.findall(r'\b[A-Za-z0-9]+\b', text.upper())
        for token in tokens:
            if token in self._symbol_map:
                return self._symbol_map[token]

        # Check full company names or key phrases
        for name, comp in self._name_map.items():
            if name in text:
                return comp

        # Common company aliases
        aliases = [
            ("tata consultancy", "TCS"),
            ("tata motors", "TATAMOTORS"),
            ("tata steel", "TATASTEEL"),
            ("tata power", "TATAPOWER"),
            ("tata consumer", "TATACONSUM"),
            ("reliance", "RELIANCE"),
            ("infosys", "INFY"),
            ("hdfc bank", "HDFCBANK"),
            ("hdfc", "HDFCBANK"),
            ("icici bank", "ICICIBANK"),
            ("icici", "ICICIBANK"),
            ("state bank", "SBIN"),
            ("sbi", "SBIN"),
            ("maruti suzuki", "MARUTI"),
            ("maruti", "MARUTI"),
            ("zomato", "ZOMATO"),
            ("airtel", "BHARTIARTL"),
            ("bharti airtel", "BHARTIARTL"),
            ("dmart", "DMART"),
            ("avenue supermarts", "DMART"),
            ("sun pharma", "SUNPHARMA"),
            ("dr reddy", "DRREDDY"),
            ("bajaj finance", "BAJFINANCE"),
            ("bajaj auto", "BAJAJAUTO"),
            ("larsen", "LT"),
            ("l&t", "LT"),
            ("hindustan unilever", "HINDUNILVR"),
            ("hual", "HINDUNILVR"),
            ("asian paints", "ASIANPAINT"),
            ("mrf", "MRF"),
            ("swiggy", "SWIGGY"),
            ("paytm", "PAYTM"),
            ("suzlon", "SUZLON"),
            ("irfc", "IRFC"),
            ("rvnl", "RVNL"),
            ("bhel", "BHEL"),
            ("hal", "HAL"),
            ("bel", "BEL"),
            ("mazagon", "MAZDOCK"),
        ]
        for alias, sym in aliases:
            if re.search(r'\b' + re.escape(alias) + r'\b', text):
                return self._symbol_map.get(sym)

        return None

    def _detect_trade_intent(self, text: str, default_sym: str) -> Optional[Dict[str, Any]]:
        """Parse buy/sell intent, quantity, price, and target symbol."""
        buy_match = re.search(r'\b(buy|long|purchase)\b', text)
        sell_match = re.search(r'\b(sell|short)\b', text)

        if not buy_match and not sell_match:
            return None

        side = "BUY" if buy_match else "SELL"

        # Extract quantity
        qty_match = re.search(r'\b(\d+)\s*(shares|stocks|qty|units)?\b', text)
        qty = int(qty_match.group(1)) if qty_match else 50

        # Extract target company or use default
        comp = self._detect_company(text)
        sym = comp["symbol"] if comp else default_sym

        # Extract price if specified (e.g. "at 1850" or "@ 2900")
        px_match = re.search(r'(?:at|@|for|rs|inr|₹)\s*(\d+(?:\.\d+)?)', text)
        comp_obj = get_company(sym)
        ref_px = comp_obj["reference_price"] if comp_obj else 500.0
        price = float(px_match.group(1)) if px_match else ref_px

        return {
            "side": side,
            "quantity": qty,
            "symbol": sym,
            "price": price,
            "is_market": "market" in text
        }

    def _handle_trade_intent(self, intent: Dict[str, Any], trader_id: str) -> AssistantChatResponse:
        """Handle trade guidance and calculate required margin."""
        sym = intent["symbol"]
        side = intent["side"]
        qty = intent["quantity"]
        price = intent["price"]
        order_type = "MARKET" if intent["is_market"] else "LIMIT"

        portfolio = trading_service.get_portfolio(trader_id)
        avail_cash = portfolio.get("available_cash", 0.0)

        summary = trading_service.get_market_summary(sym)
        best_ask = summary.get("best_ask")
        best_bid = summary.get("best_bid")
        est_price = price if order_type == "LIMIT" else (best_ask or price)
        total_cost = round(qty * est_price, 2)

        reply_parts = [
            f"🛒 **Trade Plan: {side} {qty} shares of {sym}**",
            f"- **Order Type**: `{order_type}`",
            f"- **Target Price**: `₹{est_price:,.2f}`",
            f"- **Estimated Commitment**: `₹{total_cost:,.2f}`",
        ]

        actions = [
            AssistantAction(
                label=f"📝 Pre-fill {side} {qty} {sym}",
                action_type="prefill_order",
                payload={"side": side, "symbol": sym, "quantity": qty, "price": est_price, "order_type": order_type}
            ),
            AssistantAction(
                label=f"📈 View {sym} Book",
                action_type="set_symbol",
                payload={"symbol": sym}
            )
        ]

        if side == "BUY":
            if avail_cash >= total_cost:
                reply_parts.append(f"✅ **Margin Check Passed**: You have **₹{avail_cash:,.2f}** available cash (reserving ₹{total_cost:,.2f} required).")
            else:
                reply_parts.append(f"⚠️ **Margin Warning**: Required ₹{total_cost:,.2f} exceeds your available cash ₹{avail_cash:,.2f}.")
        else:
            positions = {p["symbol"]: p["available_quantity"] for p in portfolio.get("positions", [])}
            avail_shares = positions.get(sym, 0)
            if avail_shares >= qty:
                reply_parts.append(f"✅ **Holdings Check Passed**: You have **{avail_shares}** available shares of {sym} to sell.")
            else:
                reply_parts.append(f"⚠️ **Holdings Check**: You currently hold **{avail_shares}** shares of {sym}.")

        return AssistantChatResponse(
            reply="\n".join(reply_parts),
            suggested_actions=actions,
            quick_replies=[f"Check {sym} Spread", f"Seed {sym} Liquidity", "Check Portfolio"],
            data_card={
                "type": "trade_preview",
                "symbol": sym,
                "side": side,
                "quantity": qty,
                "estimated_price": est_price,
                "total_cost": total_cost,
            }
        )

    def _handle_portfolio_query(self, trader_id: str, active_sym: str) -> AssistantChatResponse:
        """Provide detailed portfolio analysis and valuation breakdown."""
        portfolio = trading_service.get_portfolio(trader_id)
        cash = portfolio.get("cash_balance", 0.0)
        locked = portfolio.get("locked_cash", 0.0)
        avail = portfolio.get("available_cash", 0.0)
        net_worth = portfolio.get("total_market_value", 0.0)
        positions = [p for p in portfolio.get("positions", []) if p["quantity"] > 0]

        reply = (
            f"💼 **Simulated Portfolio Summary ({trader_id})**\n\n"
            f"- **Cash Balance**: `₹{cash:,.2f}`\n"
            f"- **Locked Collateral**: `₹{locked:,.2f}` (tied in resting buy orders)\n"
            f"- **Available Cash**: `₹{avail:,.2f}`\n"
            f"- **Total Portfolio Net Worth**: `₹{net_worth:,.2f}`\n\n"
            f"📊 **Active Asset Holdings ({len(positions)} positions held)**:\n"
        )

        top_pos = sorted(positions, key=lambda x: x["market_value"], reverse=True)[:5]
        for p in top_pos:
            reply += f"• **{p['symbol']}**: {p['quantity']:,} shares (`₹{p['market_value']:,.2f}`)\n"

        if len(positions) > 5:
            reply += f"*(...and {len(positions) - 5} more positions across the 104-stock universe)*\n"

        actions = [
            AssistantAction(
                label=f"📈 Trade {active_sym}",
                action_type="set_symbol",
                payload={"symbol": active_sym}
            ),
            AssistantAction(
                label="⚡ Seed Active Book",
                action_type="seed_liquidity",
                payload={"symbol": active_sym}
            )
        ]

        return AssistantChatResponse(
            reply=reply,
            suggested_actions=actions,
            quick_replies=["Analyze current stock", "Top IT stocks", "How does FIFO work?"]
        )

    def _handle_company_query(self, comp: Dict[str, Any], active_sym: str) -> AssistantChatResponse:
        """Provide live market analytics for a requested company."""
        sym = comp["symbol"]
        summary = trading_service.get_market_summary(sym)
        ref_px = comp["reference_price"]
        last_px = summary.get("last_price") or ref_px
        best_bid = summary.get("best_bid")
        best_ask = summary.get("best_ask")
        spread = summary.get("spread")
        vol = summary.get("total_volume", 0)

        bid_str = f"₹{best_bid:,.2f}" if best_bid else "None (Empty Book)"
        ask_str = f"₹{best_ask:,.2f}" if best_ask else "None (Empty Book)"
        spread_str = f"₹{spread:,.2f}" if spread else "N/A"

        reply = (
            f"🏢 **{comp['name']} ({sym})**\n"
            f"*{comp['description']}*\n\n"
            f"- **Sector**: `{comp['sector']}` | **Category**: `{comp.get('category', 'NIFTY')}`\n"
            f"- **Last Traded Price**: `₹{last_px:,.2f}`\n"
            f"- **Best Bid**: `{bid_str}`\n"
            f"- **Best Ask**: `{ask_str}`\n"
            f"- **Bid-Ask Spread**: `{spread_str}`\n"
            f"- **Engine Volume**: `{vol:,} shares`\n"
        )

        actions = [
            AssistantAction(
                label=f"📈 Switch to {sym}",
                action_type="set_symbol",
                payload={"symbol": sym}
            ),
            AssistantAction(
                label=f"⚡ Seed {sym} Liquidity",
                action_type="seed_liquidity",
                payload={"symbol": sym}
            ),
            AssistantAction(
                label=f"🛒 Buy 50 {sym}",
                action_type="prefill_order",
                payload={"side": "BUY", "symbol": sym, "quantity": 50, "price": last_px, "order_type": "LIMIT"}
            )
        ]

        return AssistantChatResponse(
            reply=reply,
            suggested_actions=actions,
            quick_replies=[f"Buy 50 {sym}", f"Seed {sym} Liquidity", "Check Portfolio"],
            data_card={
                "symbol": sym,
                "name": comp["name"],
                "sector": comp["sector"],
                "last_price": last_px,
                "best_bid": best_bid,
                "best_ask": best_ask,
                "spread": spread,
            }
        )

    def _detect_sector_intent(self, text: str) -> Optional[str]:
        """Detect which sector the user wants to inspect."""
        sectors = {
            "Information Technology": ["it", "tech", "software", "technology", "infotech"],
            "Banking & Financials": ["bank", "banking", "finance", "nbfc", "lending"],
            "Energy & Utilities": ["energy", "oil", "gas", "power", "renewable", "solar", "wind"],
            "Automobile": ["auto", "automobile", "cars", "ev", "bikes", "vehicle"],
            "Consumer Goods & FMCG": ["fmcg", "consumer", "food", "retail"],
            "Healthcare & Pharma": ["pharma", "healthcare", "medicine", "drugs", "hospitals"],
            "Metals & Mining": ["metal", "metals", "steel", "mining", "iron", "aluminium"],
            "Defense & Aerospace": ["defense", "defence", "aerospace", "ship", "military"],
        }
        for sec_name, keywords in sectors.items():
            for k in keywords:
                if re.search(r'\b' + re.escape(k) + r'\b', text):
                    return sec_name
        return None

    def _handle_sector_query(self, sector: str) -> AssistantChatResponse:
        """List active companies belonging to the queried sector."""
        matching = [c for c in self._companies if c["sector"] == sector]
        reply = f"🌐 **Top Stocks in {sector} ({len(matching)} Companies)**\n\n"
        for c in matching[:8]:
            reply += f"• **{c['symbol']}** ({c['name']}): `₹{c['reference_price']:,.2f}`\n"

        top_sym = matching[0]["symbol"] if matching else "INFY"
        actions = [
            AssistantAction(
                label=f"📈 View {top_sym}",
                action_type="set_symbol",
                payload={"symbol": top_sym}
            )
        ]

        return AssistantChatResponse(
            reply=reply,
            suggested_actions=actions,
            quick_replies=[f"Analyze {top_sym}", "Show Banking stocks", "Check Portfolio"]
        )

    def _handle_order_book_query(self, active_sym: str) -> AssistantChatResponse:
        """Explain the live state of the order book for the active symbol."""
        summary = trading_service.get_market_summary(active_sym)
        depth = trading_service.get_order_book(active_sym)
        bids = depth.get("bids", [])
        asks = depth.get("asks", [])

        if not bids and not asks:
            reply = (
                f"⚠️ **Order Book for {active_sym} is Currently Empty**\n\n"
                f"There are currently zero resting bids or asks in the book. If you place a **MARKET ORDER** now, "
                f"it will be immediately cancelled because there is no counterparty liquidity.\n\n"
                f"💡 **Recommendation**: Click **⚡ Seed Liquidity** to populate tight bid/ask levels, or place a **LIMIT ORDER** to rest in the book."
            )
            actions = [
                AssistantAction(
                    label=f"⚡ Seed {active_sym} Liquidity",
                    action_type="seed_liquidity",
                    payload={"symbol": active_sym}
                )
            ]
        else:
            best_bid = summary.get("best_bid", 0.0)
            best_ask = summary.get("best_ask", 0.0)
            spread = summary.get("spread", 0.0)
            reply = (
                f"📖 **Level 2 Order Book Depth for {active_sym}**\n\n"
                f"- **Best Bid (Buyer)**: `₹{best_bid:,.2f}` ({bids[0]['quantity'] if bids else 0} shares)\n"
                f"- **Best Ask (Seller)**: `₹{best_ask:,.2f}` ({asks[0]['quantity'] if asks else 0} shares)\n"
                f"- **Spread**: `₹{spread:,.2f}`\n"
                f"- **Resting Depth**: {len(bids)} bid price levels, {len(asks)} ask price levels.\n\n"
                f"Matches are executed strictly using **Price-Time Priority (FIFO)** tie-breaking."
            )
            actions = [
                AssistantAction(
                    label=f"🛒 Buy at Best Ask (₹{best_ask:,.2f})",
                    action_type="prefill_order",
                    payload={"side": "BUY", "symbol": active_sym, "quantity": 50, "price": best_ask, "order_type": "LIMIT"}
                )
            ]

        return AssistantChatResponse(
            reply=reply,
            suggested_actions=actions,
            quick_replies=[f"Seed {active_sym} Liquidity", f"Buy 50 {active_sym}", "Explain FIFO Priority"]
        )

    def _handle_educational_query(self, text: str) -> AssistantChatResponse:
        """Explain core HFT and matching engine mechanics."""
        if "zero-copy" in text or "zero copy" in text or "latency" in text:
            reply = (
                "⚡ **Zero-Copy High-Frequency Trading Architecture**\n\n"
                "In traditional systems, orders are copied through multiple memory buffers across network, serialization, and matching layers.\n\n"
                "**ChronosMatch optimizations**:\n"
                "1. **`__slots__` Domain Models**: Eliminates Python per-instance `__dict__` overhead for direct pointer-based attribute access.\n"
                "2. **Doubly-Linked FIFO Price Levels**: O(1) order insertion and O(1) matching head dequeue.\n"
                "3. **In-Memory Cache**: Hot-path lookups stay in L1/L2 CPU cache hierarchy before asynchronous persistence.\n"
                "4. **Sub-Microsecond Latency**: Average order processing latency is under **1 microsecond (1,000 ns)**."
            )
        else:
            reply = (
                "⚖️ **Price-Time Priority & FIFO Tie-Breaking**\n\n"
                "ChronosMatch uses exchange-grade matching rules:\n\n"
                "1. **Price Priority First**:\n"
                "   - Buy orders with the highest bid price match first.\n"
                "   - Sell orders with the lowest ask price match first.\n"
                "2. **Time Priority (FIFO)**:\n"
                "   - If two orders have the exact same price, the order placed earlier gets filled first.\n"
                "   - Monotonically increasing sequences guarantee deterministic execution.\n"
                "3. **Execution Price**:\n"
                "   - The trade price is always set by the resting maker order in the book!"
            )

        return AssistantChatResponse(
            reply=reply,
            suggested_actions=[
                AssistantAction(label="⚡ Seed Liquidity", action_type="seed_liquidity")
            ],
            quick_replies=["Analyze current stock", "Why do market orders cancel?", "Check Portfolio"]
        )

    def _handle_order_mechanics_query(self, text: str, active_sym: str) -> AssistantChatResponse:
        """Clarify order lifecycle and why an order may show cancelled vs pending."""
        reply = (
            "🔍 **Order Status Mechanics Explained**\n\n"
            "• **`RESTING IN BOOK` (`PENDING`)**:\n"
            "  Applied to **LIMIT orders** waiting for a matching counterparty at your limit price. These can be cancelled at any time.\n\n"
            "• **`CANCELLED`**:\n"
            "  A **MARKET order** requires immediate execution. If there are no resting asks/bids in the order book, the unfilled portion is cancelled immediately (Fill-or-Kill) so your cash is not indefinitely trapped.\n\n"
            "• **`FILLED`**:\n"
            "  The order matched 100% of its requested quantity against resting liquidity.\n\n"
            "💡 Always check that opposite orders exist in the book before placing market orders!"
        )
        return AssistantChatResponse(
            reply=reply,
            suggested_actions=[
                AssistantAction(label=f"⚡ Seed {active_sym}", action_type="seed_liquidity", payload={"symbol": active_sym}),
                AssistantAction(label="📊 View Resting Orders", action_type="switch_tab", payload={"tab": "resting"})
            ],
            quick_replies=[f"Seed {active_sym} Liquidity", "Check Portfolio", "Analyze current stock"]
        )

    def _handle_general_help(self, active_sym: str) -> AssistantChatResponse:
        """Provide general assistant introduction and action options."""
        reply = (
            "👋 **Hello! I'm Chronos AI, your High-Frequency Trading Copilot.**\n\n"
            "I can assist you with:\n"
            "• **Stock Analysis**: Look up any of our **104 listed companies** across all sectors.\n"
            "• **Order Book Depth**: Check live bid/ask spreads, liquidity, and volume.\n"
            "• **Trade Calculations**: Calculate required margin and prefill buy/sell orders.\n"
            "• **Portfolio Review**: Track cash balances, locked collateral, and position valuations.\n"
            "• **HFT Mechanics**: Learn about Price-Time FIFO matching and sub-microsecond latency.\n\n"
            f"What would you like to explore regarding **{active_sym}** or other companies?"
        )
        return AssistantChatResponse(
            reply=reply,
            suggested_actions=[
                AssistantAction(label=f"📊 Analyze {active_sym}", action_type="set_symbol", payload={"symbol": active_sym}),
                AssistantAction(label=f"⚡ Seed {active_sym} Liquidity", action_type="seed_liquidity", payload={"symbol": active_sym}),
                AssistantAction(label="💼 Check Portfolio", action_type="view_portfolio")
            ],
            quick_replies=[f"Analyze {active_sym}", "Show Banking stocks", "Check Portfolio", "Explain FIFO Priority"]
        )


# Global singleton instance
assistant_service = AssistantService()
