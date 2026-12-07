from time import perf_counter
def run_and_measure(function,*args,**kwargs):
    """Mesure le temps d'exécution d'un algorithme."""
    start=perf_counter(); result=function(*args,**kwargs)
    result["execution_seconds"]=perf_counter()-start
    return result
