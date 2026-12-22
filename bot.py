def rsi(c):
    return 50.0 if len(c) < 16 else 100.0 if sum(-x for x in [c[i]-c[i-1] for i in range(len(c)-14, len(c))] if x < 0) == 0 else 100 - (100 / (1 + (sum(x for x in [c[i]-c[i-1] for i in range(len(c)-14, len(c))] if x > 0) / 14) / (sum(-x for x in [c[i]-c[i-1] for i in range(len(c)-14, len(c))] if x < 0) / 14)))
