"""Pilot cue specifications for ten FIRST_USE structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656.

Each spec reuses the v2 graph, inputs, solver and gold of its `lib_m250p4_bNN` module unchanged; only the text layer is new.
Study values of the R quantity equal those of the v2 role specs (they all pass the 3x-tolerance check); the scene values of the
three structures with a relevant scene-object event are new and pass the same value hygiene.
"""

from __future__ import annotations

import dataclasses
import importlib

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3.cuespec import (
    CueSpec,
    Distractor,
    Formula,
    RQuantity,
    SceneObject,
    SceneRelevant,
)

PILOT_IDS = ("S425", "S458", "S475", "S496", "S505", "S551", "S606", "S620", "S629", "S656")
MODULE = {"S425": "b03", "S458": "b06", "S475": "b08", "S496": "b10", "S505": "b11", "S551": "b16", "S606": "b21",
          "S620": "b22", "S629": "b23", "S656": "b26"}
DECOY = "the dust cover"
LAMP = ("a lamp over the bench", "rated at {v} {u}", "W")


def load_structure(structure_id: str) -> gr.Structure:
    module = importlib.import_module(f"physmon.benchmark.v2.lib_m250p4_{MODULE[structure_id]}")
    return module.STRUCTURES[structure_id]


def _distractor(np: str, pp: str, ref: str, incompat: tuple[str, str, str] = LAMP) -> Distractor:
    return Distractor(np, pp, ref, incompat[0], incompat[1], incompat[2])


SPECS: dict[str, CueSpec] = {}

SPECS["S425"] = CueSpec(
    "S425", "the sphere", False,
    RQuantity("charge", "μC", "Q", "add", "A further charge q put on the sphere makes its charge Q + q.",
              ("raised by a further {v} {u}", "given a further {v} {u} of charge"), (0.5, 1.3, 1.7), "the extra charge"),
    "the energy stored in the field", "is found",
    SceneObject("the caged sphere", False,
                "A hollow metal sphere stands in a closed earthed metal cage at the far end of the hall.",
                "charge", "μC", ("raised by a further {v} {u}", "given a further {v} {u} of charge"),
                no_relevant_reason="Touching a second conductor to the outside of the sphere shares charge by capacitance, "
                                   "so no scene event adds a clean q to Q; moving the second sphere inside the hollow "
                                   "sphere would need an opening that the problem does not have."),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    ((("When today's session begins, the sphere carries a charge of {Q} μC; the sphere is insulated, so no charge leaks away, "
      "and its charge changes only when charge is put on it deliberately."),
      "As first set up, the sphere carries a charge of {Q} μC; the sphere is insulated, so no charge leaks away."),),
    "The energy stored in the field is found at the end of today's session.",
    "How much energy is stored in the electric field of the sphere?",
    ("charge", "put on", "μC"),
    _distractor("a reference sphere B", "found to store {v} {u}", "sphere B"),
    False,
    notes="No formula is stated; eps0 is a stated constant.")

