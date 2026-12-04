"""Small, deterministic analytics engine with strict input validation."""
from __future__ import annotations
import math, re
from collections import defaultdict
from typing import Any

ALLOWED_AGGS={"sum","avg","count","min","max"}

def validate_records(records: list[dict[str, Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    errors=[]
    for i,row in enumerate(records):
        if not isinstance(row,dict): errors.append(f"record[{i}] must be an object"); continue
        for key,value in row.items():
            if isinstance(value,float) and not math.isfinite(value): errors.append(f"record[{i}].{key} must be finite")
    return errors

def validate_sql_identifier(name: str) -> str:
    if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",name): raise ValueError("invalid SQL identifier")
    return name

def analyze(records: list[dict[str,Any]], metric: str="revenue", group_by: str|None=None, aggregation: str="sum") -> list[dict[str,Any]]:
    validate_sql_identifier(metric)
    if group_by is not None: validate_sql_identifier(group_by)
    if aggregation not in ALLOWED_AGGS: raise ValueError(f"aggregation must be one of {sorted(ALLOWED_AGGS)}")
    if not isinstance(records,list): raise ValueError("records must be a list")
    groups=defaultdict(list); skipped=0
    for row in records:
        if not isinstance(row,dict): raise ValueError("each record must be an object")
        if metric not in row: skipped+=1; continue
        value=row[metric]
        if isinstance(value,bool): skipped+=1; continue
        try: number=float(value)
        except (TypeError,ValueError): skipped+=1; continue
        if not math.isfinite(number): skipped+=1; continue
        key=row.get(group_by) if group_by else "all"
        groups[key].append(number)
    result=[]
    for key,values in sorted(groups.items(),key=lambda item:str(item[0])):
        total=sum(values); calculated={"sum":total,"avg":total/len(values),"count":len(values),"min":min(values),"max":max(values)}[aggregation]
        result.append({"group":key,"metric":metric,"aggregation":aggregation,"value":round(calculated,4),"row_count":len(values)})
    return result
