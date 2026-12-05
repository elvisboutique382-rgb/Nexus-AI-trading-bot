from app.risk import size_position
from app.strategies import grid_levels, dca_schedule
from app.arbitrage import estimate_spread_opportunity

def test_position_size():
    assert size_position(10000,100,99.75,.25).quantity == 100

def test_grid():
    assert grid_levels(10,20,3) == [10,15,20]

def test_dca():
    assert dca_schedule(100,4) == [25,25,25,25]

def test_arbitrage():
    assert "estimated_net" in estimate_spread_opportunity(100,102,1,.1,.1,.05)
