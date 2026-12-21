"""Builds ml/data/train.csv (training) and ml/data/test.csv (independent test).

Training data = hand-written seed sentences + simple template expansion.
Test data     = separate hand-written sentences that never appear in training.
Run:  python build_dataset.py
"""
import csv, itertools, random
from pathlib import Path

random.seed(42)
DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)

# ---------- TRAINING: seed sentences ----------
SEED = {
 "Plumbing": [
  "Water is leaking from the kitchen tap", "The bathroom pipe is leaking under the sink",
  "Toilet is clogged and will not flush", "Drain is blocked and water is overflowing",
  "No water supply in the bathroom since morning", "Low water pressure in the shower",
  "The geyser is leaking water onto the floor", "Water tank is overflowing on the terrace",
  "Sewage smell and blocked drainage near the balcony", "Washbasin tap is dripping continuously",
  "Pipe burst in the wall causing dampness", "Bathroom flush tank keeps running",
  "Water seepage from the ceiling after the upstairs bathroom was used",
  "Kitchen sink is choked with water standing", "Hot water is not coming from the tap",
  "Leaking pipe in the common wash area", "Dirty brown water coming from the tap",
  "Water leakage in the bathroom wall", "The washing machine inlet pipe is leaking",
  "Manhole overflowing with sewage outside the block"],
 "Electrical": [
  "Power cut in my flat since last night", "The bedroom light is not working",
  "Ceiling fan has stopped working", "Switch board is loose and the socket is damaged",
  "Frequent voltage fluctuation damaging appliances", "Corridor lights are not turning on",
  "Electric meter is not working properly", "Wiring in the hall looks old and the plug point is dead",
  "Circuit breaker keeps tripping again and again", "Street light near the gate is not working",
  "Bulb in the stairwell has fused", "Inverter is not charging and power backup failed",
  "The power socket in the kitchen is not working", "Tube light is flickering in the passage",
  "Generator is not switching on during power failure", "Fan regulator is broken in the bedroom",
  "Electricity supply keeps going off every evening", "Doorbell is not working",
  "Parking area lights are fused", "Air conditioner socket has no power"],
 "Security": [
  "Unknown person is loitering near the main gate", "Security guard is not present at the entrance at night",
  "CCTV camera in the parking lot is not working", "Gate lock is broken and anyone can enter",
  "Strangers entered the building without registering", "Visitor register is not maintained at the gate",
  "Bike stolen from the parking area", "Suspicious people hanging around the block at night",
  "Intercom at the gate is not working", "Guard sleeping on duty during the night shift",
  "Someone tried to break into the flat on the ground floor", "Boundary wall gate is left open all night",
  "Delivery persons enter without any verification", "Theft reported in the corridor last night",
  "Main entrance access card reader is faulty", "Street dogs and outsiders entering because the gate is open",
  "Lock of the terrace door is broken and outsiders go up", "Need more security patrolling at night",
  "Burglary attempt near the parking", "Stranger kept ringing doorbells on our floor"],
 "Cleanliness": [
  "Garbage is not collected for three days", "Stairs are very dirty and not swept",
  "Dustbins are overflowing near the entrance", "Corridor has not been mopped for a week",
  "Foul smell from the garbage area", "Cockroaches and insects in the common area",
  "Lobby floor is filthy and needs cleaning", "Leaves and trash piled up in the garden",
  "Sweeper has not come this week", "Litter thrown all over the compound",
  "Terrace is full of dust and bird droppings", "Mosquito breeding because of dirty stagnant water in the yard",
  "Garbage chute is blocked and smells terrible", "Common bathroom is unhygienic and unclean",
  "Rats seen near the waste bins", "Parking area is dirty with trash everywhere",
  "Dead rat near the staircase needs removal", "Please clean the cobwebs and dust in the lobby",
  "Wet waste bin not cleared today", "Playground is littered with plastic and wrappers"],
 "Lift": [
  "The lift is not working", "Elevator stops between floors", "Lift door does not close properly",
  "Elevator makes loud noise while moving", "Lift buttons are not responding",
  "The lift has been out of service for two days", "Elevator is very slow and jerks while going up",
  "Lift light is not working inside the cabin", "Lift does not stop at my floor",
  "Elevator display shows wrong floor numbers", "Lift is stuck on the ground floor and will not come up",
  "Lift alarm button is not working", "Elevator door opens on its own",
  "The lift needs maintenance and shakes a lot", "Lift fan is not working inside",
  "Lift tripped and is not responding to the call button", "Elevator cabin is dirty and the mirror is broken",
  "Service lift is closed without notice", "Lift stops working during power cuts",
  "Lift floor indicator is dead"],
 "Other": [
  "Neighbour plays loud music late at night", "Parking slot is occupied by someone else",
  "Maintenance bill amount seems wrong", "Request to organise a festival event in the clubhouse",
  "Pets are making too much noise", "Gym equipment is broken in the clubhouse",
  "Swimming pool timings need to be changed", "Request a copy of the society rules",
  "Noise from construction work next door", "Children play area has broken swings",
  "Need permission to renovate the flat", "Notice board is not updated",
  "Visitor parking is always full", "Wi-Fi in the community hall is slow",
  "Request to change the meeting time of the residents association", "Name plate needs to be updated",
  "Garden plants are not being watered", "Parking lines need repainting",
  "Please arrange a new letter box for our flat", "Society newsletter has not been shared"],
}

