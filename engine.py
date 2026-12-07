"""RigLab engine: build state, compatibility rules, power maths and slot geometry (no GUI code)."""
import json
import math

from parts_data import PARTS_BY_ID, SLOT_NAMES, CAT_LABEL

S = 1.45                      # pixels per millimetre in the drawing
CX, CY = 40, 30               # top-left of the case in world coordinates
DEFAULT_CASE = (780, 620)
WORLD_W, WORLD_H = 860, 670
FORM_MM = {"ATX": (244, 305), "mATX": (244, 244), "ITX": (170, 170)}
FORM_RANK = {"ITX": 0, "mATX": 1, "ATX": 2}

RAM_SLOTS = ["ram1", "ram2", "ram3", "ram4"]
M2_SLOTS = ["m2_1", "m2_2"]
SATA_SLOTS = ["sata1", "sata2"]
ALL_SLOTS = ["case", "mobo", "cpu", "cooler"] + RAM_SLOTS + ["gpu"] + M2_SLOTS + ["psu"] + SATA_SLOTS
# priority when several slot rectangles overlap under the pointer (first wins)
HIT_ORDER = ["cooler", "cpu"] + RAM_SLOTS + M2_SLOTS + SATA_SLOTS + ["psu", "gpu", "mobo", "case"]

DEPENDENTS = {
    "mobo": ["cooler", "cpu", "gpu"] + RAM_SLOTS + M2_SLOTS,
    "cpu": ["cooler"],
    "case": ["psu", "gpu"] + SATA_SLOTS,
}


class Build:
    def __init__(self, slots=None):
        self.slots = dict(slots or {})

    def get(self, slot):
        pid = self.slots.get(slot)
        return PARTS_BY_ID.get(pid) if pid else None

    def has(self, slot):
        return slot in self.slots

    def ram_sticks(self):
        return [(s, self.get(s)) for s in RAM_SLOTS if self.has(s)]

    def drives(self):
        return [self.get(s) for s in M2_SLOTS + SATA_SLOTS if self.has(s)]

    def copy(self):
        return Build(self.slots)

    def to_json(self):
        return json.dumps(self.slots, sort_keys=True)

    @staticmethod
    def from_json(txt):
        return Build(json.loads(txt))


def mobo_counts(build):
    m = build.get("mobo")
    return (m["dimms"], m["m2"]) if m else (4, 2)


def visible_slots(build):
    vis = ["case", "mobo"]
    if build.has("mobo"):
        nd, nm = mobo_counts(build)
        vis += ["cpu"] + RAM_SLOTS[:nd] + M2_SLOTS[:nm] + ["gpu"]
        if build.has("cpu"):
            vis.append("cooler")
    if build.has("case"):
        vis += ["psu"] + SATA_SLOTS
    return vis


def slot_accepts(slot, part):
    c = part["cat"]
    if slot in ("case", "mobo", "cpu", "cooler", "gpu", "psu"):
        return c == slot
    if slot.startswith("ram"):
        return c == "ram"
    if slot.startswith("m2"):
        return c == "storage" and part["kind"] == "nvme"
    if slot.startswith("sata"):
        return c == "storage" and part["kind"] in ("ssd", "hdd")
    return False


def natural_slots(part):
    return [s for s in ALL_SLOTS if slot_accepts(s, part)]


def part_label(part):
    return CAT_LABEL.get(part.get("kind") if part["cat"] == "storage" else part["cat"], part["cat"])


