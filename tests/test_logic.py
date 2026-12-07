import numpy as np
from uplift import ipw_signal,evaluate

def test_ipw_sign():
    assert ipw_signal(np.array([1,1,0]),np.array([1,0,1])).tolist()==[2,-2,0]

def test_qini_tied():
    assert evaluate(np.ones(20),np.tile([1,-1],10))['qini_area']==0
