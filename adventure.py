"""The Lantern Woods -- a choose-your-own-adventure in one file.

Story format
------------
The story is data: the ``SCENES`` dict maps a scene id (a string) to a
scene dict.  Scenes are grouped below by area, with comment dividers.

Each scene dict has:

``name``   (optional) -- a short title, printed as a dim header such as
           ``--- THE COLD STREAM ---``.
``text``   -- the prose shown for the scene: a plain string, or a
           function ``f(state) -> str`` for text that depends on what
           the player carries or has done.
``choices`` -- a list of choice dicts (omit these for endings).
``ending`` (endings only) -- the ending title shown after
           ``THE END --``.

Each choice dict needs only ``label`` (what the player reads) and
``next`` (the scene id to jump to; may be the same scene, to
re-render it).  Optional fields:

``requires``  item (or list) the player must carry; otherwise the
              choice shows locked, e.g. ``(you need the brass key)``.
``forbids``   item (or list) the player must NOT carry; otherwise the
              choice shows locked, e.g. ``(you already have the X)``.
``hide``      if true, an unavailable choice is hidden entirely
              instead of shown locked (numbering then shifts).
``take``      item (or list) added to the inventory when chosen.
``give``      item (or list) removed from the inventory (trades);
              applied before ``take``.
``damage``    HP lost when chosen.
``safe_with`` if the player carries this item, ``damage`` is skipped
              and a note is printed instead.
``heal``      HP restored, capped at ``MAX_HP``.
``once``      choice can be used only once per playthrough.
``sets``      flag (or list of flags) added to ``state["flags"]`` so
              dynamic text functions can react to it.

Player state is a dict ``{"hp": MAX_HP, "inv": [], "flags": set(),
"used": set(), "seen": set()}``.  To add a scene, add an entry to
``SCENES`` and point some choice's ``next`` at it -- the engine below
never needs editing to change the story.

Run with:  python adventure.py
"""

import os
import sys

MAX_HP = 5

DIM = "2"
GREEN = "92"
YELLOW = "93"
RED = "91"
CYAN = "96"
MAGENTA = "95"

USE_COLOR = sys.stdout.isatty()
if USE_COLOR and os.name == "nt":
    os.system("")


def paint(code, text):
    if not USE_COLOR:
        return text
    return "\033[{}m{}\033[0m".format(code, text)


# ----- dynamic text functions -----


def _txt_stream(state):
    parts = ["The stream runs cold and quick over smooth stones."]
    if "brass lantern" not in state["inv"]:
        parts.append(
            "Half-buried in the near bank glints a brass lantern,\n"
            "its candle still dry."
        )
    parts.append(
        "The water chatters away north under something wooden --\n"
        "a gate? -- and hurries south past the dark shape of a ruin."
    )
    return "\n\n".join(parts)


def _txt_cellar(state):
    parts = ["Cool stone, gone-off flour, a broken churn."]
    if "bread" not in state["inv"]:
        parts.append(
            "In the corner sits a baker's parcel, tied with string,\n"
            "impossibly preserved."
        )
    parts.append(
        "The west wall has a low black hole in it, breathing cellar\n"
        "air: an old millrace tunnel, by the feel of the draft."
    )
    return "\n\n".join(parts)


def _txt_tunnels(state):
    if "brass lantern" in state["inv"]:
        return (
            "The lantern's light walks ahead of you down a brick\n"
            "tunnel. Old millrace stone, roots through the joints.\n"
            "One end is the cellar you came from; the other end\n"
            "breathes cool moving air -- and a far speck of light."
        )
    return (
        "Blackness, slick brick, and your own breathing. You feel\n"
        "your way along, skinning knuckles, counting steps. Far\n"
        "off: a speck of candlelight. Behind you: the cellar."
    )