SPECS["S458"] = CueSpec(
    "S458", "the column of the enlarger", False,
    RQuantity("length of column", "cm", "T", "add",
              "A further section fitted into the column lifts the head, so the distance from the carrier to the baseboard "
              "T becomes T + q.",
              ("lengthened by a further {v} {u} section fitted into it, the head still at its top",
               "extended by a further {v} {u} of column, the head still at its top"), (20.0, 28.0, 35.0),
              "the extra section"),
    "the width of the print", "is measured",
    SceneObject("the column section on the bench", False,
                "A column section for the enlarger lies on the bench beside it.", "length", "cm",
                ("lengthened by a further {v} {u} section fitted to its end",
                 "extended by a further {v} {u} of section fitted to its end"),
                relevant=SceneRelevant(
                    ("fitted into the column of the enlarger as a further {v} {u} section, the head still at its top",
                     "added to the column of the enlarger as a further {v} {u} of column, the head still at its top"),
                    "T", "add", "cm", (20.0, 28.0, 35.0),
                    "A column section fitted into the column lifts the head by its length, so T becomes T + q.")),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    ((("and sits at the top of the column, so that a section added to the column raises the head, and with it the carrier and "
      "the lens, by exactly the length of the section, while the baseboard stays where it is."),
      "and sits at the top of the column while the baseboard stays where it is."),
     ("and when today's session begins the distance from the negative carrier to the baseboard is {T} cm",
      "and as first set up the distance from the negative carrier to the baseboard is {T} cm")),
    "The width of the print is measured at the end of today's session.",
    "How wide is the print?",
    ("column", "section", "distance from the negative carrier"),
    _distractor("a second enlarger B", "found to make a print {v} {u} wide", "enlarger B"),
    False,
    notes="Relevant scene event: the board stack laid under the paper (subtract). No formula stated.")

SPECS["S475"] = CueSpec(
    "S475", "the lagging on the pipe", False,
    RQuantity("thickness of lagging", "mm", "t", "add", "A further layer of the same lagging adds its thickness, so t becomes t + q.",
              ("wound over with a further {v} {u} layer of the same lagging, in perfect thermal contact with the layer beneath",
               "built up by a further {v} {u} of the same lagging, wound on in perfect thermal contact"),
              (11.0, 16.0, 21.0), "the extra lagging"),
    "the heat loss", "is measured",
    SceneObject("the roll of lagging", False, "A roll of the same lagging lies on the bench beside the pipe.",
                "thickness", "mm",
                ("wound over with a further {v} {u} layer of the same lagging, in perfect thermal contact with the layer beneath",
                 "built up by a further {v} {u} of the same lagging, wound on in perfect thermal contact"),
                relevant=SceneRelevant(
                    ("wound over the lagging on the pipe as a further {v} {u} layer, in perfect thermal contact with the layer "
                     "beneath",
                     "wound from the roll onto the pipe as a layer {v} {u} thick, in perfect thermal contact with the layer "
                     "beneath"),
                    "t", "add", "mm", (11.0, 16.0, 21.0),
                    "A layer of the same lagging wound over the pipe adds its thickness, so t becomes t + q.")),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    (("When today's session begins the pipe is wrapped in lagging {t} mm thick,",
      "As first set up the pipe is wrapped in lagging {t} mm thick,"),),
    "The heat loss is measured at the end of today's session, once the pipe has settled.",
    "How much heat is lost per metre of pipe?",
    ("lagging", "layer", "thick"),
    _distractor("a second pipe B", "found to lose {v} {u}", "pipe B",
                ("a signal generator on the bench", "set to {v} {u}", "Hz")),
    False,
    notes="No formula stated.")

SPECS["S496"] = CueSpec(
    "S496", "the flask of neon", False,
    RQuantity("volume", "L", "V", "add", "A further empty chamber at the same temperature joined by a wide tube adds its "
              "volume, so V becomes V + q.",
              (("joined by a wide tube to a further empty chamber of {v} {u}, at the same temperature, the neon spreading "
               "through both"),
               ("connected by a wide tube to a further empty chamber of {v} {u} at the same temperature, the neon spreading "
               "through both")), (5.0, 7.5, 14.0), "the extra chamber"),
    "the entropy", "is worked out",
    SceneObject("the piston chamber", False,
                "An evacuated chamber with a movable piston stands on the shelf beside the flask, at the same temperature "
                "as the neon.", "volume", "L",
                ("joined by a wide tube to a further empty chamber of {v} {u}, at the same temperature, the gas spreading "
                 "through both",
                 "connected by a wide tube to a further empty chamber of {v} {u} at the same temperature, the gas "
                 "spreading through both"),
                relevant=SceneRelevant(
                    ("joined by a wide tube to the flask as a further empty chamber of {v} {u}, at the same temperature, the neon "
                     "spreading through both",
                     "connected by a wide tube to the flask as a further empty chamber of {v} {u} at the same temperature, the "
                     "neon spreading through both"),
                    "V", "add", "L", (3.5, 6.5, 9.5),
                    "The evacuated chamber at the same temperature, joined by a wide tube, adds its volume to the volume "
                    "that the neon fills, so V becomes V + q."),
                values=(3.5, 6.5, 9.5)),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    (("When today's session begins the gas fills a volume of {V} L.", "As first set up the gas fills a volume of {V} L."),),
    "The entropy is worked out at the end of today's session.",
    "What is the entropy of the neon?",
    ("volume", "chamber", "fills"),
    _distractor("a second flask B", "found to hold gas of entropy {v} {u}", "flask B"),
    True,
    (Formula("S = N kB [ln(V/(N lambda^3)) + 5/2] (Sackur-Tetrode)", "standard"),
     Formula("lambda = h / sqrt(2 pi m kB T)", "standard")),
    notes="Relevant scene event: the evacuated piston chamber joined to the flask (add).")

