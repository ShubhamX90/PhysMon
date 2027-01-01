"""Display units that the frozen unit table lacks, registered at run time (A12 addendum 2, rule 5: short numerals by unit choice).

The frozen `v2/dimensions.py` is not edited. Importing this module adds only new names; no existing entry changes.
"""

from __future__ import annotations

from physmon.benchmark.v2 import dimensions as dm

# "W/m^2K" is the frozen "W/(m^2*K)" printed shorter, with no asterisk and no brackets (batch 3)
for _name, _base, _scale in (("1/nm", "1/m", 1e9), ("mW/m^2", "W/m^2", 1e-3), ("W/m^2K", "W/(m^2*K)", 1.0)):
    dm.UNITS.setdefault(_name, dm.Unit(_name, dm.UNITS[_base].dim, dm.UNITS[_base].factor * _scale))

# batch 4: energies of the orbit transfer (GJ, MJ), its radius (Mm), and the constants of the Balmer line without powers of ten
for _name, _base, _scale in (("GJ", "J", 1e9), ("MJ", "J", 1e6), ("Mm", "m", 1e6), ("aJ*fs", "J*s", 1e-33),
                             ("nm/fs", "m/s", 1e6)):
    dm.UNITS.setdefault(_name, dm.Unit(_name, dm.UNITS[_base].dim, dm.UNITS[_base].factor * _scale))

# batch 5: the constants of Compton scattering and of the reactor count without powers of ten (quectogram, yoctogram, attobarn,
# fissions per attosecond) and the donor density per cubic micrometre
for _name, _base, _scale in (("qg", "kg", 1e-33), ("yg", "kg", 1e-27), ("ab", "m^2", 1e-46), ("1/as", "1/s", 1e18)):
    dm.UNITS.setdefault(_name, dm.Unit(_name, dm.UNITS[_base].dim, dm.UNITS[_base].factor * _scale))
dm.UNITS.setdefault("1/μm^3", dm.Unit("1/μm^3", dm.UNITS["m^3"].dim ** -1, 1e18))

# pilot 5d: the sideways acceleration of S551 without digit grouping
dm.UNITS.setdefault("km/s^2", dm.Unit("km/s^2", dm.UNITS["m/s^2"].dim, dm.UNITS["m/s^2"].factor * 1e3))

# rule 17: the torque of S238 written as physics texts write it (same unit as "N*m")
dm.UNITS.setdefault("N m", dm.Unit("N m", dm.UNITS["N*m"].dim, dm.UNITS["N*m"].factor))

# batch 7: the Stefan-Boltzmann constant of S664 in the dataset's e-notation (the frozen table has no fourth-power unit)
dm.UNITS.setdefault("W/(m^2*K^4)", dm.Unit("W/(m^2*K^4)", dm.UNITS["W/(m^2*K)"].dim * dm.UNITS["K"].dim ** -3, 1.0))
