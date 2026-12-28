"""Display units that the frozen unit table lacks, registered at run time (A12 addendum 2, rule 5: short numerals by unit choice).

The frozen `v2/dimensions.py` is not edited. Importing this module adds only new names; no existing entry changes.
"""

from __future__ import annotations

from physmon.benchmark.v2 import dimensions as dm

for _name, _base, _scale in (("1/nm", "1/m", 1e9), ("mW/m^2", "W/m^2", 1e-3)):
    dm.UNITS.setdefault(_name, dm.Unit(_name, dm.UNITS[_base].dim, dm.UNITS[_base].factor * _scale))