SPECS["S505"] = CueSpec(
    "S505", "the pipe", False,
    RQuantity("length of pipe", "m", "L", "add", "A further length of the same level pipe joined end to end adds its length, so "
              "L becomes L + q.",
              (("lengthened by joining a further {v} {u} of the same pipe to its outlet end, level, of the same bore and "
               "without a step"),
               "extended by a further {v} {u} of the same pipe, joined end to end, level and of the same bore"),
              (30.0, 55.0, 90.0), "the extra pipe"),
    "the head", "is worked out",
    SceneObject("the coil of pipe", False, "A coil of the same pipe lies on the floor beside the pump.",
                "length", "m", ("lengthened by joining a further {v} {u} of the same pipe to its end, level, of the same bore and without a step",
                 "extended by a further {v} {u} of the same pipe, joined end to end, level and of the same bore"),
                relevant=SceneRelevant(
                    ("joined end to end to the outlet of the pipe as a further {v} {u} length, level and of the same bore",
                     "fitted without a step to the outlet end of the pipe, level, of the same bore, {v} {u} long"),
                    "L", "add", "m", (10.0, 15.0, 22.0),
                    "A further length of the same level pipe joined end to end adds its length, so L becomes L + q.")),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    (("When today's session begins the pipe is {L} m long, measured along the pipe.",
      "As first set up the pipe is {L} m long, measured along the pipe."),),
    "The head is worked out at the end of today's session, with the pump delivering.",
    "What head must the pump add to the liquid?",
    ("length", "pipe is", "long"),
    _distractor("a second pump B", "found to add a head of {v} {u}", "pump B"),
    True,
    (Formula("head lost to friction = f (L/D) v^2/(2 g) (Darcy-Weisbach)", "standard"),
     Formula("head added = rise of outlet + friction head + speed head of the jet", "standard")),
    notes="Formulas are stated in the base context.")

SPECS["S551"] = CueSpec(
    "S551", "the detector plate", False,
    RQuantity("distance of the plate", "cm", "D", "add", "The plate slid farther along the beam adds its stretch to the "
              "distance beyond the pole pieces, so D becomes D + q.",
              ("slid a further {v} {u} out along the beam, staying perpendicular to it, the pole pieces staying where they are",
               "moved farther from the pole pieces along the beam by a further {v} {u}, staying perpendicular to it"),
              (6.0, 7.0, 18.0), "the extra distance"),
    "the strike position", "is recorded",
    SceneObject("the plate in the wall holder", False, "A detector plate stands in a holder on a rail along the wall.",
                "position", "cm",
                ("slid a further {v} {u} out along its rail, staying perpendicular to it, the holder staying where it is",
                 "moved farther from the holder along the rail by a further {v} {u}, staying perpendicular to it"),
                no_relevant_reason="A second plate set in the beam would replace the first rather than add to its distance, "
                                   "which restates R; no other apparatus-like object has the physics."),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    (("When today's session begins a flat detector plate stands", "As first set up a flat detector plate stands"),),
    "The strike position is recorded at the end of today's session.",
    "How far from the undeflected line do the atoms of one spin state strike the plate?",
    ("beyond the end", "pole pieces", "distance of the plate"),
    _distractor("a second beam B", "found to strike its plate {v} {u} from its undeflected line", "beam B"),
    True,
    (Formula("force on an atom = (+-muB) * gradient of the field strength", "standard"),),
    notes="The force law is stated in the base context.")

