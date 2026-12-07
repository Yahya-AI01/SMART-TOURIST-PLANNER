import pandas as pd
from algorithms.member1.bfs import bfs
from algorithms.member1.dfs import dfs
from algorithms.member1.ucs import ucs
from evaluation.metrics import run_and_measure
def compare_basic_search(graph,start,goal):
    """Compare les trois recherches non informées sur le même graphe."""
    rows=[]
    for name,fn in [("BFS",bfs),("DFS",dfs),("UCS",ucs)]:
        r=run_and_measure(fn,graph,start,goal)
        rows.append({"algorithm":name,"path":" -> ".join(r["path"] or []),
                     "cost":r["cost"],"explored":r["explored"],
                     "execution_seconds":r["execution_seconds"]})
    return pd.DataFrame(rows)
