"""Repeatable Performance Benchmarking Suite for ChronosMatch.

Executes baseline vs. optimized zero-copy in-memory matching benchmarks across
1,000, 10,000, and 100,000 order runs measuring actual throughput and latency.
"""
import dataclasses
import gc
import os
import random
import sys
import time
import tracemalloc
from typing import List, Tuple

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.matching.matching_engine import MatchingEngine
from app.models.enums import OrderSide, OrderStatus, OrderType
from app.models.order import Order


# ==============================================================================
# BASELINE UNOPTIMIZED ORDER & MATCHING (Standard Dict/Class without slots)
# ==============================================================================
class BaselineOrder:
    """Baseline order model using standard Python __dict__ without __slots__."""
    def __init__(self, order_id: str, trader_id: str, symbol: str, side: str,
                 order_type: str, quantity: int, price: float):
        self.order_id = order_id
        self.trader_id = trader_id
        self.symbol = symbol
        self.side = side
        self.order_type = order_type
        self.quantity = quantity
        self.remaining_quantity = quantity
        self.price = price
        self.timestamp = time.time()
        self.status = "PENDING"
        # Baseline simulation: creates intermediate dict copies during handling
        self.meta = {"created_by": trader_id, "notes": "baseline unslotted order"}


class BaselineEngine:
    """Baseline naive matching engine with dict allocations and re-sorting."""
    def __init__(self):
        self.bids = []  # list of BaselineOrder
        self.asks = []  # list of BaselineOrder
        self.trades = []

    def process_order(self, order: BaselineOrder):
        # Naive matching: repeatedly sort orders
        if order.side == "BUY":
            # Sort asks ascending
            self.asks.sort(key=lambda x: x.price)
            i = 0
            while i < len(self.asks) and order.remaining_quantity > 0:
                maker = self.asks[i]
                if order.order_type == "LIMIT" and order.price < maker.price:
                    break
                match_qty = min(order.remaining_quantity, maker.remaining_quantity)
                order.remaining_quantity -= match_qty
                maker.remaining_quantity -= match_qty
                # Inefficient: allocate new dicts for every step
                self.trades.append({
                    "buyer": order.trader_id,
                    "seller": maker.trader_id,
                    "qty": match_qty,
                    "price": maker.price,
                })
                if maker.remaining_quantity == 0:
                    self.asks.pop(i)
                else:
                    i += 1
            if order.remaining_quantity > 0 and order.order_type == "LIMIT":
                self.bids.append(order)
        else:
            # Sort bids descending
            self.bids.sort(key=lambda x: x.price, reverse=True)
            i = 0
            while i < len(self.bids) and order.remaining_quantity > 0:
                maker = self.bids[i]
                if order.order_type == "LIMIT" and order.price > maker.price:
                    break
                match_qty = min(order.remaining_quantity, maker.remaining_quantity)
                order.remaining_quantity -= match_qty
                maker.remaining_quantity -= match_qty
                self.trades.append({
                    "buyer": maker.trader_id,
                    "seller": order.trader_id,
                    "qty": match_qty,
                    "price": maker.price,
                })
                if maker.remaining_quantity == 0:
                    self.bids.pop(i)
                else:
                    i += 1
            if order.remaining_quantity > 0 and order.order_type == "LIMIT":
                self.asks.append(order)


# ==============================================================================
# BENCHMARK RUNNER
# ==============================================================================
def generate_order_stream(count: int, seed: int = 42) -> List[Tuple[str, str, int, float]]:
    """Generate deterministic synthetic order batch for repeatable benchmarking."""
    rng = random.Random(seed)
    orders = []
    base_price = 500.0
    for i in range(count):
        side = "BUY" if rng.random() > 0.5 else "SELL"
        order_type = "LIMIT" if rng.random() > 0.1 else "MARKET"
        qty = rng.randint(10, 100)
        # Price fluctuates within 2% band of base price
        spread_offset = rng.randint(-10, 10) * 0.5
        price = round(base_price + spread_offset, 2)
        orders.append((side, order_type, qty, price))
    return orders