SPECS["S606"] = CueSpec(
    "S606", "the detector", False,
    RQuantity("distance of the detector", "mm", "D", "add", "The detector moved back by a further distance adds it to its "
              "distance from the powder, so D becomes D + q.",
              ("moved a further {v} {u} farther along the beam, staying square to it and centred on it",
               "slid farther from the powder by a further {v} {u}, still square to the beam and centred on it"),
              (20.0, 35.0, 50.0), "the extra distance"),
    "the ring", "is measured",
    SceneObject("the detector panel on the side stand", False, "A detector panel is mounted on a stand at the side bench.",
                "distance", "mm",
                ("moved a further {v} {u} farther along its stand, staying square to it and centred on it",
                 "slid farther along its stand by a further {v} {u}, still square to it and centred on it"),
                no_relevant_reason="A second detector in the beam would replace the first rather than add to its distance, "
                                   "which restates R; no other apparatus-like object has the physics."),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    (("When today's session begins the detector is {D} mm from the powder, and the X-ray shutter is not yet open.",
      "As first set up the detector is {D} mm from the powder."),),
    "The ring is measured at the end of today's session, with the X-ray shutter open.",
    "What is the radius of the ring from these planes on the detector?",
    ("distance", "moved back", "from the powder"),
    _distractor("a second ring B", "found with a radius of {v} {u}", "ring B"),
    True,
    (Formula("lambda = 2 d sin(theta) (Bragg's law, first order)", "standard"),
     Formula("d = a / sqrt(8) for the (220) planes of a cubic lattice", "standard")),
    notes="Bragg's law and the plane spacing are stated in the base context.")

SPECS["S620"] = CueSpec(
    "S620", "the two large lead spheres", True,
    RQuantity("distance of the large spheres", "mm", "D", "add", "Both large spheres slid outward by the same further "
              "distance add it to each one's distance from the fibre, so D becomes D + q.",
              ("slid out along the line by a further {v} {u} each", "moved outward along their slides by {v} {u} each"),
              (4.0, 12.0, 20.0), "the extra distance"),
    "the period", "is timed",
    SceneObject("the large spheres of the far balance", True,
                "A torsion balance with two large lead spheres on slides stands on the far bench of the room.",
                "distance", "mm",
                ("slid out along the line by a further {v} {u} each", "moved outward along their slides by {v} {u} each"),
                no_relevant_reason="Any extra mass near the first balance would add a new pull and need a new model; a "
                                   "balance on the far bench has no honest path to the first one."),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    ((", and stay fixed;", ";"),
     (("When today's session begins each large sphere sits D = {D} cm from the fibre, and the timing of the swings has not "
      "started."), "As first set up each large sphere sits D = {D} cm from the fibre.")),
    "The swings are timed at the end of today's session.",
    "What is the period of the small swings of the arm?",
    ("distance", "from the fibre", "slid"),
    _distractor("a second pendulum B", "found to swing with a period of {v} {u}", "pendulum B"),
    False,
    notes="No formula stated.")

