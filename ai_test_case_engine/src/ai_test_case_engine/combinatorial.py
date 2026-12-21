
"""Constraint-aware combinatorial helpers with explicit size limits."""
from itertools import product, combinations

def cartesian_cases(parameters, max_rows=10000):
    keys=list(parameters)
    total=1
    for k in keys: total *= len(parameters[k])
    rows=[]
    for i, values in enumerate(product(*(parameters[k] for k in keys))):
        if i >= max_rows: break
        rows.append(dict(zip(keys, values)))
    return {"rows":rows,"theoretical_count":total,"generated_count":len(rows),
            "truncated":total>max_rows,"strategy":"cartesian"}

def pairwise_cases(parameters, max_rows=10000):
    """Greedy pairwise covering array for categorical parameter values."""
    keys=list(parameters)
    if len(keys)<2:
        return cartesian_cases(parameters,max_rows)
    pairs=set()
    for a,b in combinations(keys,2):
        for va in parameters[a]:
            for vb in parameters[b]:
                pairs.add((a,va,b,vb))
    candidates=list(product(*(parameters[k] for k in keys)))
    selected=[]
    while pairs and len(selected)<max_rows:
        best=None; best_cover=set()
        for row in candidates:
            covered=set()
            d=dict(zip(keys,row))
            for a,b in combinations(keys,2):
                item=(a,d[a],b,d[b])
                if item in pairs: covered.add(item)
            if len(covered)>len(best_cover):
                best=row; best_cover=covered
        if best is None or not best_cover: break
        selected.append(dict(zip(keys,best)))
        pairs -= best_cover
        candidates.remove(best)
    return {"rows":selected,"uncovered_pairs":[list(map(str,p)) for p in sorted(pairs,key=str)],
            "theoretical_count":len(list(product(*(parameters[k] for k in keys)))),
            "generated_count":len(selected),"truncated":bool(pairs),
            "strategy":"pairwise-greedy"}

def validate_parameter_space(parameters):
    if not parameters: raise ValueError("At least one parameter is required")
    for name, values in parameters.items():
        if not isinstance(values,list) or not values:
            raise ValueError(f"Parameter {name!r} must have a non-empty list of values")