# ------------------------------------------------------------------ compatibility rules
def _case_conflict(build, case):
    """Return a message if existing parts do not fit this case, else None."""
    mobo = build.get("mobo")
    if mobo and FORM_RANK[mobo["form"]] > max(FORM_RANK[f] for f in case["support"]):
        return (f"The {mobo['form']} motherboard is too big for this case "
                f"(supports {', '.join(case['support'])}).")
    cooler = build.get("cooler")
    if cooler:
        if cooler["kind"] == "aio":
            if cooler["rad"] > case["max_rad"]:
                return (f"The {cooler['rad']} mm radiator doesn't fit - this case supports radiators "
                        f"up to {case['max_rad']} mm.")
        elif cooler["height"] > case["max_cooler"]:
            return (f"The CPU cooler is {cooler['height']} mm tall but this case allows only "
                    f"{case['max_cooler']} mm - the side panel wouldn't close.")
    gpu = build.get("gpu")
    if gpu and gpu["length"] > case["max_gpu"]:
        return f"The graphics card ({gpu['length']} mm) is longer than this case allows ({case['max_gpu']} mm)."
    psu = build.get("psu")
    if psu and psu["form"] not in case["psu"]:
        return f"This case only takes {', '.join(case['psu'])} power supplies."
    return None


def can_install(build, slot, part):
    """Return (ok, message). The message explains WHY something doesn't fit."""
    if not slot_accepts(slot, part):
        return False, f"A {part_label(part)} doesn't go in the {SLOT_NAMES[slot]} slot."
    cur = build.get(slot)
    if cur:
        return False, (f"{SLOT_NAMES[slot]} already holds {cur['name']}. "
                       f"Remove it first (double-click it or press Delete).")
    if slot not in visible_slots(build):
        if slot in ("cpu", "gpu") or slot.startswith(("ram", "m2")):
            if build.has("mobo"):
                nd, nm = mobo_counts(build)
                if slot.startswith("ram"):
                    return False, f"This motherboard has only {nd} memory slots."
                if slot.startswith("m2"):
                    return False, f"This motherboard has only {nm} M.2 slot(s)."
            return False, "Install the motherboard first - every component plugs into it."
        if slot == "cooler":
            return False, "Install the CPU first - the cooler sits on top of it."
        if slot in ("psu",) or slot.startswith("sata"):
            return False, "Choose a case first - the power supply and drives mount inside it."
    case, mobo, cpu = build.get("case"), build.get("mobo"), build.get("cpu")
    c = part["cat"]
    if c == "case":
        msg = _case_conflict(build, part)
        if msg:
            return False, msg
    elif c == "mobo":
        if case and FORM_RANK[part["form"]] > max(FORM_RANK[f] for f in case["support"]):
            return False, (f"A {part['form']} board won't fit: this case supports "
                           f"{', '.join(case['support'])} boards.")
    elif c == "cpu":
        if part["socket"] != mobo["socket"]:
            return False, (f"Socket mismatch: this CPU uses {part['socket']} but the motherboard has "
                           f"an {mobo['socket']} socket. The pins/contacts are different, so it cannot "
                           f"be installed.")
    elif c == "ram":
        if part["type"] != mobo["ram"]:
            return False, (f"{part['type']} won't fit: this motherboard uses {mobo['ram']} slots. "
                           f"The notch sits in a different position so the stick can't be inserted.")
    elif c == "cooler":
        if cpu["socket"] not in part["sockets"]:
            return False, f"This cooler's mounting kit doesn't support the {cpu['socket']} socket."
        if case:
            if part["kind"] == "aio":
                if part["rad"] > case["max_rad"]:
                    return False, (f"Case supports radiators up to {case['max_rad']} mm; "
                                   f"this one is {part['rad']} mm.")
            elif part["height"] > case["max_cooler"]:
                return False, (f"Too tall: this cooler is {part['height']} mm but the case allows "
                               f"{case['max_cooler']} mm.")
    elif c == "gpu":
        if not case:
            return False, ("Choose the case first so the app can check the graphics card fits - "
                           "a GPU is installed after the board is in the case.")
        if part["length"] > case["max_gpu"]:
            return False, (f"Too long: this card is {part['length']} mm but the case allows "
                           f"{case['max_gpu']} mm.")
    elif c == "psu":
        if part["form"] not in case["psu"]:
            return False, f"This case only takes {', '.join(case['psu'])} power supplies."
    return True, "OK"