def _txt_thicket(state):
    parts = [
        "The western thicket is a wall of needled black. Things\n"
        "glint between the trunks -- eyes, or mushrooms, or worse."
    ]
    if "map scrap" in state["inv"]:
        parts.append(
            "Your map scrap shows a faint inked trail: "
            "'where the black trees walk'."
        )
    else:
        parts.append("Without a map, the thicket is all rumor.")
    return "\n\n".join(parts)


def _txt_hermit(state):
    if "traded_lantern" in state["flags"]:
        text = (
            "The keeper hums as he trims candle stubs. 'Key's in\n"
            "your hand, lantern's on my nail, stew's in your belly.\n"
            "Mind the wolf east, and don't go west without a map.'"
        )
    else:
        text = (
            "The keeper's home is a snug root-cellar of a house, hung\n"
            "with dried herbs and forty candle stubs. He squints at\n"
            "you. 'Forty years I've kept these woods lit,' he says,\n"
            "'and I've never once laid eyes on the Thief. Odd, that.'"
        )
    if "brass lantern" in state["inv"]:
        text += (
            "\n\nHis eyes keep sliding to the brass lantern on your\n"
            "belt. 'That,' he says, too casually, 'is mine. Lost\n"
            "it a week last Tuesday.'"
        )
    return text


def _txt_wolf_den(state):
    if "silver whistle" in state["inv"]:
        return (
            "The den-mouth is empty now; the big wolf is off at his\n"
            "cave-post east. In the trampled moss, something small\n"
            "and silver still catches the starlight."
        )
    return (
        "Three wolf-cubs tumble over one another in the den-mouth\n"
        "while the big wolf is away. Beneath a heap of shed winter\n"
        "fur, something small and silver glints."
    )


def _txt_thief_camp(state):
    if "church lantern" in state["inv"]:
        return (
            "The boy waves from his cart of lanterns, one hook bare.\n"
            "'Told you,' he says smugly. 'Everyone comes back for\n"
            "the big one eventually.'"
        )
    return (
        "Between two leaning trees burns a camp of lanterns -- a\n"
        "dozen, two dozen, all lit, hung on strings like fruit.\n"
        "A boy of ten or so sits on the cart-shafts, eating stew.\n"
        "'Hullo,' he says, like a shopkeeper. 'Come to trade?'"
    )


def _txt_village_gate(state):
    parts = [
        "A log palisade rings the village of Millbrook. A guard with\n"
        "a crossbow and heavy eyelids squints out at you."
    ]
    if "church lantern" in state["inv"]:
        parts.append(
            "His torchlight lands on the big brass church lantern on\n"
            "your arm. \"That's the CHURCH lantern!\" he breathes.\n"
            "\"Open the gate! Open it, you great door!\""
        )
    else:
        parts.append(
            "\"No entry after dark,\" he says. \"The Lantern Thief is\n"
            "out. Strangers get blamed, friend. Come back at a\n"
            "civilized hour.\""
        )
    return "\n\n".join(parts)


