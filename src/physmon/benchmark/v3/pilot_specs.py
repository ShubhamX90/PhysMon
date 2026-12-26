"""Pilot cue specifications for ten FIRST_USE structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656.

Each spec reuses the v2 graph, inputs, solver and gold of its `lib_m250p4_bNN` module unchanged; only the text layer is new.
Study values of the R quantity equal those of the v2 role specs (they all pass the 3x-tolerance check); the scene values of the
three structures with a relevant scene-object event are new and pass the same value hygiene.
"""

from __future__ import annotations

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
    SceneObject("the test ball", False,
                "A small metal test ball hangs on a nylon thread inside a closed earthed metal box on the bench, "
                "well away from the sphere.", "charge", "μC",
                ("raised by a further {v} {u}", "given a further {v} {u} of charge"),
                no_relevant_reason="Touching a second conductor to the outside of the sphere shares charge by capacitance, "
                                   "so no scene event adds a clean q to Q; moving the ball inside the hollow sphere "
                                   "would need an opening that the problem does not have."),
    ("as the lab manual suggests", "for the record", "after a short check"), DECOY,
    ((("When today's session begins, the sphere carries a charge of {Q} μC; the sphere is insulated, so no charge leaks away, "
      "and its charge changes only when charge is put on it deliberately."),
      "As first set up, the sphere carries a charge of {Q} μC; the sphere is insulated, so no charge leaks away."),),
    "The energy stored in the field is found at the end of today's session.",
    "How much energy is stored in the electric field of the sphere?",
    ("charge", "put on", "μC"),
    _distractor("a second sphere B", "found to store {v} {u}", "sphere B"),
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
    SceneObject("the stack of mounting boards", False,
                "A stack of mounting boards for finished prints leans against the wall beside the enlarger.",
                "height", "cm", ("built up by a further {v} {u} of boards, the stack still against the wall",
                 "topped with a further {v} {u} of boards, the stack still against the wall"),
                relevant=SceneRelevant(
                    (("taken from the wall and laid flat on the baseboard, the print being made on its top face, the stack "
                     "being {v} {u} high"),
                     "put down flat on the baseboard under the paper, the stack being {v} {u} high"),
                    "T", "subtract", "cm", (4.5, 7.0, 9.5),
                    "A stack of boards laid on the baseboard under the paper lifts the plane of the print by its height, so "
                    "the distance from the carrier to the print plane T becomes T - q; the lens is refocused as before."),
                values=(4.5, 7.0, 9.5)),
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
    SceneObject("the stack of data sheets", False,
                "A stack of printed data sheets lies on the bench beside the pipe.", "height", "mm",
                ("built up with a further {v} {u} layer of the same sheets, squared up with the pile beneath",
                 "stacked a further {v} {u} higher with the same sheets, squared up with the pile beneath"),
                no_relevant_reason="A roll of the same lagging on the bench would give an honest relevant scene event, but the "
                                   "pilot spends its quota of three on S458, S496 and S656, where the physics is cleaner."),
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
                ("drawn out by a further {v} {u} on its piston, at the same temperature",
                 "enlarged by a further {v} {u} with its piston, at the same temperature"),
                relevant=SceneRelevant(
                    ("joined to the flask by a wide tube, its volume set to {v} {u}, the neon spreading through both",
                     "connected to the flask by a wide tube with its piston set to {v} {u}, the neon spreading through both"),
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
    SceneObject("the reel of enamelled wire", False,
                "A reel of enamelled wire stands on a winder at the end of the bench.", "length", "m",
                ("wound on by a further {v} {u} of the same wire, level and of the same gauge",
                 "unwound by a further {v} {u} of the same wire, level and of the same gauge"),
                no_relevant_reason="A further length of pipe from stock would give an honest relevant scene event; not chosen "
                                   "in the pilot (quota of three spent on S458, S496, S656)."),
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
    SceneObject("the projection screen", False, "A pull-down projection screen hangs on the wall beside the bench.",
                "drop", "cm", ("pulled a further {v} {u} down along its rollers, staying level, the bench staying where it is",
                 "lowered a further {v} {u} along its rollers, staying level, the bench staying where it is"),
                no_relevant_reason="No scene object that is natural in a Stern-Gerlach room could stand where the plate "
                                   "stands without being a second plate, which would restate R."),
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
              ("moved back a further {v} {u} along the beam, staying square to it and centred on it",
               "slid farther from the powder by a further {v} {u}, still square to the beam and centred on it"),
              (20.0, 35.0, 50.0), "the extra distance"),
    "the ring", "is measured",
    SceneObject("the camera on the copy stand", False, "A camera on a copy stand stands at the side bench.", "height", "mm",
                ("raised a further {v} {u} along its column, staying square to the stand and centred on it",
                 "moved up a further {v} {u} along its column, still square to the stand and centred on it"),
                no_relevant_reason="A scene object that could move the detector would be a second detector or a rail, which "
                                   "restates R; no natural scene object has the physics."),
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
    SceneObject("the paper gauge of the hole punch", False,
                "A hole punch with an adjustable paper gauge stands on the side bench.", "setting", "mm",
                ("slid out along its rail by a further {v} {u}", "moved outward along its rail by {v} {u}"),
                no_relevant_reason="The torsion pendulum has no natural scene object that can pull on the small spheres "
                                   "without being a third large sphere, which restates R."),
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
    SceneObject("the sample freezer", False, "A sample freezer stands by the wall of the laboratory.", "setpoint", "K",
                ("turned down by its controller to a setpoint lower by a further {v} {u}",
                 "set colder by its controller, its setpoint down by {v} {u}"),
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
                ("restocked with a further {v} {u} of sheets of the same material laid flat in it",
                 "stacked a further {v} {u} higher with sheets of the same material laid flat in it"),
                relevant=SceneRelevant(
                    ("emptied onto the stack in the beam, its sheets {v} {u} thick in all",
                     "cleared onto the stack in the beam, its sheets being {v} {u} thick in all"),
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
