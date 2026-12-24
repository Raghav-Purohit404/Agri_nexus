from dataclasses import replace

import numpy as np
import pytest

from farm_twin.research.fpo_milp import FPOInput, optimize_fpo


def test_grade_inventory_lots_and_transport_reconcile():
    data = FPOInput(
        gaps=(20.,), harvest=np.array([[[[4., 0.], [0., 0.]]]]),
        price=np.array([[[20., 10.], [25., 15.]]]), probabilities=(1.,),
        capital=100., credit=100., storage=10., transport=(5., 5.), demand=(1., 2.),
        payment_delay=1, spoilage=0., penalty=100.,
        grade_transition=np.array([[.5, .5], [0., .8]]),
        transport_cost=(2., 3.), lot_kg=(1., 1.), borrowing_cost=.1,
    )
    result = optimize_fpo(data)
    assert result.status == "OPTIMAL"
    assert result.advances == (20.,)
    sales, stock = np.array(result.sales_kg)[0, 0], np.array(result.inventory_kg)[0, 0]
    assert np.allclose(sales, np.rint(sales))
    assert np.allclose(sales[0] + stock[0], data.harvest[0, 0, 0])
    assert np.allclose(sales[1] + stock[1], stock[0] @ data.grade_transition + data.harvest[0, 0, 1])
    assert result.transport_paise[0] == pytest.approx(sales[0].sum()*2 + sales[1].sum()*3)
    assert result.borrowing is not None


def test_delayed_receipt_cannot_fund_dispatch_cost():
    data = FPOInput(gaps=(100.,), harvest=np.array([[[[1.]]]]), price=np.array([[[200.]]]),
                    probabilities=(1.,), capital=100., credit=0., storage=1., transport=(1.,),
                    demand=(1.,), payment_delay=1, spoilage=0., penalty=100.,
                    transport_cost=(5.,), lot_kg=(1.,))
    delayed = optimize_fpo(data)
    immediate = optimize_fpo(replace(data, payment_delay=0))
    assert delayed.advances == (0.,)
    assert immediate.advances == (100.,)


def test_reject_fractional_paise_per_lot():
    data = FPOInput(gaps=(1.,), harvest=np.array([[[[1.]]]]), price=np.array([[[1.5]]]),
                    probabilities=(1.,), capital=1., credit=0., storage=1., transport=(1.,),
                    demand=(1.,), payment_delay=0, spoilage=0., penalty=1., lot_kg=(1.,))
    with pytest.raises(ValueError, match="integer-paise"):
        optimize_fpo(data)