def install(build, slot, part):
    ok, msg = can_install(build, slot, part)
    if ok:
        build.slots[slot] = part["id"]
    return ok, msg


def remove(build, slot):
    """Remove a slot and everything that depends on it. Returns list of removed part names."""
    removed = []
    for s in [slot] + DEPENDENTS.get(slot, []):
        if build.has(s):
            removed.append(build.get(s)["name"])
            del build.slots[s]
    return removed


# ------------------------------------------------------------------------- analysis
def power_estimate(build):
    cpu, gpu = build.get("cpu"), build.get("gpu")
    w = 0
    if cpu:
        w += cpu["heat"]
    if gpu:
        w += gpu["tdp"]
    if build.has("mobo"):
        w += 35
    w += 4 * len(build.ram_sticks())
    w += 6 * len(build.drives())
    if build.has("cooler"):
        w += 15
    return w


def recommended_psu(watts):
    return int(math.ceil(watts * 1.4 / 50.0) * 50) if watts else 0


def total_cost(build):
    return sum(build.get(s)["price"] for s in build.slots if build.get(s))


def ram_summary(build):
    sticks = build.ram_sticks()
    if not sticks:
        return "No memory"
    gb = sum(p["gb"] for _, p in sticks)
    return f"{gb} GB {sticks[0][1]['type']}"


def channel_state(build):
    """Return 'none' | 'single' | 'dual' | 'misplaced'."""
    mobo = build.get("mobo")
    sticks = [s for s, _ in build.ram_sticks()]
    n = len(sticks)
    if n == 0:
        return "none"
    if n == 1:
        return "single"
    if mobo and mobo["dimms"] == 2:
        return "dual"
    chan_a = {"ram1", "ram2"}
    in_a = len([s for s in sticks if s in chan_a])
    in_b = n - in_a
    if in_a and in_b:
        return "dual"
    return "misplaced"


def dual_channel_slots(build):
    mobo = build.get("mobo")
    if mobo and mobo["dimms"] == 2:
        return ["ram1", "ram2"]
    return ["ram2", "ram4"]


def analyze(build):
    """Return list of (level, text); level in ok / warn / err / info."""
    out = []
    case, mobo, cpu = build.get("case"), build.get("mobo"), build.get("cpu")
    cooler, gpu, psu = build.get("cooler"), build.get("gpu"), build.get("psu")
    if not build.slots:
        return [("info", "Nothing installed yet. Pick a motherboard to begin.")]
    if mobo and case:
        out.append(("ok", f"{mobo['form']} board fits the {case['short']}."))
    if mobo and cpu:
        out.append(("ok", f"CPU socket matches ({cpu['socket']})."))
    sticks = build.ram_sticks()
    if mobo and not sticks:
        out.append(("warn", "No RAM installed - the PC cannot start without memory."))
    elif sticks:
        st = channel_state(build)
        if st == "dual":
            out.append(("ok", f"RAM: {ram_summary(build)} running in dual-channel."))
        elif st == "single":
            out.append(("warn", "Only one RAM stick - single-channel halves memory bandwidth. "
                                "Add a matching second stick."))
        elif st == "misplaced":
            out.append(("warn", "Sticks share one channel (A1/A2). Move them to A2 & B2 for dual-channel."))
        if len({p["gb"] for _, p in sticks}) > 1 or len({p["mhz"] for _, p in sticks}) > 1:
            out.append(("warn", "Mixed RAM sizes/speeds - the kit runs at the slowest stick's speed."))
    if cpu and not cooler:
        out.append(("warn", "No CPU cooler - the CPU would overheat and shut down in seconds."))
    if cpu and cooler:
        if cooler["rating"] < cpu["heat"]:
            out.append(("warn", f"Cooler (~{cooler['rating']} W) is weaker than the CPU's heat "
                                f"(~{cpu['heat']} W) - expect throttling and noise."))
        else:
            out.append(("ok", f"Cooler (~{cooler['rating']} W) can handle the CPU (~{cpu['heat']} W)."))
    if cpu and not gpu:
        if cpu["igpu"]:
            out.append(("info", "No graphics card: using the CPU's integrated graphics."))
        else:
            out.append(("err", f"{cpu['short']} has no integrated graphics - add a graphics card "
                               f"or you'll have no picture."))
    if gpu:
        out.append(("ok", f"Graphics card fits ({gpu['length']} mm)."))
    if psu:
        est = power_estimate(build)
        load = est / psu["watts"] * 100.0
        if load > 100:
            out.append(("err", f"PSU overloaded: ~{est} W needed vs {psu['watts']} W available."))
        elif load > 85:
            out.append(("warn", f"PSU load is high (~{load:.0f}%). Choose a larger unit for headroom."))
        else:
            out.append(("ok", f"PSU {psu['watts']} W is fine (~{load:.0f}% load)."))
        if gpu and psu["watts"] < gpu["psu_rec"]:
            out.append(("warn", f"The GPU maker suggests at least {gpu['psu_rec']} W."))
    elif case and mobo:
        out.append(("warn", "No power supply yet."))
    if mobo and not build.drives():
        out.append(("warn", "No storage - there is nowhere to install an operating system."))
    return out