SCENES = {
    # ----- the forest edge -----
    "start": {
        "name": "The Forest Edge",
        "text": (
            "You wake on a bed of moss at the edge of the Lantern\n"
            "Woods. Night is settling in. Your stomach growls; a\n"
            "cold drizzle is starting. Three ways out of the\n"
            "clearing: a narrow path north, an orange glow from a\n"
            "cave to the east, and a black tangle of thicket west."
        ),
        "choices": [
            {"label": "Take the path north", "next": "forest_path"},
            {"label": "Head for the cave glow", "next": "cave_mouth"},
            {"label": "Push into the western thicket", "next": "thicket"},
        ],
    },
    "forest_path": {
        "name": "The Pine Path",
        "text": (
            "The path winds downhill between tall pines. You can\n"
            "hear a stream somewhere below, and an old oak by the\n"
            "path has low, climbable branches. The forest edge lies\n"
            "back the way you came."
        ),
        "choices": [
            {"label": "Climb the oak", "next": "treetop"},
            {"label": "Follow the sound of the stream", "next": "stream"},
            {"label": "Back to the forest edge", "next": "start"},
        ],
    },
    "treetop": {
        "name": "The Oak's Crown",
        "text": (
            "From the highest branch you can see for miles. Chimney\n"
            "smoke rises from a village beyond the north trees.\n"
            "East, a cave glow flickers under the hill. South, a\n"
            "ruined water-mill leans over the stream. West, the\n"
            "woods turn truly black. Somewhere out in that black,\n"
            "a dog barks twice and stops."
        ),
        "choices": [
            {"label": "Strike north for the village", "next": "village_gate"},
            {"label": "Climb down and try the cave", "next": "cave_mouth"},
            {"label": "Back down to the path", "next": "forest_path"},
        ],
    },
    # ----- the stream and the mill -----
    "stream": {
        "name": "The Cold Stream",
        "text": _txt_stream,
        "choices": [
            {
                "label": "Take the brass lantern",
                "next": "stream",
                "take": "brass lantern",
                "forbids": "brass lantern",
                "hide": True,
            },
            {"label": "Drink from the stream", "next": "stream_drink", "damage": 1},
            {"label": "Follow the stream downstream", "next": "mill_ruin"},
            {"label": "Climb back up to the path", "next": "forest_path"},
            {"label": "Follow the stream upstream", "next": "gate"},
        ],
    },
    "stream_drink": {
        "name": "Too Sweet",
        "text": (
            "The water is cold and sweet... far too sweet. The stars\n"
            "swirl overhead like candles in a spilled jar, your\n"
            "eyelids sink, and you slide into a confusing dream\n"
            "about your grandmother's cat. You wake on the mossy\n"
            "bank where you began, head throbbing."
        ),
        "choices": [
            {"label": "Shake it off and start again", "next": "start"},
        ],
    },
    "mill_ruin": {
        "name": "The Ruined Mill",
        "text": (
            "Downstream, the stream once turned a great wheel that\n"
            "will never turn again: a ruined mill leans over the\n"
            "water, half its roof open to the stars. Fireflies\n"
            "drift through the broken windows like slow sparks."
        ),
        "choices": [
            {"label": "Step inside the mill", "next": "mill_inside"},
            {"label": "Back upstream", "next": "stream"},
        ],
    },
    "mill_inside": {
        "name": "Inside the Mill",
        "text": (
            "Dust, pigeon droppings, and rotting boards. On a nail\n"
            "hangs a scrap of oilskin: a hand-drawn map, with a\n"
            "trail inked west and the words 'where the black trees\n"
            "walk'. In the corner, a trapdoor gapes over a cool\n"
            "black cellar."
        ),
        "choices": [
            {
                "label": "Take the map scrap",
                "next": "mill_inside",
                "take": "map scrap",
                "forbids": "map scrap",
                "hide": True,
            },
            {
                "label": "Climb down the trapdoor",
                "next": "cellar",
                "damage": 1,
                "safe_with": "brass lantern",
            },
            {"label": "Back outside", "next": "mill_ruin"},
        ],
    },
    "cellar": {
        "name": "The Mill Cellar",
        "text": _txt_cellar,
        "choices": [
            {
                "label": "Take the baker's parcel (bread)",
                "next": "cellar",
                "take": "bread",
                "forbids": "bread",
                "hide": True,
            },
            {
                "label": "Crawl into the millrace tunnel",
                "next": "tunnels",
                "damage": 1,
                "safe_with": "brass lantern",
            },
            {"label": "Climb back up to the mill", "next": "mill_inside"},
        ],
    },
    "tunnels": {
        "name": "The Millrace Tunnel",
        "text": _txt_tunnels,
        "choices": [
            {"label": "Follow the speck of candlelight", "next": "cave_inside"},
            {"label": "Feel your way back to the cellar", "next": "cellar"},
        ],
    },
    # ----- the cave and the hermit -----
    "cave_mouth": {
        "name": "The Cave Mouth",
        "text": (
            "Up close, the glow is candlelight, deep in the hill. A\n"
            "low tunnel bends down toward it. Behind you the dark\n"
            "wood is quiet enough to shout for help."
        ),
        "choices": [
            {"label": "Squeeze into the glowing tunnel", "next": "cave_inside"},
            {"label": "Stand at the mouth and call out", "next": "cave_callout"},
            {"label": "Back west to the forest edge", "next": "start"},
        ],
    },
    "cave_callout": {
        "name": "An Answer",
        "text": (
            "\"Hello? Anyone?\" Your voice rolls into the hill and\n"
            "dies. A beat. Then, from somewhere under your boots,\n"
            "an old voice: \"Nobody shouts in the Lantern Woods\n"
            "unless they're lost. Down here, then -- and mind the\n"
            "wolf.\" A woven-branch hatch creaks open in the\n"
            "hillside, breathing warm candle-smell."
        ),
        "choices": [
            {"label": "Climb down into the hillside", "next": "hermit"},
        ],
    },
    "hermit": {
        "name": "The Old Keeper",
        "text": _txt_hermit,
        "choices": [
            {
                "label": "Show him the brass lantern",
                "next": "hermit",
                "requires": "brass lantern",
                "hide": True,
                "give": "brass lantern",
                "take": "brass key",
                "heal": MAX_HP,
                "once": True,
                "sets": "traded_lantern",
            },
            {"label": "Ask about the Lantern Thief", "next": "hermit_thief"},
            {"label": "Ask about the wolf", "next": "hermit_wolf"},
            {"label": "Rest by his fire", "next": "hermit", "heal": MAX_HP, "once": True},
            {"label": "Take your leave", "next": "cave_mouth"},
        ],
    },
    "hermit_thief": {
        "name": "About the Thief",
        "text": (
            "The keeper snorts. 'Thief! That'd be the Fenwick boy.\n"
            "Collects lanterns because he's scared of the dark --\n"
            "silly, gentle lad. He camps in the deep west woods,\n"
            "past the thicket. Someone ought to walk him home\n"
            "some night.'"
        ),
        "choices": [
            {"label": "Nod and climb back up", "next": "hermit"},
        ],
    },
    "hermit_wolf": {
        "name": "About the Wolf",
        "text": (
            "'Greyback,' he says, fond and wary at once. 'Old,\n"
            "half-blind, got cubs in the west den. There's a\n"
            "silver whistle buried with its last owner out that\n"
            "way -- the wolf knows its voice. Pipe it soft, and\n"
            "he'll stand aside like a gentleman.'"
        ),
        "choices": [
            {"label": "Climb back up", "next": "hermit"},
        ],
    },
    "cave_inside": {
        "name": "The Candle Cave",
        "text": (
            "Inside, dozens of candles ring a tidy little camp.\n"
            "Across the far passage sprawls a huge grey wolf, tail\n"
            "twitching in sleep. Beyond him: a crack of cold\n"
            "daylight -- a way out."
        ),
        "choices": [
            {"label": "Tiptoe past the sleeping wolf", "next": "wolf_wake", "damage": 2},
            {
                "label": "Pipe the silver whistle softly",
                "next": "wolf_pass",
                "requires": "silver whistle",
            },
            {"label": "Back out to the cave mouth", "next": "cave_mouth"},
            {
                "label": "Crawl into the low millrace tunnel",
                "next": "tunnels",
                "damage": 1,
                "safe_with": "brass lantern",
            },
        ],
    },
    "wolf_wake": {
        "name": "A Bad Idea",
        "text": (
            "Your elbow grazes a candle. The wolf's head snaps up.\n"
            "You do not remember the sprint -- only the cave mouth,\n"
            "the pines, and a thorn-scratched, heart-banging minute\n"
            "that ends at the forest edge, two pints of blood\n"
            "lighter."
        ),
        "choices": [
            {"label": "Catch your breath", "next": "start"},
        ],
    },
    "wolf_pass": {
        "name": "A Gentleman of Wolves",
        "text": (
            "The whistle's note is thin and silver. The wolf's ears\n"
            "rise. He considers you with one pale eye, then heaves\n"
            "himself aside like a mountain deciding to move.\n"
            "Beyond him: day-starved daylight and a rutted\n"
            "cart-track."
        ),
        "choices": [
            {"label": "Step out onto the cart-track", "next": "east_edge"},
            {"label": "Back into the candle cave", "next": "cave_inside"},
        ],
    },
    "east_edge": {
        "name": "The Cart-Track",
        "text": (
            "You stand on a cart-track at the eastern lip of the\n"
            "woods. The ruts run north toward village noises and\n"
            "woodsmoke, and east toward wherever ruts go when they\n"
            "finally give up. A lonely haystack crouches by a\n"
            "fence, looking hunted."
        ),
        "choices": [
            {"label": "Follow the ruts north", "next": "village_gate"},
            {"label": "Follow the ruts east, out of the woods", "next": "end_road"},
            {"label": "Search the haystack", "next": "haystack", "once": True},
        ],
    },
    "haystack": {
        "name": "The Haystack",
        "text": (
            "You come up with straw in your collar and one indignant\n"
            "mouse. No eggs, no coins, no secret maps. The haystack\n"
            "keeps its secrets."
        ),
        "choices": [
            {"label": "Back to the track", "next": "east_edge"},
        ],
    },
    # ----- the deep woods -----
    "thicket": {
        "name": "The Black Thicket",
        "text": _txt_thicket,
        "choices": [
            {
                "label": "Follow the map's faint trail",
                "next": "deep_woods",
                "requires": "map scrap",
            },
            {"label": "Push blindly into the dark", "next": "lost_woods", "damage": 1},
            {"label": "Back east to the forest edge", "next": "start"},
        ],
    },
    "lost_woods": {
        "name": "Thoroughly Lost",
        "text": (
            "Ten minutes of weaving between identical black trunks,\n"
            "and every direction looks the same. A branch whips\n"
            "your cheek. You are, you grudgingly admit, going in\n"
            "circles."
        ),
        "choices": [
            {"label": "Retrace your steps", "next": "thicket"},
            {"label": "Push deeper anyway", "next": "lost_woods", "damage": 1},
        ],
    },
    "deep_woods": {
        "name": "Where the Black Trees Walk",
        "text": (
            "The pines here grow bent, like commas. The dark has a\n"
            "texture. Two things are worth noting: a den-mouth in\n"
            "the hillside, strewn with old bones -- and far off,\n"
            "definitely not natural, the glow of many lanterns."
        ),
        "choices": [
            {"label": "Approach the den", "next": "wolf_den"},
            {"label": "Creep toward the lantern glow", "next": "thief_camp"},
            {"label": "Back east by the map trail", "next": "thicket"},
        ],
    },
    "wolf_den": {
        "name": "The Den",
        "text": _txt_wolf_den,
        "choices": [
            {
                "label": "Ease the silver whistle from the fur",
                "next": "wolf_den",
                "take": "silver whistle",
                "forbids": "silver whistle",
                "hide": True,
            },
            {"label": "Back to the bent pines", "next": "deep_woods"},
        ],
    },
    "thief_camp": {
        "name": "The Lantern Thief",
        "text": _txt_thief_camp,
        "choices": [
            {
                "label": "Talk to the boy about the church lantern",
                "next": "thief_deal",
                "forbids": "church lantern",
                "hide": True,
            },
            {
                "label": "Try to snatch the whole cart",
                "next": "thief_fail",
                "once": True,
                "damage": 1,
            },
            {"label": "Ask to stay for dinner", "next": "end_thief", "once": True},
            {"label": "Back to the bent pines", "next": "deep_woods"},
        ],
    },
    "thief_deal": {
        "name": "The Boy's Bargain",
        "text": (
            "He shrugs, sad around the edges. 'They all shout at\n"
            "me. It's not stealing if you LOVE them.' He unhooks\n"
            "the big brass church lantern and holds it out. 'Take\n"
            "it back, then. Tell them Fenwick's sorry. Or don't\n"
            "tell them anything, see if I care.'"
        ),
        "choices": [
            {
                "label": "Take the big lantern",
                "next": "thief_camp",
                "take": "church lantern",
                "forbids": "church lantern",
                "hide": True,
            },
        ],
    },
    "thief_fail": {
        "name": "Caught Red-Handed",
        "text": (
            "You get one hand on a lantern-hook before the boy\n"
            "whistles -- a raw, piercing note -- and every dog in\n"
            "Millbrook answers at once. You run. He can whistle\n"
            "LIKE THAT?"
        ),
        "choices": [
            {"label": "Catch your breath", "next": "deep_woods"},
        ],
    },
    # ----- the village -----
    "village_gate": {
        "name": "Millbrook Gate",
        "text": _txt_village_gate,
        "choices": [
            {
                "label": "Hand over the church lantern",
                "next": "end_hero",
                "requires": "church lantern",
                "hide": True,
            },
            {"label": "Plead to be let in", "next": "village_plead", "take": "bread"},
            {
                "label": "Bang on the gate and demand entry",
                "next": "gate_deny",
                "damage": 1,
            },
        ],
    },
    "village_plead": {
        "name": "A Heel of Bread",
        "text": (
            "The guard's crossbow droops. 'Blest if you don't look\n"
            "half-frozen.' A heel of bread comes through the bars,\n"
            "then a grudging pointing finger: 'Woodcutter's gate,\n"
            "upstream south o' the mill. Knock and mind his dog.\n"
            "Now shoo.'"
        ),
        "choices": [
            {"label": "Shoo", "next": "treetop"},
        ],
    },
    "gate_deny": {
        "name": "Not a Civilized Hour",
        "text": (
            "Your knuckles have barely landed when the guard's dog\n"
            "snaps at your fingers through the bars. \"TOLD you,\"\n"
            "says the guard, with some satisfaction."
        ),
        "choices": [
            {"label": "Slink off", "next": "treetop"},
        ],
    },
    # ----- the mossy gate -----
    "gate": {
        "name": "The Mossy Gate",
        "text": (
            "The stream slips under a tall wooden gate set into a\n"
            "mossy stone wall. The rusty lock hangs shut. Beyond\n"
            "the planks: firelight, the smell of onions, and\n"
            "someone whittling."
        ),
        "choices": [
            {"label": "Knock politely", "next": "end_friendly"},
            {
                "label": "Unlock the gate with the brass key",
                "next": "end_garden",
                "requires": "brass key",
            },
            {"label": "Force the gate open", "next": "end_soggy"},
            {"label": "Back downstream", "next": "stream"},
        ],
    },
    # ----- the endings -----
    "end_friendly": {
        "ending": "a friendly ending",
        "text": (
            "The whittling stops. Bolts slide. A broad woodcutter\n"
            "looks you up and down, sighs like a man whose evening\n"
            "plans are ruined, and stands aside. Stew. A fire. A\n"
            "chair that rocks. At dawn their boy walks you to the\n"
            "road, and the woods let you go."
        ),
    },
    "end_garden": {
        "ending": "a quiet ending",
        "text": (
            "The key turns like it was homesick. You slip through\n"
            "a kitchen garden -- bean rows, a sleeping cat, a\n"
            "scarecrow wearing a better hat than yours -- and out\n"
            "the far wicket onto the mill road. Dawn finds you\n"
            "walking home, whistling."
        ),
    },
    "end_hero": {
        "ending": "a hero's ending",
        "text": (
            "The gate bangs wide. The guard holds the church lantern\n"
            "up like a caught star, and half the village pours out\n"
            "in nightcaps to cheer. Someone starts a collection.\n"
            "The last you see of the woods is firelight on the\n"
            "palisade -- and, far off, one small light moving west,\n"
            "patiently lighting its way home."
        ),
    },
    "end_road": {
        "ending": "a dusty, honest ending",
        "text": (
            "You walk the ruts until the trees give up and the sky\n"
            "comes low and wide over the fields. Your feet hurt.\n"
            "Your pockets hold exactly one silver whistle. It is,\n"
            "all things considered, a fine morning."
        ),
    },
    "end_thief": {
        "ending": "a lantern-lit ending",
        "text": (
            "He brightens like a struck match, splits the stew, and\n"
            "shows you how he rewicks every little flame at dusk:\n"
            "one lantern per tree, all night, every night. You miss\n"
            "the road home. You don't miss it much."
        ),
    },
    "end_soggy": {
        "ending": "a soggy ending",
        "text": (
            "You heave the gate -- and a hidden bell jangles wildly.\n"
            "Dogs. Torchlight. The woodcutter, enormous, holding a\n"
            "ladle like a sword: \"The THIEF!\" You spend the night\n"
            "in a hollow tree, itchy, damp, and wrongly accused."
        ),
    },
    "end_weary": {
        "ending": "a weary ending",
        "text": (
            "You wake at dawn in the old keeper's cart, bundled like\n"
            "cargo, while he clucks at his mule. The village feeds\n"
            "you and asks no questions, but you know, and the woods\n"
            "know: the woods won."
        ),
    },
}


