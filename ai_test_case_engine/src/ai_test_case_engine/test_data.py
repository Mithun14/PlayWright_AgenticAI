
"""Safe, deterministic test-data helpers. Avoid real personal data."""
import random, string

def boundary_values(minimum, maximum, step=1):
    if minimum > maximum: raise ValueError("minimum must be <= maximum")
    return sorted(set([minimum, min(minimum+step,maximum), maximum, max(minimum,maximum-step)]))

def synthetic_identifier(prefix="TEST", length=8, seed=17):
    rng=random.Random(seed)
    alphabet=string.ascii_uppercase+string.digits
    return prefix+"-"+ "".join(rng.choice(alphabet) for _ in range(length))

def data_partition(values, predicate):
    valid=[]; invalid=[]
    for value in values:
        (valid if predicate(value) else invalid).append(value)
    return {"valid":valid,"invalid":invalid}