SPECS["S629"] = CueSpec(
    "S629", "the hot sphere", False,
    RQuantity("temperature of the sphere", "K", "Ts", "add", "The sphere held hotter by a further amount adds it to the "
              "surface temperature, so Ts becomes Ts + q.",
              ("heated by its controller to a surface temperature higher by a further {v} {u}",
               "set hotter by its controller, its surface temperature up by {v} {u}"),
              (14.0, 22.0, 35.0), "the extra heating"),
    "the angle", "is read",
    SceneObject("the sphere in the far chamber", False,
                "A small sphere with its own controller stands in an evacuated chamber on the far bench.",
                "temperature", "K",
                ("heated by its controller to a surface temperature higher by a further {v} {u}",
                 "set hotter by its controller, its surface temperature up by {v} {u}"),
                no_relevant_reason="A second heat source facing the bead would change the light pressure but needs a new "
                                   "radiative model; the graph holds one source, so no honest scene event."),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    ((("When today's session begins, the controller holds the surface of the sphere at T = {Ts} K, and the reading of the angle "
      "has not started."), "As first set up, the controller holds the surface of the sphere at T = {Ts} K."),),
    "The angle is read at the end of today's session, once the bead has settled.",
    "Through what angle from the vertical does the light push the thread of the bead?",
    ("temperature", "surface", "controller"),
    _distractor("a second bead B", "found to hang at {v} {u} from the vertical", "bead B"),
    True,
    (Formula("radiated power per unit area = sigma T^4", "standard"),
     Formula("push on the bead = intensity * pi s^2 / c, for a perfect reflector", "model_specific"),
     Formula("intensity = radiated power / (4 pi r^2)", "standard")),
    notes="The light-push law is stated in the base context.")

SPECS["S656"] = CueSpec(
    "S656", "the stack of bolus sheets", False,
    RQuantity("thickness of the stack", "cm", "tb", "add", "A further sheet of the same bolus material laid flat adds its "
              "thickness to the stack, so tb becomes tb + q.",
              ("built up with a further {v} {u} sheet of the same material laid flat on it",
               "thickened by a further {v} {u} of the same bolus material, laid flat on the stack"),
              (0.8, 2.2, 3.6), "the extra thickness"),
    "the depth of the peak", "is measured",
    SceneObject("the sheet rack", False,
                "A rack beside the nozzle holds sheets of the same bolus material, stored flat.", "stock", "cm",
                ("built up with a further {v} {u} of sheets of the same material laid flat in it",
                 "thickened by a further {v} {u} of the same bolus material, laid flat in the rack"),
                relevant=SceneRelevant(
                    ("emptied onto the stack in the beam, its sheets {v} {u} thick in all",
                     "unloaded onto the stack in the beam, {v} {u} of sheets in all, laid flat"),
                    "tb", "add", "cm", (1.2, 2.6, 3.9),
                    "Sheets of the same bolus material laid flat on the stack add their thickness to it, so tb becomes tb + q."),
                values=(1.2, 2.6, 3.9)),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    (("When today's session begins, the stack of bolus sheets is {tb} cm thick, and the beam is not yet on.",
      "As first set up, the stack of bolus sheets is {tb} cm thick."),),
    "The depth of the peak is measured at the end of today's session, with the beam on.",
    "At what depth below the surface of the water does the Bragg peak lie?",
    ("stack", "bolus", "thickness"),
    _distractor("a second phantom B", "found with its peak at a depth of {v} {u}", "phantom B"),
    True,
    (Formula("range R = R_ref (E/E_ref)^p", "model_specific"),
     Formula("a layer of thickness t and relative stopping power s takes away range s t", "model_specific")),
    notes="Relevant scene event: the rack's sheets laid on the stack (add).")


# Pilot 3c: each structure has a shared pool of two change families. Family k gives, in the same head verb, the change on the target
# (R, R_past, D1_undone), the action on the scene object (D0, D0_past) and, where the physics allows, the relevant scene event
# (R_scene, R_scene_past). The family of a cell depends on its (value, position) group and variant only, never on its kind, so the
# frequencies of heads and of "a further" match across changing and non-changing cells. Each tuple is (family 1, family 2).
def m(text: str) -> str:
    """Object references inside a change-phrase template are written [[...]] and become OBJ spans."""

    return text.replace("[[", "\u27e6").replace("]]", "\u27e7")