# Engine -- the part that runs the story. You should not need to touch it.


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def new_state():
    return {"hp": MAX_HP, "inv": [], "flags": set(), "used": set(), "seen": set()}


def ask(prompt="> "):
    try:
        return input(prompt).strip()
    except EOFError:
        print()
        sys.exit(0)


def unmet_reason(choice, state):
    for item in _as_list(choice.get("requires")):
        if item not in state["inv"]:
            return "you need the {}".format(item)
    for item in _as_list(choice.get("forbids")):
        if item in state["inv"]:
            return "you already have the {}".format(item)
    return None


def shown_choices(state, scene_id):
    shown = []
    for index, choice in enumerate(SCENES[scene_id].get("choices", [])):
        if choice.get("once") and (scene_id, index) in state["used"]:
            continue
        if choice.get("hide") and unmet_reason(choice, state) is not None:
            continue
        shown.append((index, choice))
    return shown


def apply_choice(state, scene_id, choice_index, choice):
    if choice.get("once"):
        state["used"].add((scene_id, choice_index))
    for item in _as_list(choice.get("give")):
        if item in state["inv"]:
            state["inv"].remove(item)
            print(paint(DIM, "   you hand over the {}".format(item)))
    for item in _as_list(choice.get("take")):
        state["inv"].append(item)
        print(paint(YELLOW, "   you take the {}".format(item)))
    for flag in _as_list(choice.get("sets")):
        state["flags"].add(flag)
    damage = choice.get("damage") or 0
    if damage:
        safe_item = None
        for item in _as_list(choice.get("safe_with")):
            if item in state["inv"]:
                safe_item = item
                break
        if safe_item is not None:
            print(paint(DIM, "   (the {} spares you the worst of it)".format(safe_item)))
        else:
            state["hp"] = max(0, state["hp"] - damage)
            print(paint(RED, "   -{} HP".format(damage)))
    heal = choice.get("heal") or 0
    if heal:
        gained = min(MAX_HP, state["hp"] + heal) - state["hp"]
        if gained > 0:
            state["hp"] += gained
            print(paint(GREEN, "   +{} HP".format(gained)))


