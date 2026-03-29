#!/usr/bin/env python3
"""Count-Min Sketch for frequency estimation in data streams."""
import sys, hashlib, math

class CountMinSketch:
    def __init__(self, width=1000, depth=5):
        self.w,self.d = width,depth
        self.table = [[0]*width for _ in range(depth)]
        self.total = 0
    def _hashes(self, item):
        hashes = []
        for i in range(self.d):
            h = int(hashlib.sha256(f"{i}:{item}".encode()).hexdigest()[:8], 16)
            hashes.append(h % self.w)
        return hashes
    def add(self, item, count=1):
        self.total += count
        for i, h in enumerate(self._hashes(item)):
            self.table[i][h] += count
    def estimate(self, item):
        return min(self.table[i][h] for i, h in enumerate(self._hashes(item)))
    def merge(self, other):
        for i in range(self.d):
            for j in range(self.w):
                self.table[i][j] += other.table[i][j]
        self.total += other.total

class HeavyHitters:
    def __init__(self, width=1000, depth=5, threshold=0.01):
        self.cms = CountMinSketch(width, depth)
        self.threshold = threshold; self.candidates = {}
    def add(self, item):
        self.cms.add(item)
        est = self.cms.estimate(item)
        if est >= self.threshold * self.cms.total:
            self.candidates[item] = est
    def top_k(self, k=10):
        return sorted(self.candidates.items(), key=lambda x: -x[1])[:k]

def main():
    import random; random.seed(42)
    cms = CountMinSketch(500, 5)
    # Zipf-like distribution
    items = []
    for i in range(10000):
        item = f"item_{random.choices(range(100), weights=[1/(j+1) for j in range(100)])[0]}"
        cms.add(item); items.append(item)
    from collections import Counter
    actual = Counter(items)
    for item in ["item_0","item_1","item_5","item_50","item_99"]:
        est = cms.estimate(item); real = actual.get(item, 0)
        error = abs(est-real)/max(real,1)*100
        print(f"  {item}: estimated={est}, actual={real}, error={error:.1f}%")
    print(f"  Total items: {cms.total}")

if __name__ == "__main__": main()