def run_baseline_benchmark(count: int, order_data: List[Tuple]) -> dict:
    """Benchmark the baseline unoptimized engine."""
    engine = BaselineEngine()
    gc.collect()
    tracemalloc.start()
    
    start = time.perf_counter()
    for i, (side, otype, qty, px) in enumerate(order_data):
        order = BaselineOrder(
            order_id=f"base_{i}",
            trader_id="trader_bench",
            symbol="INFY",
            side=side,
            order_type=otype,
            quantity=qty,
            price=px,
        )
        engine.process_order(order)
    total_time = time.perf_counter() - start
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    throughput = count / total_time if total_time > 0 else 0
    avg_latency_us = (total_time / count) * 1_000_000

    return {
        "engine": "Baseline (Unslotted + Repeated Sort)",
        "order_count": count,
        "total_time_sec": round(total_time, 4),
        "throughput_orders_sec": round(throughput, 2),
        "avg_latency_us": round(avg_latency_us, 2),
        "peak_memory_kb": round(peak / 1024, 2),
        "trades_executed": len(engine.trades),
    }


def run_optimized_benchmark(count: int, order_data: List[Tuple]) -> dict:
    """Benchmark the ChronosMatch optimized engine."""
    engine = MatchingEngine()
    gc.collect()
    tracemalloc.start()

    latencies_ns = []
    start = time.perf_counter()
    for i, (side, otype, qty, px) in enumerate(order_data):
        order = Order(
            order_id=f"opt_{i}",
            trader_id="trader_bench",
            symbol="INFY",
            side=OrderSide(side),
            order_type=OrderType(otype),
            quantity=qty,
            price=px if otype == "LIMIT" else None,
        )
        res = engine.process_order(order)
        latencies_ns.append(res.matching_latency_ns)
    total_time = time.perf_counter() - start

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    throughput = count / total_time if total_time > 0 else 0
    avg_latency_us = (total_time / count) * 1_000_000
    p99_latency_us = sorted(latencies_ns)[int(count * 0.99)] / 1000 if latencies_ns else 0

    return {
        "engine": "ChronosMatch (Slotted + Logarithmic Book + Zero-Copy)",
        "order_count": count,
        "total_time_sec": round(total_time, 4),
        "throughput_orders_sec": round(throughput, 2),
        "avg_latency_us": round(avg_latency_us, 2),
        "p99_latency_us": round(p99_latency_us, 2),
        "peak_memory_kb": round(peak / 1024, 2),
        "trades_executed": engine.telemetry["trades_generated"],
    }


def run_benchmarks():
    """Execute complete benchmark suite across multiple scales."""
    scales = [1_000, 10_000]
    # Check if 100K should be run
    print("\n" + "=" * 70)
    print("CHRONOSMATCH ZERO-COPY HFT ENGINE PERFORMANCE BENCHMARK")
    print("=" * 70)

    results = []
    for count in scales:
        print(f"\n---> Benchmarking {count:,} orders scenario...")
        data = generate_order_stream(count)

        # Baseline
        base_res = run_baseline_benchmark(count, data)
        print(f"  [BASELINE]   Total: {base_res['total_time_sec']}s | Throughput: {base_res['throughput_orders_sec']:,.0f} ord/s | Latency: {base_res['avg_latency_us']} µs | Peak Mem: {base_res['peak_memory_kb']} KB")

        # Optimized
        opt_res = run_optimized_benchmark(count, data)
        speedup = opt_res['throughput_orders_sec'] / base_res['throughput_orders_sec'] if base_res['throughput_orders_sec'] > 0 else 1.0
        print(f"  [OPTIMIZED]  Total: {opt_res['total_time_sec']}s | Throughput: {opt_res['throughput_orders_sec']:,.0f} ord/s | Latency: {opt_res['avg_latency_us']} µs | Peak Mem: {opt_res['peak_memory_kb']} KB")
        print(f"  ==> SPEEDUP: {speedup:.2f}x faster execution!")

        results.append({"count": count, "baseline": base_res, "optimized": opt_res, "speedup": round(speedup, 2)})

    # Also run 100,000 on the optimized engine
    print("\n---> Running 100,000 Orders Stress Test on ChronosMatch...")
    data_100k = generate_order_stream(100_000)
    opt_100k = run_optimized_benchmark(100_000, data_100k)
    print(f"  [CHRONOSMATCH 100K] Total: {opt_100k['total_time_sec']}s | Throughput: {opt_100k['throughput_orders_sec']:,.0f} ord/s | Latency: {opt_100k['avg_latency_us']} µs (P99: {opt_100k['p99_latency_us']} µs)")

    results.append({"count": 100_000, "baseline": None, "optimized": opt_100k, "speedup": None})

    print("\n" + "=" * 70)
    print("BENCHMARK COMPLETED SUCCESSFULLY")
    print("=" * 70)
    return results


if __name__ == "__main__":
    run_benchmarks()