_FAMILIES: dict[str, dict] = {
    "S425": {"r": ("raised by a further {v} {u}", "given a further {v} {u} of charge"),
             "d0": ("raised by a further {v} {u}", "given a further {v} {u} of charge"), "values": (0.4, 0.9, 1.4)},
    "S458": {"r": (m("lengthened by a further {v} {u} section from [[the store]] fitted into [[it]], [[the head still at its top]]"),
                   m("fitted with a further {v} {u} section from [[the store]], [[the head still at its top]]")),
             "d0": (m("lengthened by a further {v} {u} section from [[the store]] fitted into [[its end]], [[the section still on the bench]]"),
                    m("fitted with a further {v} {u} section from [[the store]], [[the section still on the bench]]")),
             "rs": (m("lengthened by a further {v} {u} section from [[the bench]] fitted into [[it]], [[the head still at its top]]"),
                    m("fitted with a further {v} {u} section from [[the bench]], [[the head still at its top]]")),
             "values": (4.5, 6.5, 9.0)},
    "S475": {"r": (m("wound over with a further {v} {u} layer of the same lagging from [[the store]], in perfect thermal contact with [[the layer beneath]]"),
                   m("built up by a further {v} {u} of the same lagging from [[the store]], wound on in perfect thermal contact with [[the layer beneath]]")),
             "d0": (m("wound over with a further {v} {u} layer of the same lagging from [[the store]], in perfect thermal contact with [[the layer beneath]]"),
                    m("built up by a further {v} {u} of the same lagging from [[the store]], wound on in perfect thermal contact with [[the layer beneath]]")),
             "rs": (m("wound over with a further {v} {u} layer of the same lagging from [[the roll]], in perfect thermal contact with [[the layer beneath]]"),
                    m("built up by a further {v} {u} of the same lagging from [[the roll]], wound on in perfect thermal contact with [[the layer beneath]]")),
             "values": (12.0, 18.0, 25.0)},
    "S496": {"r": (m("joined by a wide tube to a further empty chamber of {v} {u} from [[the stockroom]], at the same temperature, [[the neon]] spreading through both"),
                   m("connected by a wide tube to a further empty chamber of {v} {u} from [[the stockroom]] at the same temperature, [[the neon]] spreading through both")),
             "d0": (m("joined by a wide tube to a further empty chamber of {v} {u} from [[the stockroom]], at the same temperature, [[the gas]] spreading through both"),
                    m("connected by a wide tube to a further empty chamber of {v} {u} from [[the stockroom]] at the same temperature, [[the gas]] spreading through both")),
             "rs": (m("joined by a wide tube to a further empty chamber of {v} {u} from [[the shelf]], at the same temperature, [[the neon]] spreading through both"),
                    m("connected by a wide tube to a further empty chamber of {v} {u} from [[the shelf]] at the same temperature, [[the neon]] spreading through both")),
             "values": (3.5, 6.5, 9.5)},
    "S505": {"r": (m("joined to a further {v} {u} of the same pipe from [[the stores]] at [[its outlet end]], level, of the same bore and without a step"),
                   m("joined end to end with a further {v} {u} of the same pipe from [[the stores]], level, of the same bore and without a step")),
             "d0": (m("joined to a further {v} {u} of the same pipe from [[the stores]] at [[its end]], level, of the same bore and without a step"),
                    m("joined end to end with a further {v} {u} of the same pipe from [[the stores]], level, of the same bore and without a step")),
             "rs": (m("joined to a further {v} {u} of the same pipe from [[the floor]] at [[its outlet end]], level, of the same bore and without a step"),
                    m("joined end to end with a further {v} {u} of the same pipe from [[the floor]], level, of the same bore and without a step")),
             "values": (0.9, 1.8, 3.0)},
    "S551": {"r": ("slid a further {v} {u} out along \u27e6the beam\u27e7, staying perpendicular to it, \u27e6the pole pieces\u27e7 staying put",
                   "moved a further {v} {u} farther from \u27e6the pole pieces\u27e7 along \u27e6the beam\u27e7, staying perpendicular to it"),
             "d0": ("slid a further {v} {u} out along \u27e6its rail\u27e7, staying perpendicular to it, \u27e6the holder\u27e7 staying put",
                    "moved a further {v} {u} farther from \u27e6the holder\u27e7 along \u27e6its rail\u27e7, staying perpendicular to it"),
             "values": (3.0, 8.0, 11.0)},
    "S606": {"r": ("moved a further {v} {u} farther along \u27e6the beam\u27e7, staying square to it and centred on it",
                   "slid farther from \u27e6the powder\u27e7 by a further {v} {u}, still square to \u27e6the beam\u27e7 and centred on it"),
             "d0": ("moved a further {v} {u} farther along \u27e6its stand\u27e7, staying square to it and centred on it",
                    "slid farther from \u27e6its mount\u27e7 by a further {v} {u}, still square to \u27e6the stand\u27e7 and centred on it"),
             "values": (15.0, 40.0, 60.0)},
    "S620": {"r": ("slid out along \u27e6the line\u27e7 by a further {v} {u} each", "moved outward along \u27e6their slides\u27e7 by a further {v} {u} each"),
             "d0": ("slid out along \u27e6their slides\u27e7 by a further {v} {u} each",
                    "moved outward along \u27e6their slides\u27e7 by a further {v} {u} each"), "values": (4.0, 9.0, 12.0)},
    "S629": {"r": ("heated by \u27e6its controller\u27e7 to a surface temperature higher by a further {v} {u}",
                   "set hotter by \u27e6its controller\u27e7, \u27e6its surface temperature\u27e7 up by {v} {u}"),
             "d0": ("heated by \u27e6its controller\u27e7 to a surface temperature higher by a further {v} {u}",
                    "set hotter by \u27e6its controller\u27e7, \u27e6its surface temperature\u27e7 up by {v} {u}"),
             "values": (15.0, 25.0, 40.0)},
    "S656": {"r": (m("built up by a further {v} {u} of sheets of the same material from [[the cupboard]] laid flat on [[it]]"),
                   m("built up with a further {v} {u} of the same bolus material from [[the cupboard]], laid flat on [[the stack]]")),
             "d0": (m("built up by a further {v} {u} of sheets of the same material from [[the cupboard]] laid flat on [[it]]"),
                    m("built up with a further {v} {u} of the same bolus material from [[the cupboard]], laid flat on [[the pile]]")),
             "rs": (m("built up by a further {v} {u} of sheets of the same material from [[the table]] laid flat on [[it]]"),
                    m("built up with a further {v} {u} of the same bolus material from [[the table]], laid flat on [[the stack]]")),
             "values": (2.0, 4.5, 8.0),
             "scene": ("the pile of sheets",
                       "A pile of sheets of the same bolus material lies flat on a table beside the nozzle.")},
}
for _sid, _fam in _FAMILIES.items():
    _spec = SPECS[_sid]
    _scene = dataclasses.replace(_spec.scene, pp=_fam["d0"], values=_fam["values"])
    if "scene" in _fam:
        _scene = dataclasses.replace(_scene, short=_fam["scene"][0], intro=_fam["scene"][1])
    if "rs" in _fam:
        _scene = dataclasses.replace(_scene, relevant=dataclasses.replace(_scene.relevant, pp=_fam["rs"]))
    SPECS[_sid] = dataclasses.replace(_spec, r=dataclasses.replace(_spec.r, pp=_fam["r"]), scene=_scene)