def boot_problems(build):
    """Fatal problems that stop the PC from starting: list of (title, explanation)."""
    p = []
    if not build.has("mobo"):
        p.append(("No motherboard", "Nothing to connect the parts together."))
    if not build.has("psu"):
        p.append(("No power supply", "Nothing happens when you press the power button - no power."))
    if build.has("mobo") and not build.has("cpu"):
        p.append(("No CPU", "The board powers up but there is nothing to run the startup code."))
    if build.has("mobo") and not build.ram_sticks():
        p.append(("No RAM", "The board shows a DRAM error LED and beeps - it can't start without memory."))
    if build.has("cpu") and not build.has("cooler"):
        p.append(("No CPU cooler", "The CPU hits its thermal limit within seconds and shuts down."))
    cpu = build.get("cpu")
    if cpu and not build.has("gpu") and not cpu["igpu"]:
        p.append(("No display output", "This CPU has no integrated graphics and no graphics card is "
                                       "installed, so the monitor shows nothing."))
    return p


def build_profile(build):
    cpu, gpu = build.get("cpu"), build.get("gpu")
    if not cpu:
        return "-"
    tiers = {0: "Everyday use: browsing, office work, video streaming",
             1: "1080p gaming (medium-high settings)",
             2: "1080p high-refresh and 1440p gaming",
             3: "1440p ultra and entry 4K gaming",
             4: "4K gaming, 3D rendering and AI work"}
    s = tiers[gpu["tier"] if gpu else 0]
    if cpu["cores"] >= 16:
        s += "; heavy content creation"
    return s