def status_bar(state):
    hp = state["hp"]
    if hp > MAX_HP * 0.6:
        color = GREEN
    elif hp > MAX_HP * 0.3:
        color = YELLOW
    else:
        color = RED
    bar = "#" * hp + "-" * (MAX_HP - hp)
    carrying = ", ".join(state["inv"]) if state["inv"] else "nothing"
    return paint(color, "   HP {}/{} [{}]".format(hp, MAX_HP, bar)) + paint(
        DIM, "   carrying: {}".format(carrying)
    )


def banner():
    print(paint(CYAN, "=" * 46))
    print(paint(CYAN, "             THE LANTERN WOODS"))
    print(paint(CYAN, "    a choose-your-own-adventure in one file"))
    print(paint(CYAN, "=" * 46))
    print(paint(DIM, "   Get home by dawn. Seven endings hide in these"))
    print(paint(DIM, "   woods. Type h in the game for help."))


ENDINGS_FOUND = set()


def play():
    state = new_state()
    banner()
    current = "start"
    while True:
        scene = SCENES[current]
        if "ending" in scene:
            ENDINGS_FOUND.add(current)
            print()
            print(paint(MAGENTA, "***  THE END -- {}  ***".format(scene["ending"])))
            print()
            text = scene["text"](state) if callable(scene["text"]) else scene["text"]
            print(text)
            total_endings = sum(1 for item in SCENES.values() if "ending" in item)
            print(
                paint(
                    DIM,
                    "   scenes seen this run: {}/{}   |   endings found: {}/{}".format(
                        len(state["seen"]), len(SCENES), len(ENDINGS_FOUND), total_endings
                    ),
                )
            )
            answer = ask("\nPlay again? (y/n) > ").lower()
            if answer == "y":
                state = new_state()
                current = "start"
                continue
            print("\nGoodnight, wanderer.")
            sys.exit(0)

        state["seen"].add(current)
        if scene.get("name"):
            print(paint(DIM, "\n--- {} ---".format(scene["name"].upper())))
        print()
        text = scene["text"](state) if callable(scene["text"]) else scene["text"]
        print(text)
        shown = shown_choices(state, current)
        for number, (_index, choice) in enumerate(shown, 1):
            line = "  {}. {}".format(number, choice["label"])
            reason = unmet_reason(choice, state)
            if reason is not None:
                line += paint(DIM, "   ({})".format(reason))
            print(line)
        print("\n{}".format(status_bar(state)))

        command = ask("> ").lower()
        if command in ("i", "inv", "inventory"):
            if state["inv"]:
                print(paint(DIM, "   " + ", ".join(state["inv"])))
            else:
                print(paint(DIM, "   empty pockets"))
            continue
        if command in ("e", "eat"):
            if "bread" not in state["inv"]:
                print(paint(DIM, "   No bread to eat."))
            elif state["hp"] >= MAX_HP:
                print(paint(DIM, "   You're unhurt -- save the bread."))
            else:
                state["inv"].remove("bread")
                state["hp"] = min(MAX_HP, state["hp"] + 2)
                print(paint(GREEN, "   +2 HP (stale but honest bread)"))
            continue
        if command in ("h", "help"):
            print(paint(DIM, "   Type a number to choose.  i = inventory   e = eat bread"))
            print(paint(DIM, "   h = help   q = quit.  Locked choices need a certain item."))
            continue
        if command in ("q", "quit"):
            print("\nYou sit down under a pine and let the woods keep you a while.")
            sys.exit(0)

        try:
            pick = int(command)
        except ValueError:
            pick = None
        if pick is None or not 1 <= pick <= len(shown):
            print(paint(DIM, "   Pick a number from the list (or i, e, h, q)."))
            continue

        choice_index, choice = shown[pick - 1]
        reason = unmet_reason(choice, state)
        if reason is not None:
            print(paint(DIM, "   Not yet -- {}.".format(reason)))
            continue

        apply_choice(state, current, choice_index, choice)
        if state["hp"] <= 0:
            print(paint(RED, "\nYour legs buckle. The dark rises up soft as moss..."))
            current = "end_weary"
            continue
        current = choice["next"]


if __name__ == "__main__":
    play()
