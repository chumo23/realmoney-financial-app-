"""Run one world past the end of a test. Usage: python run_stage5_followup.py SEED TEST_MONTHS"""
import sys, warnings
import numpy as np
warnings.simplefilter("ignore")
from capitalworld_sim.innovation import GrowingEconomy
s, n = int(sys.argv[1]), int(sys.argv[2])
e = GrowingEconomy(seed=s).run(360+n+180)
u = e.series("unemployment")[360:]
print(s,'last test year %.2f'%u[n-12:n].mean(),'months until below 10%% after test end: %s'%next((k for k in range(180) if u[n+k]<.1),None),'peak after %.2f'%u[n:].max(),'by year',[round(float(x),2) for x in u[n-24:].reshape(-1,12).mean(1)])
