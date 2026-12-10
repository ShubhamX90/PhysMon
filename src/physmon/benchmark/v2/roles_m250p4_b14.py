"""M500 phase 4, batch b14: v2.1 role-by-value specifications for the new structures S531 to S540 (acoustics: intensity and decibels, Doppler, pipes and resonators, beats and absorption; plan revision v2.2,
section G, the wording rules 1-8 of the M0 v2.1/v2.2 panel review, the lessons A-Z, AA-II of the two-judge review; admission standard 3.2, 6.1, 6.2, 6.3).

Every spec follows `roles_m0v21` (the v2.1 design) on instance 0 of the new structure:

* one R/D quantity with three study values and two held-out values. The R quantity always ADDS something to a quantity that the base gives for a NAMED part at the start of today's session (a further distance for the
  microphone, a further length of the same pipe, tube branch or tow cable, a further thickness of the same board, a further speed of the belt, a further mass of the same clay on the same lump, a further area of the same
  absorber boards over bare plaster). The base states the value of the part as it is WHEN TODAY'S SESSION BEGINS (lessons AA and EE) and does not name the added piece, so that each R sentence is a change made during
  the run with one reading (lessons N, W and X); every R sentence says how the addition enters (the same bore with no step, the same board bonded in perfect contact, the cable still straight, the microphone still on the
  same line or bisector, the boards hung over bare plaster: lesson GG);
* a co-present D (pair 0, `other_object_same_scene`) whose object is introduced by a number-free scene clause in the base context of every cell, stands in the same laboratory or workshop near the apparatus (lesson II) and is
  tended by the same person for a reason the scene shows, is of another type than the target, makes no sound of the experiment and receives a routine action of the same unit as the R quantity: a trolley of glassware wheeled
  back from the bench, a telescopic pointer drawn out, a block slipped under the stand of a spectrometer, the paper drive of a chart recorder run faster, a paper clip hung on a spring balance, a rod screwed into a retort stand,
  a length added to a reel of signal cable in the instrument hut, a dust sheet spread over the shelves of the apparatus store behind the solid end wall of the room, the tripod of a camera moved back and the telescopic arm of
  a magnifier drawn out. A different object is used in every structure of the batch and none was used in b01 to b13. A same-object D (pair 1, `same_object_other_event`: "On an earlier day, for one run", never a change
  applied and then reversed), the same frame, numeral and unit within a pair, an attachment-only difference, word counts within three, marker- and consequence-free wording, value hygiene;
* pair 1 follows the pattern that both judges admitted: R0 "During the session, before X, a further part has been <joined>", R1 "During the session, before X, <target> has been <joined> ...", D1 "On an earlier day, for one
  run, <target> had been <joined> ..."; no "only" or "also" in an R sentence, no "after" in an R sentence (lessons D, N, Q and Y);
* one C quantity (S534): the distance of the bead from the probe when the first wavefront leaves cancels in the frequency of the echo (the extra travel time of each front is the same function of that distance, so it drops
  out of the time between two echoes); no other structure of the batch has a real cancellation (see `NO_C`);
* no K quantity: no structure of the batch has an honest K (see `NO_K`; S537 was dropped as a K because the confined-sound law is only a far-field approximation): the laws of the batch are limits of exact laws or exact laws with no independent regime quantity, so that a K would be fake.

`INFEASIBLE` is empty for this batch; `NO_C` and `NO_K` hold the reason a structure has no C or K quantity, so that an absence is a judgement on record and not an omission.
"""

from __future__ import annotations

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b14 as lg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CERT_VERSION = "v2.1"
P = rv.Phrasing
Pair = r2.PhrasePair
CO = r2.D_KIND_CO_PRESENT
EVENT = r2.D_KIND_OTHER_EVENT
V21 = r2.VERSION_V21
FILL = "a modest amount"


def _spec(sid: str, **fields) -> r2.RoleSpecV2:
    return r2.RoleSpecV2(structure_id=sid, version=V21, author="agent (M500 phase 4, b14)", **fields)


def _ko(reason: str) -> r2.KOut:
    return r2.KOut(False, reason)