# ---------------------------------------------------------------------------- geometry
def mobo_layout(mx, my, form, dimms=None, m2n=None):
    """Positions of every feature on a motherboard whose top-left corner is (mx, my)."""
    mw, mh = FORM_MM[form][0] * S, FORM_MM[form][1] * S
    k = 1.0 if mw >= 350 else 0.8
    cxp, cyp = mx + 0.36 * mw, my + 0.19 * mh
    nd = dimms or (4 if form != "ITX" else 2)
    nm = m2n or (2 if form != "ITX" else 1)
    dw, gap = 14 * k, 8 * k
    rx0 = mx + 0.62 * mw
    L = dict(form=form, k=k, rect=(mx, my, mx + mw, my + mh), mw=mw, mh=mh, cpu_c=(cxp, cyp))
    L["cpu"] = (cxp - 31 * k, cyp - 31 * k, cxp + 31 * k, cyp + 31 * k)
    L["cooler"] = (cxp - 52 * k, cyp - 52 * k, cxp + 52 * k, cyp + 52 * k)
    L["dimms"] = [(rx0 + i * (dw + gap), my + 0.05 * mh, rx0 + i * (dw + gap) + dw, my + 0.45 * mh)
                  for i in range(nd)]
    m2y = [my + 0.36 * mh, my + 0.82 * mh]
    L["m2"] = [(mx + 0.10 * mw, y, mx + 0.10 * mw + 116 * k, y + 24 * k) for y in m2y[:nm]]
    L["gpu_y"] = my + 0.52 * mh
    L["gpu_x"] = mx + 6
    L["chipset"] = (mx + 0.62 * mw, my + 0.80 * mh, mx + 0.62 * mw + 52 * k, my + 0.80 * mh + 52 * k)
    L["sata_ports"] = (mx + mw - 30, my + 0.70 * mh, mx + mw - 12, my + 0.70 * mh + 60 * k)
    L["atx24"] = (mx + mw - 18, my + 0.30 * mh, mx + mw - 4, my + 0.30 * mh + 78 * k)
    L["eps"] = (mx + 0.16 * mw, my + 0.015 * mh, mx + 0.16 * mw + 46 * k, my + 0.015 * mh + 14 * k)
    L["io"] = (mx - 16, my + 0.04 * mh, mx + 2, my + 0.30 * mh)
    L["vrm"] = (mx + 14, cyp - 56 * k, cxp - 38 * k, cyp + 56 * k)
    top = (mx + 0.10 * mw, my + 0.07 * mh, cxp + 48 * k, cyp - 40 * k)
    L["vrm_top"] = top if top[3] - top[1] > 8 else None
    L["holes"] = [(mx + 10, my + 10), (mx + mw - 10, my + 10), (mx + 10, my + mh - 10),
                  (mx + mw - 10, my + mh - 10), (mx + 0.36 * mw, my + mh - 10)]
    return L


def gpu_rect(L, part=None):
    length = (part["length"] if part else 280) * S
    th = 20 * (part["slots"] if part else 2.5) * S
    return (L["gpu_x"], L["gpu_y"], L["gpu_x"] + length, L["gpu_y"] + th)


def geometry(build, armed=None):
    """Rectangles for every slot given the current build (and the part being dragged, if any)."""
    case = build.get("case")
    cw, ch = case["px"] if case else DEFAULT_CASE
    if armed and armed["cat"] == "case":
        cw, ch = armed["px"]
    mobo = build.get("mobo")
    if mobo:
        form = mobo["form"]
    elif armed and armed["cat"] == "mobo":
        form = armed["form"]
    elif case:
        form = max(case["support"], key=lambda f: FORM_RANK[f])
    else:
        form = "ATX"
    mx, my = CX + 90, CY + 40
    L = mobo_layout(mx, my, form, mobo["dimms"] if mobo else None, mobo["m2"] if mobo else None)
    rects = {"case": (CX, CY, CX + cw, CY + ch), "mobo": L["rect"], "cpu": L["cpu"], "cooler": L["cooler"]}
    for i, r in enumerate(L["dimms"]):
        rects[RAM_SLOTS[i]] = r
    for i, r in enumerate(L["m2"]):
        rects[M2_SLOTS[i]] = r
    gp = build.get("gpu") or (armed if armed and armed["cat"] == "gpu" else None)
    rects["gpu"] = gpu_rect(L, gp)
    rects["psu"] = (CX + 30, CY + ch - 98, CX + 300, CY + ch - 18)
    rects["sata1"] = (CX + 330, CY + ch - 98, CX + 480, CY + ch - 58)
    rects["sata2"] = (CX + 330, CY + ch - 52, CX + 480, CY + ch - 12)
    return dict(rects=rects, L=L, case_wh=(cw, ch), case_rect=rects["case"])


def slot_at(build, G, x, y, only=None):
    vis = visible_slots(build)
    for s in HIT_ORDER:
        if s not in vis or (only is not None and s not in only):
            continue
        r = G["rects"][s]
        if r[0] <= x <= r[2] and r[1] <= y <= r[3]:
            return s
    return None