# ---------- TRAINING: template expansion ----------
TEMPLATES = {
 "Plumbing": (["bathroom","kitchen","balcony","terrace","wash area","flat"],
              ["pipe is leaking","tap is dripping","drain is blocked","toilet is clogged","water pressure is very low","water tank is overflowing"]),
 "Electrical": (["bedroom","hall","corridor","kitchen","staircase","parking"],
              ["light is not working","socket is dead","fan is not working","power keeps tripping","wiring is damaged","switch is broken"]),
 "Security": (["main gate","parking","corridor","ground floor","terrace","block entrance"],
              ["has no guard on duty","CCTV is not working","lock is broken","has a suspicious stranger","is open to outsiders","has a theft problem"]),
 "Cleanliness": (["staircase","lobby","garbage area","corridor","garden","parking"],
              ["is very dirty","has overflowing garbage","needs sweeping","smells bad","has insects","has not been cleaned"]),
 "Lift": (["Block A","Block B","Tower 1","Tower 2","our building","the service"],
              ["lift is not working","elevator is stuck","lift door is not closing","elevator is making noise","lift is very slow","elevator buttons are broken"]),
 "Other": (["clubhouse","community hall","gym","play area","society office","visitor parking"],
              ["timings need review","has a noise problem","needs a new notice","equipment needs replacement","needs a request form","has a billing question"]),
}
rows = [(t, c) for c, ts in SEED.items() for t in ts]
for cat, (places, issues) in TEMPLATES.items():
    combos = list(itertools.product(places, issues))
    random.shuffle(combos)
    for p, i in combos[:20]:
        rows.append((f"The {p} {i}" if cat != "Lift" else f"{p} {i}", cat))
random.shuffle(rows)
with open(DATA / "train.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["text", "category"]); w.writerows(rows)

# ---------- TEST: independent hand-written (never used for training) ----------
TEST = [
 ("Hot water tap in the bathroom keeps dripping all day","Plumbing"),
 ("Kitchen sink is blocked and the water will not drain away","Plumbing"),
 ("There is a pipe leakage in the wall near my washroom","Plumbing"),
 ("Toilet cistern is not filling and flush fails","Plumbing"),
 ("The overhead tank water is spilling over the roof","Plumbing"),
 ("Sewer drain outside our door is choked and stinking","Plumbing"),
 ("Hall tube light has stopped glowing and needs replacement","Electrical"),
 ("Power supply to my flat trips repeatedly every evening","Electrical"),
 ("The switchboard in my room is damaged and sockets are dead","Electrical"),
 ("Voltage keeps fluctuating and my fridge is affected","Electrical"),
 ("Stair lights in block C are all fused","Electrical"),
 ("The ceiling fan in the living room makes no movement","Electrical"),
 ("A stranger without a pass walked into the building tonight","Security"),
 ("Watchman is absent from the front gate after ten pm","Security"),
 ("The surveillance camera near the car park is switched off","Security"),
 ("Someone broke the latch on the entrance gate","Security"),
 ("My scooter was stolen from the basement","Security"),
 ("Suspicious men keep standing outside the compound wall","Security"),
 ("Rubbish has been lying uncollected for days near my block","Cleanliness"),
 ("The lobby floor is covered with dust and has not been mopped","Cleanliness"),
 ("Foul odour from the bins is spreading through the passage","Cleanliness"),
 ("Many cockroaches are crawling around the common corridor","Cleanliness"),
 ("The cleaner skipped our staircase this whole week","Cleanliness"),
 ("Trash bags are scattered across the compound and nobody cleans them","Cleanliness"),
 ("Our elevator has been out of order since Monday","Lift"),
 ("Lift gets stuck between the second and third floor again","Lift"),
 ("The elevator door keeps opening and closing without reason","Lift"),
 ("Strange grinding sound comes from the lift cabin","Lift"),
 ("Lift button panel does not light up when pressed","Lift"),
 ("Elevator takes too long to arrive and shakes while moving","Lift"),
 ("Residents are parking in my reserved slot every day","Other"),
 ("The club house requires booking forms for birthday parties","Other"),
 ("Barking dogs from the next flat disturb everyone at night","Other"),
 ("Please update the annual maintenance charges on the notice board","Other"),
 ("The badminton court net is torn and needs replacing","Other"),
 ("Can the society hold a Diwali get together in the garden hall","Other"),
]
with open(DATA / "test.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["text", "category"]); w.writerows(TEST)
train_texts = {r[0].lower() for r in rows}
assert not any(t.lower() in train_texts for t, _ in TEST), "test leaked into train"
print(f"train={len(rows)} test={len(TEST)}")