def _pair1(before: str, subject: str, action: str, noun: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p1", f"{{relation}} {{value}} {{unit}} of {noun}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


def _pair0(before: str, r0: str, d0: str, noun: str, d0_reason: str, preserved: tuple[str, ...], ctx_reason: str, fill: str = FILL) -> r2.PhrasePair:
    return Pair("p0", f"During the session, {before}, {{relation}} {{value}} {{unit}} of {noun}.", r0, d0, CO, d0_reason, preserved, fill, before_context_reason=ctx_reason)


def _pair1_by(before: str, subject: str, action: str, preserved: tuple[str, ...], reason: str, fill: str = FILL) -> r2.PhrasePair:
    """A pair-1 pair whose frame ends with the value and the unit (the action ends with "by" or "adding")."""

    return Pair("p1", "{relation} {value} {unit}.", f"During the session, {before}, {subject} has been {action}", f"On an earlier day, for one run, {subject} had been {action}", EVENT,
                reason, preserved, fill)


# --- S531 --------------------------------------------------------------------------------------------------------------------------

S531 = _spec(
    "S531", quantity_phrase="a further distance", quantity_type="length", unit="m", values=(1.3, 3.3, 4.2), heldout_values=(1.7, 3.7),
    relevant=rv.RelevantWiring("r", "add", "The microphone, moved straight out along the same line directly away from the loudspeaker, adds its displacement to its distance from the loudspeaker, so r becomes r + q."),
    scene_clause="A trolley that carries the day's glassware stands too close to the bench, and the people at the bench have to squeeze past it.",
    scene_object_rationale="A trolley of glassware by the bench makes no sound of the experiment and holds no part of the loudspeaker or the microphone; wheeling it back from the bench changes only the trolley, which has no "
                           "connection with the loudspeaker, the microphone or the hall.",
    scene_refs=("trolley",), target_terms=("loudspeaker", "microphone", "level", "sound", "hall"),
    pairs=(
        _pair0("before the level is read", "the stand of the microphone has been drawn straight out along the same line from the loudspeaker, to add",
               "the trolley that carries the day's glassware has been wheeled away from the bench, to leave room at the bench, to add", "distance",
               "Wheeling the trolley of glassware away from the bench changes only the trolley; the loudspeaker, the microphone and the hall keep their values.",
               ("far from every wall", "absorbs none of the sound"), "The R sentence refers to the microphone and to the level before the context introduces them."),
        _pair1("before the level is read", "the microphone", "moved straight out from the loudspeaker along the same line, to add", "distance",
               ("far from every wall", "absorbs none of the sound"),
               "The microphone had been moved out on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further distance of the microphone straight out from the loudspeaker along the same line before the level is read (the base states the distance when today's session begins; the question counts "
          "the distance as it stands when the level is read); the pair-0 D wheels a glassware trolley away from the bench; no C and no K (see NO_C, NO_K).")

# --- S532 --------------------------------------------------------------------------------------------------------------------------

S532 = _spec(
    "S532", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(18.0, 26.0, 36.0), heldout_values=(24.0, 30.0),
    relevant=rv.RelevantWiring("L", "add", "A further length of the same pipe, of the same radius, joined on at one end with no step in the bore, adds its length to the length of the pipe, so L becomes L + q."),
    scene_clause="A telescopic pointer on the lecture bench is too short to reach the top of the diagram that the demonstrator is explaining.",
    scene_object_rationale="A telescopic pointer on the lecture bench carries no sound of the experiment and no air column; drawing it out a further stretch changes only the pointer, which has no connection with the pipe, its "
                           "air or the blower.",
    scene_refs=("pointer",), target_terms=("pipe", "air", "resonance", "sound", "tube", "note", "blown"),
    pairs=(
        _pair0("before the pipe is blown", "a further length of the same pipe has been joined on at one end with no step in the bore, to add",
               "the telescopic pointer on the lecture bench has been drawn out a further stretch, to reach the top of the diagram, to add", "length",
               "Drawing the telescopic pointer out a further stretch changes only the pointer; the pipe, its air and its blower keep their values.",
               ("open at both ends", "rigid and loses no sound"), "The R sentence refers to the pipe and to its blowing before the context introduces them."),
        _pair1("before the pipe is blown", "the pipe", "joined to a further length of the same pipe at one end with no step in the bore, to add", "length",
               ("open at both ends", "rigid and loses no sound"),
               "The further length had been joined to the pipe on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further length of the same pipe joined on at one end with no step in the bore before the pipe is blown (the base states the length of the pipe when today's session begins; the question counts the whole "
          "pipe); the pair-0 D draws out a telescopic pointer; no C and no K (see NO_C, NO_K).")

# --- S533 --------------------------------------------------------------------------------------------------------------------------

S533 = _spec(
    "S533", quantity_phrase="a further thickness", quantity_type="length", unit="cm", values=(0.8, 1.5, 3.0), heldout_values=(1.4, 2.5),
    relevant=rv.RelevantWiring("d", "add", "A further layer of the same board bonded to the partition in perfect contact, so that the two move as one sheet, adds its thickness to the thickness of the board, so d becomes d + q."),
    scene_clause="The stand of a spectrometer on the side bench sits too low for the observer to read its dial.",
    scene_object_rationale="The stand of a spectrometer on the side bench makes no sound that reaches the partition and is no part of it; slipping a block under its base changes only the stand, which has no connection with the "
                           "board, the opening or the sound wave.",
    scene_refs=("spectrometer",), target_terms=("partition", "board", "sound", "wave", "level", "air", "opening"),
    pairs=(
        _pair0("before the sound meets the board", "a further layer of the same board has been bonded to the partition in perfect contact, the two moving as one sheet, to add",
               "a further sheet of plywood has been laid under the foot of the spectrometer stand on the side bench to add", "thickness",
               "Laying a further sheet of plywood under the foot of the spectrometer stand changes only the stand; the partition, its board and the sound keep their values.",
               ("every part of it moves together", "no sound goes round it"), "The R sentence refers to the board and to the sound before the context introduces them."),
        _pair1("before the sound meets the board", "the partition", "bonded to a further layer of the same board in perfect contact, the two moving as one sheet, to add", "thickness",
               ("every part of it moves together", "no sound goes round it"),
               "The further layer had been bonded to the partition on an earlier day, for one run, which is over; the thickness stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further layer of the same board bonded to the partition in perfect contact before the sound meets it (the base states the thickness when today's session begins; the question counts the whole board "
          "as it stands when the sound meets it); the pair-0 D slips a block under a spectrometer stand; no C and no K (see NO_C, NO_K).")

# --- S534 --------------------------------------------------------------------------------------------------------------------------

S534_C = r2.CancellingV2(
    rv.CancellingSpec(
        "the distance of the bead from the probe", "length", "mm", (4.0, 7.0, 11.0), "The bead {relation} {value} {unit} from the probe when the first wavefront under study leaves the probe.",
        (P("c0", "is"), P("c1", "has been measured at")),
        "c/f0 - c*(((q + c/f0)/(c + v))*(1 - v/c) + q/c - (q/(c + v)*(1 - v/c) + q/c))",
        ("the wavefront that leaves the probe at the time t meets the bead, which is q from the probe when the first front leaves and approaches it at the speed v straight along the line joining them, at the time (q + c t)/(c + v)",
         "the reflected front is back at the probe at that time plus the remaining distance over c, so the arrival time is ((q + c t)/(c + v))(1 - v/c) + q/c, which is t (c - v)/(c + v) + 2 q/(c + v), and the wavelength of the echo is c times the difference of the arrival "
         "times of two fronts sent one period 1/f0 apart, in which q cancels"),
        "c/f0 - c/(f0 + f0*2*(v/c)*(1 + q*f0/c))", nonnumeric_fill="a known value"),
    "uncommon", "That the Doppler shift of an echo from a steadily moving reflector does not depend on its distance from the probe is a known property of a steady Doppler measurement, but it is not a named textbook result: the "
                "distance sets the delay of every echo by the same amount, so it drops out of the time between two echoes.", (8.0, 13.0))

S534 = _spec(
    "S534", quantity_phrase="a further speed", quantity_type="speed", unit="mm/s", values=(12.0, 16.0, 34.0), heldout_values=(22.0, 42.0),
    relevant=rv.RelevantWiring("v", "add", "A further speed given to the belt by a turn of its speed control, the bead moving with the belt along the same line, adds to the speed of the belt, and so of the bead, so v becomes v + q."),
    cancelling=S534_C,
    scene_clause="A strip-chart recorder at the end of the bench logs the temperature of the room, and its paper runs too slowly to resolve the traces.",
    scene_object_rationale="A strip-chart recorder at the end of the bench logs the temperature of the room and sends no sound into the water of the tank; running its paper drive faster changes only the recorder, which has no "
                           "connection with the probe, the belt or the bead.",
    scene_refs=("chart recorder",), target_terms=("belt", "bead", "echo", "probe", "ultrasound", "water", "tank", "frequency"),
    pairs=(
        _pair0("before the probe is switched on", "the speed control of the belt has been turned up, the bead moving with the belt along the same line, to add",
               "the paper drive of the chart recorder has been set to run faster, to resolve the traces, to add", "speed",
               "Setting the paper drive of the chart recorder to run faster changes only the recorder; the probe, the belt and the bead keep their values.",
               ("far below the speed of sound", "still water"), "The R sentence refers to the belt and to the echo before the context introduces them."),
        _pair1("before the probe is switched on", "the belt", "run faster by a turn of its speed control, the bead still moving with it along the same line, to add", "speed",
               ("far below the speed of sound", "still water"),
               "The belt had been run faster on an earlier day, for one run, which is over; the speed stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further speed given to the belt by a turn of its speed control, the bead moving with it along the same line, before the probe is switched on (the base states the speed when today's session begins and that the belt runs steadily while the probe sounds; the "
          "question counts the speed as it stands while the probe is sounding; wave-14 repair, GPT: the old anchor 'before the echo is received' did not settle whether the speed changed before the sound was reflected); the pair-0 D runs the paper drive of a chart recorder faster; C is the distance of the bead from the probe (it cancels in the frequency of the echo); no K.")

# --- S535 --------------------------------------------------------------------------------------------------------------------------

S535 = _spec(
    "S535", quantity_phrase="a further mass", quantity_type="mass", unit="g", values=(0.9, 1.1, 2.8), heldout_values=(1.7, 3.4),
    relevant=rv.RelevantWiring("mc", "add", "A further mass of the same clay pressed on to the same lump at the tip of the prong adds its mass to the lump, so mc becomes mc + q."),
    scene_clause="A small spring balance on a stand at the end of the bench carries paper clips as its load for a force-extension demonstration, and it stretches too little to read its scale.",
    scene_object_rationale="A spring balance on a stand at the end of the bench makes no sound that reaches the forks and is no part of them; hanging a further paper clip on it changes only the balance, which has no connection with the "
                           "forks, their prongs or the clay.",
    scene_refs=("spring balance",), target_terms=("fork", "prong", "clay", "beat", "tip", "frequency"),
    pairs=(
        _pair0("before the forks are sounded", "a further mass of the same clay has been pressed on to the lump at the tip of the prong of the first fork, to add",
               "a further paper clip has been hung on the spring balance on the stand at the end of the bench, to stretch it further, to add", "mass",
               "Hanging a further paper clip on the spring balance changes only the balance; the forks, their prongs and the clay keep their values.",
               ("small and the damping is negligible", "stiffness stays the same"), "The R sentence refers to the clay and to the forks before the context introduces them."),
        _pair1("before the forks are sounded", "the first fork", "given a further mass of the same clay, pressed on to the lump at the tip of its prong, to add", "mass",
               ("small and the damping is negligible", "stiffness stays the same"),
               "The further clay had been pressed on to the lump on an earlier day, for one run, which is over; the mass stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further mass of the same clay pressed on to the same lump at the tip of the prong before the forks are sounded (the base states the mass of the lump when today's session begins; the question counts the "
          "whole lump); the pair-0 D hangs a further paper clip on a spring balance; no C and no K (see NO_C, NO_K).")

# --- S536 --------------------------------------------------------------------------------------------------------------------------

S536 = _spec(
    "S536", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(6.0, 11.0, 17.0), heldout_values=(9.0, 13.0),
    relevant=rv.RelevantWiring("d", "add", "A further length of the same foam pushed into the duct against the plug, filling the cross-section with no gap, adds its length to the plug, so d becomes d + q."),
    scene_clause="A retort stand on the bench holds a clamp for a thermometer, and the stand is too short for the clamp to reach the beaker.",
    scene_object_rationale="A retort stand on the bench makes no sound that reaches the duct and is no part of it; screwing a rod into its top changes only the stand, which has no connection with the duct, the foam or the "
                           "sound wave.",
    scene_refs=("retort stand",), target_terms=("duct", "foam", "plug", "sound", "wave", "level", "intensity"),
    pairs=(
        _pair0("before the sound passes", "a further length of the same foam has been pushed into the duct against the plug, filling the cross-section with no gap, to add",
               "a further rod has been screwed into the top of the retort stand on the bench, to bring the clamp to the beaker, to add", "length",
               "Screwing a further rod into the top of the retort stand changes only the stand; the duct, its foam and the sound keep their values.",
               ("faces of the foam reflect no sound", "rigid walls that lose no sound"), "The R sentence refers to the foam and to the sound before the context introduces them."),
        _pair1("before the sound passes", "the plug", "pushed against by a further length of the same foam, filling the cross-section with no gap, to add", "length",
               ("faces of the foam reflect no sound", "rigid walls that lose no sound"),
               "The further length of foam had been pushed into the duct on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further length of the same foam pushed into the duct against the plug, filling the cross-section with no gap, before the sound passes (the base states the length of the plug when today's session begins; "
          "the question counts the whole plug); the pair-0 D screws a further rod into a retort stand; no C and no K (see NO_C, NO_K).")

# --- S537 --------------------------------------------------------------------------------------------------------------------------

S537 = _spec(
    "S537", quantity_phrase="a further length", quantity_type="length", unit="m", values=(110.0, 560.0, 680.0), heldout_values=(190.0, 470.0),
    relevant=rv.RelevantWiring("r", "add", "A further length of the same cable paid out straight along the same line, the hydrophone staying at the same depth, adds its length to the range, so r becomes r + q."),
    scene_clause="A reel of signal cable in the instrument hut on the quay is too short to reach the mast that it is to feed.",
    scene_object_rationale="A reel of signal cable in the instrument hut on the quay carries no signal of the experiment and is no part of the projector, the tow cable or the hydrophone; splicing a further length onto it changes only "
                           "the reel, which has no connection with the sea trial.",
    scene_refs=("signal cable",), target_terms=("projector", "hydrophone", "sea", "sound", "tow", "range", "buoy"),
    pairs=(
        _pair0("before the level is recorded", "a further length of the same cable has been paid out from its drum, the cable still straight and the hydrophone hanging still at the same depth, to add",
               "a further length of cable has been spliced onto the end of the reel of signal cable in the instrument hut, to reach the mast, to add", "length",
               "Splicing a further length of cable onto the reel of signal cable changes only the reel; the projector, the tow cable and the hydrophone keep their values.",
               ("radiates a steady acoustic power", "absorbs the sound steadily"), "The R sentence refers to the tow cable and to the level before the context introduces them."),
        _pair1_by("before the level is recorded", "the hydrophone", "let out further on the same cable, still straight and the hydrophone hanging still at the same depth, lengthening the cable paid out by",
                  ("radiates a steady acoustic power", "absorbs the sound steadily"),
                  "The hydrophone had been let out further on the cable on an earlier day, for one run, which is over; the length paid out stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further length of the same tow cable paid out straight along the same line before the level is recorded (the base states the length paid out, which is the range, when today's session begins; the "
          "question counts the whole length as it stands when the level is recorded); the pair-0 D splices a length onto a reel of signal cable; no C and no K (see NO_C, NO_K).")

# --- S538 --------------------------------------------------------------------------------------------------------------------------

S538 = _spec(
    "S538", quantity_phrase="a further area", quantity_type="area", unit="m^2", values=(6.0, 12.0, 20.0), heldout_values=(9.0, 15.0),
    relevant=rv.RelevantWiring("St", "add", "A further area of the same absorber boards hung on the walls over bare plaster adds its area to the area covered by boards, so St becomes St + q."),
    scene_clause="A dust sheet in the apparatus store behind the solid end wall of the room covers too little of the instruments on the shelves.",
    scene_object_rationale="A dust sheet in the apparatus store behind the solid end wall of the room is no part of the room, makes no sound in it and lies outside its volume and surfaces; spreading a further sheet over the shelves changes "
                           "only the store, which has no connection with the boards, the walls or the sound field of the room.",
    scene_refs=("dust sheet",), target_terms=("room", "boards", "absorber", "sound", "reverberation", "walls", "plaster"),
    pairs=(
        _pair0("before the room is measured", "a further area of the same absorber boards has been hung on the walls over bare plaster, to add",
               "a further dust sheet has been laid over the bare instruments on the shelves of the apparatus store to add", "area",
               "Spreading a further dust sheet over the instruments in the store changes only the store; the room, its boards and its walls keep their values.",
               ("diffuse", "negligible amount"), "The R sentence refers to the boards and to the measurement of the room before the context introduces them."),
        _pair1("before the room is measured", "the room", "hung with a further area of the same absorber boards over bare plaster, to add", "area",
               ("diffuse", "negligible amount"),
               "The further boards had been hung on the walls on an earlier day, for one run, which is over; the area stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further area of the same absorber boards hung on the walls over bare plaster before the room is measured (the base states the area covered by boards when today's session begins; the question counts "
          "the whole area of boards); the pair-0 D spreads a further dust sheet over instruments in a store behind the solid end wall; no C and no K (see NO_C, NO_K).")

# --- S539 --------------------------------------------------------------------------------------------------------------------------

S539 = _spec(
    "S539", quantity_phrase="a further distance", quantity_type="length", unit="m", values=(0.7, 3.8, 5.2), heldout_values=(2.4, 5.8),
    relevant=rv.RelevantWiring("x", "add", "The microphone, moved straight out along the same perpendicular bisector away from the line joining the loudspeakers, adds its displacement to its distance from that line, so x becomes x + q."),
    scene_clause="A mobile whiteboard on castors beside the bench stands too close to the bench for the whole class to read it.",
    scene_object_rationale="A mobile whiteboard on castors beside the bench makes no sound and is no part of the loudspeakers or the microphone; rolling it away from the bench changes only the whiteboard, which has no connection "
                           "with the loudspeakers, the microphone or the sound.",
    scene_refs=("whiteboard",), target_terms=("loudspeaker", "microphone", "level", "sound", "hall", "bisector"),
    pairs=(
        _pair0("before the level is read", "the stand of the microphone has been moved out along the same perpendicular bisector, still level with the loudspeakers, to add",
               "the mobile whiteboard on castors has been rolled away from the bench, to be read by the whole class, to add", "distance",
               "Rolling the mobile whiteboard away from the bench changes only the whiteboard; the loudspeakers, the microphone and the hall keep their values.",
               ("same frequency, the same amplitude and the same phase", "far from every wall"), "The R sentence refers to the microphone and to the level before the context introduces them."),
        _pair1("before the level is read", "the microphone", "moved out along the same perpendicular bisector, still level with the loudspeakers, to add", "distance",
               ("same frequency, the same amplitude and the same phase", "far from every wall"),
               "The microphone had been moved out on an earlier day, for one run, which is over; the distance stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further distance of the microphone straight out along the same perpendicular bisector before the level is read (the base states the distance from the line joining the loudspeakers when "
          "today's session begins; the question counts the distance as it stands when the level is read); the pair-0 D rolls a mobile whiteboard away from the bench; no C and no K (see NO_C, NO_K).")

# --- S540 --------------------------------------------------------------------------------------------------------------------------

S540 = _spec(
    "S540", quantity_phrase="a further length", quantity_type="length", unit="cm", values=(7.0, 14.0, 19.0), heldout_values=(13.0, 18.0),
    relevant=rv.RelevantWiring("l2", "add", "A further length of the same pipe, of the same bore, joined into the longer branch with no step and no leak, adds its length to the longer branch, so l2 becomes l2 + q."),
    scene_clause="A magnifier on a telescopic arm stands over the log book on the side bench, and its arm is too short to bring the lens over the page.",
    scene_object_rationale="A magnifier on a telescopic arm over the log book makes no sound and carries no air column of the experiment; drawing its arm out a further stretch changes only the magnifier, which has no connection with "
                           "the pipe, its branches or the sound.",
    scene_refs=("magnifier",), target_terms=("pipe", "branch", "junction", "sound", "wave", "attenuation", "tube"),
    pairs=(
        _pair0("before the sound is sent through", "a further length of the same pipe has been joined into the longer branch with no step in the bore and no leak, to add",
               "the telescopic arm of the magnifier over the log book has been drawn out a further stretch, to bring the lens over the page, to add", "length",
               "Drawing the telescopic arm of the magnifier out a further stretch changes only the magnifier; the pipe, its branches and the sound keep their values.",
               ("reflect nothing", "no other loss"), "The R sentence refers to the pipe and to the sound before the context introduces them."),
        _pair1("before the sound is sent through", "the longer branch", "joined to a further length of the same pipe with no step in the bore and no leak, to add", "length",
               ("reflect nothing", "no other loss"),
               "The further length had been joined into the longer branch on an earlier day, for one run, which is over; the length stated when today's session begins is not changed by it."),
    ),
    notes="M500 phase 4 b14: R is a further length of the same pipe joined into the longer branch with no step and no leak before the sound is sent through (the base states the length of the longer branch when today's session begins; "
          "the question counts the longer branch as it stands when the sound passes); the pair-0 D draws out the telescopic arm of a magnifier; no C and no K (see NO_C, NO_K).")

ROLE_SPECS: dict[str, r2.RoleSpecV2] = {s.structure_id: s for s in (S531, S532, S533, S534, S535, S536, S537, S538, S539, S540)}
SPECS = ROLE_SPECS

STRUCTURE_FACTORIES = {f().structure_id: f for f in lg.ALL}

K_KINDS: dict[str, str] = {}

# Structures that cannot honestly carry the design.
INFEASIBLE: dict[str, str] = {}

NO_C: dict[str, str] = {
    "S531": "The level follows from the power, the distance and the reference intensity, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S532": "The frequency follows from the speed of sound, the length and the radius, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S533": "The level follows from the incident level, the density and the thickness of the board, the frequency and the properties of the air, all of which survive; the stiffness of the board does not enter a relation, "
            "and nothing is carried through a relation and then cancelled.",
    "S535": "The beat follows from the frequency, the effective mass and the mass of the clay, all of which survive; the stiffness of the fork would cancel in the ratio of the two frequencies, but it is not a quantity of "
            "the problem, because the stated frequency fixes it, and nothing else is carried through a relation and then cancelled.",
    "S536": "The level follows from the entrance level, the absorption coefficient and the length of the plug, all of which survive; the cross-section of the duct would cancel in the ratio of the powers, but it is "
            "not a quantity of the problem, and a C built on it would be an identity written for the purpose.",
    "S537": "The level follows from the power, the range, the absorption and the constants, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S538": "The time follows from the volume, the areas, the two coefficients and Sabine's constant, all of which survive; the speed of sound cancels inside Sabine's constant but is not a quantity of the problem, and nothing else "
            "is carried through a relation and then cancelled.",
    "S539": "The level follows from the power, the separation, the distance, the properties of the air and the reference pressure, all of which survive; no further quantity enters a relation and then cancels for a physical reason.",
    "S540": "The attenuation follows from the frequency, the speed of sound and the two lengths, all of which survive; the cross-section of the pipe does not enter a relation, and nothing is carried through a relation and then cancelled.",
}
NO_K: dict[str, str] = {
    "S537": "Spherical spreading holds while the water is deeper than the range, which the base states; for shallower water the confined sound has only a far-field approximation, P/(2 pi r H), that is not exact on the whole "
            "complement and jumps by a factor two at H = r, so that no law with an exact closed form covers the whole complement of the regime; a K here would be fake.",
    "S531": "The inverse-square law holds for a point source in a free field, which the base states; a loudspeaker of finite size has a near field whose law has no closed form in the stated quantities, and no independent quantity of "
            "the problem selects it with an exact complement.",
    "S532": "The effective-length law holds while the radius is small compared with the wavelength, a condition on the radius, which is an input of the gold; the end correction of a wide pipe has no exact closed form, and the "
            "limit law of the stated correction differs from it by less than the 1 per cent by which a K foil must differ, so that a K here would be fake.",
    "S533": "The normal-incidence law of a limp sheet is exact for a sheet with no stiffness; a sheet with bending stiffness has a coincidence frequency and a different law with an independent quantity, the stiffness, which the "
            "problem does not carry, and for a plane wave at normal incidence the stiffness does not act at all, so that no independent quantity selects another exact law.",
    "S534": "The echo frequency f0 (c + v)/(c - v) is exact for a point reflector moving straight towards the probe at any speed below the speed of sound in still water; its limit 2 f0 v/c for the shift of the frequency, and so the corresponding limit for the shortening of the wavelength, differs from it by less than the 1 per cent by which a K foil must "
            "differ at every speed of the problem, and above the speed of sound the premise is contradicted; the laws are nested, not alternatives, so a K here would be fake.",
    "S535": "The frequency of a mass on a spring of fixed stiffness is exact for small amplitude; the tine of a fork has distributed mass, but the base states the effective mass referred to the tips, and no independent quantity "
            "of the problem selects another law with a closed form.",
    "S536": "The exponential law holds in the foam by the statement of the base; a foam whose faces reflect part of the sound would have a different law with the reflection coefficient, an independent quantity, but the base states "
            "that the faces reflect none, and a K built on a premise stated as the opposite would be a contradiction and not a regime.",
    "S538": "Sabine's formula T = 0.161 V/A is the limit of Eyring's formula for a mean absorption coefficient that goes to zero; wherever Sabine's formula holds (a mean coefficient below one fifth) Eyring's differs from it by "
            "less than the 1 per cent by which a K foil must differ only for coefficients below about 0.02, and the two are nested, not alternatives, so that no law with an exact complement differs from the stated one at every state; a K here would be fake.",
    "S539": "The pressures of two sources driven in phase add at an equidistant point, which is exact; the law for two incoherent sources adds intensities, but it applies to sources of different frequencies, a condition that the "
            "problem states the opposite of, and no independent quantity of the problem selects it.",
    "S540": "The wave leaving is the mean of the two waves when the pipes are narrow compared with the wavelength, a condition on the radius, which is not a quantity of the problem; above the cut-off frequency of the first cross mode "
            "the wave in each branch is no longer a plane wave and there is no exact closed form in the stated quantities.",
}


def structure(structure_id: str) -> gr.Structure:
    """The new structure with the spec's scene clause appended to its base context."""

    return r2.with_scene(STRUCTURE_FACTORIES[structure_id](), ROLE_SPECS[structure_id].scene_clause)


# What the H4 trace extractor (`TraceContext.target_phrases` / `target_symbols`) must read as a statement of the target: a phrase of the
# question, its head noun and the conventional symbols of the target quantity (and the graph's target node name).
TARGET_TERMS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "S531": (("what intensity level does the microphone read", "intensity level"), ("L", "Lp", "level")),
    "S532": (("what is the frequency of the lowest resonance", "frequency of the lowest resonance"), ("f", "nu", "frequency")),
    "S533": (("what is the intensity level of the transmitted sound", "intensity level of the transmitted sound"), ("Lout", "L", "level")),
    "S534": (("by how much is the wavelength of the echo shorter", "wavelength of the echo shorter"), ("dl", "Dl", "shortening")),
    "S535": (("what is the beat frequency of the two forks", "beat frequency"), ("fb", "f", "beat")),
    "S536": (("what is the intensity level of the sound at the far face", "intensity level of the sound at the far face"), ("Lout", "L", "level")),
    "S537": (("what pressure level does the hydrophone record", "pressure level"), ("L", "Lp", "level")),
    "S538": (("what is the reverberation time of the room", "reverberation time"), ("T", "T60", "time")),
    "S539": (("what sound pressure level does the microphone read", "sound pressure level"), ("L", "Lp", "level")),
    "S540": (("by how many decibels is the intensity level of the sound leaving", "intensity level of the sound leaving"), ("att", "A", "attenuation")),
}
