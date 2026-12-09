"""Cost avoided by the Horus copier contract vs owning and running the same Xerox fleet (user approved 08/12/2026).
Since 08/12/2026 (user: «عاوز اضيفها في الوفر يظهر الملايين») the chosen figure, prorated to the report period
(Jan-Nov = 11/12 of a year), is a savings line inside the 2026 total. PICK selects lo / mid / hi of the range."""
import os
PICK = os.environ.get('HORUS_PICK', 'lo')
MONTHS_IN_PERIOD = 11
# Cost avoided by the Horus contract (user approved 08/12/2026): full ownership cost if the company bought and ran the
# same Xerox fleet itself vs the Horus fee. Kept apart from the 2026 savings total.
#   consumables at real yield (pages from the Horus monthly files) + fleet price / 5 years + maintenance 10% of fleet price a year
_PG = dict(b605=59631, b405=320676, b3335=171517)          # avg pages/month, Horus files Jan-Mar, May-Jul, Sep 2026
_FL = [  # model, class, machines, pages/month, toner price, toner yield, drum price low/high, drum yield
    ('VersaLink B605', 'فئة 10,000 نسخة', 12, _PG['b605'], 6000, 25900, 5000, 8000, 60000),
    ('VersaLink B405', 'فئة 5,000 نسخة', 124, _PG['b405'], 6000, 24600, 5000, 8000, 65000),
    ('WorkCentre B3335', 'طابعات 3,000 نسخة', 95, _PG['b3335'], 3500, 8500, 2900, 2900, 30000),
]
_rows = [dict(model=m, cls=cl, n=n, pages=pg, toner=tp, ty=ty, drum_lo=dl, drum_hi=dh, dy=dy,
              c_lo=12 * pg * (tp / ty + dl / dy), c_hi=12 * pg * (tp / ty + dh / dy)) for m, cl, n, pg, tp, ty, dl, dh, dy in _FL]
_N = sum(r['n'] for r in _rows)
_c_lo, _c_hi = sum(r['c_lo'] for r in _rows), sum(r['c_hi'] for r in _rows)
_MP_LO, _MP_HI, _LIFE, _MNT = 50000, 80000, 5, 0.10
_own_lo = _c_lo + _N * _MP_LO * (1 / _LIFE + _MNT)
_own_hi = _c_hi + _N * _MP_HI * (1 / _LIFE + _MNT)
_hor = 275811 / 1.11 * 1.14 * 12   # new contract on Sept 2026 volumes, incl. 14% VAT (before 3% withholding)

LO, HI = _own_lo - _hor, _own_hi - _hor
ANNUAL = dict(lo=LO, mid=(LO + HI) / 2, hi=HI)[PICK]
MP_PICK = dict(lo=_MP_LO, mid=(_MP_LO + _MP_HI) / 2, hi=_MP_HI)[PICK]
IN_TOTAL = ANNUAL * MONTHS_IN_PERIOD / 12
