"""RigLab data: parts catalogue, learning content, quiz bank and guided-assembly text.

Prices are rough USD street prices for comparison only. Specs are simplified for learning.
"""

CATEGORIES = [
    ("case", "Case"), ("mobo", "Motherboard"), ("cpu", "CPU / Processor"),
    ("cooler", "CPU Cooler"), ("ram", "Memory (RAM)"), ("gpu", "Graphics Card"),
    ("storage", "Storage"), ("psu", "Power Supply"),
]
CAT_LABEL = dict(CATEGORIES)
CAT_LABEL.update({"nvme": "NVMe M.2 SSD", "ssd": "SATA SSD", "hdd": "Hard Drive"})

SLOT_NAMES = {
    "case": "Case", "mobo": "Motherboard", "cpu": "CPU socket", "cooler": "CPU cooler",
    "ram1": "DIMM A1", "ram2": "DIMM A2", "ram3": "DIMM B1", "ram4": "DIMM B2",
    "gpu": "PCIe x16 (GPU)", "m2_1": "M.2 slot 1", "m2_2": "M.2 slot 2",
    "psu": "Power supply bay", "sata1": "Drive bay 1", "sata2": "Drive bay 2",
}

# ----------------------------------------------------------------------------- CASES
PARTS = [
    dict(id="case_itx", cat="case", name="Compact Mini-ITX Case", short="ITX Case", brand="Generic",
         support=["ITX"], max_gpu=300, max_cooler=130, max_rad=240, psu=["SFX"], px=(520, 470),
         fans=2, price=90,
         desc="A tiny cube-style case for small-form-factor builds. Space is tight, so you must "
              "choose a short cooler, a short graphics card and a compact SFX power supply."),
    dict(id="case_matx", cat="case", name="Budget mATX Mini-Tower", short="mATX Case", brand="Generic",
         support=["mATX", "ITX"], max_gpu=320, max_cooler=160, max_rad=240, psu=["ATX", "SFX"],
         px=(700, 560), fans=2, price=60,
         desc="A small, affordable tower for Micro-ATX and Mini-ITX boards. Good for home and "
              "office PCs and modest gaming machines."),
    dict(id="case_atx_budget", cat="case", name="ATX Mid-Tower (Budget)", short="ATX Case", brand="Generic",
         support=["ATX", "mATX", "ITX"], max_gpu=330, max_cooler=160, max_rad=240, psu=["ATX", "SFX"],
         px=(780, 620), fans=2, price=70,
         desc="The classic mid-tower. Takes every common board size and has room for most "
              "graphics cards and tower coolers."),
    dict(id="case_atx_air", cat="case", name="ATX Mid-Tower (High Airflow)", short="Airflow Case", brand="Generic",
         support=["ATX", "mATX", "ITX"], max_gpu=400, max_cooler=170, max_rad=360, psu=["ATX", "SFX"],
         px=(780, 620), fans=3, price=130,
         desc="A mesh-front case with three pre-installed fans. Fits very large GPUs and up to "
              "360 mm liquid-cooler radiators - ideal for hot, high-end parts."),

    # --------------------------------------------------------------------- MOTHERBOARDS
    dict(id="mobo_b650", cat="mobo", name="B650 ATX Motherboard", short="B650 ATX", brand="Generic",
         socket="AM5", chipset="B650", form="ATX", ram="DDR5", dimms=4, m2=2, price=190,
         desc="A mainstream AMD AM5 board with four DDR5 slots and two M.2 slots. A great base "
              "for modern Ryzen 7000/8000/9000 CPUs."),
    dict(id="mobo_b650i", cat="mobo", name="B650I Mini-ITX Motherboard", short="B650I ITX", brand="Generic",
         socket="AM5", chipset="B650", form="ITX", ram="DDR5", dimms=2, m2=1, price=210,
         desc="A very small AM5 board with only two DIMM slots and one M.2 slot - perfect for "
              "compact builds."),
    dict(id="mobo_b550m", cat="mobo", name="B550 mATX Motherboard", short="B550 mATX", brand="Generic",
         socket="AM4", chipset="B550", form="mATX", ram="DDR4", dimms=4, m2=2, price=95,
         desc="A budget-friendly AM4 board that uses cheaper DDR4 memory. Pairs with Ryzen 5000 "
              "CPUs."),
    dict(id="mobo_z790", cat="mobo", name="Z790 ATX DDR5 Motherboard", short="Z790 ATX", brand="Generic",
         socket="LGA1700", chipset="Z790", form="ATX", ram="DDR5", dimms=4, m2=2, price=260,
         desc="A high-end Intel LGA1700 board with a strong power-delivery (VRM) design that "
              "allows overclocking of unlocked 'K' processors."),
    dict(id="mobo_b760m", cat="mobo", name="B760M mATX DDR4 Motherboard", short="B760M mATX", brand="Generic",
         socket="LGA1700", chipset="B760", form="mATX", ram="DDR4", dimms=4, m2=2, price=120,
         desc="A mid-range Intel board that keeps costs down by using DDR4 memory."),
    dict(id="mobo_h610m", cat="mobo", name="H610M mATX DDR4 Motherboard", short="H610M mATX", brand="Generic",
         socket="LGA1700", chipset="H610", form="mATX", ram="DDR4", dimms=2, m2=1, price=75,
         desc="An entry-level Intel board with two DIMM slots - enough for home and office PCs."),

    # -------------------------------------------------------------------------- CPUs
    dict(id="cpu_r5_5600", cat="cpu", name="Ryzen 5 5600", short="R5 5600", brand="AMD",
         socket="AM4", cores=6, threads=12, boost=4.4, tdp=65, heat=76, igpu=False,
         ram=["DDR4"], price=130,
         desc="A very popular value CPU. Six fast cores are plenty for gaming. It has no built-in "
              "graphics, so it needs a graphics card."),
    dict(id="cpu_r5_7600", cat="cpu", name="Ryzen 5 7600", short="R5 7600", brand="AMD",
         socket="AM5", cores=6, threads=12, boost=5.1, tdp=65, heat=88, igpu=True,
         ram=["DDR5"], price=200,
         desc="A modern 6-core AM5 CPU with a small built-in GPU for basic display output."),
    dict(id="cpu_r7_7800x3d", cat="cpu", name="Ryzen 7 7800X3D", short="R7 7800X3D", brand="AMD",
         socket="AM5", cores=8, threads=16, boost=5.0, tdp=120, heat=120, igpu=True,
         ram=["DDR5"], price=380,
         desc="A gaming-focused 8-core chip with extra 3D V-Cache memory stacked on top, which "
              "boosts frame rates in many games."),
    dict(id="cpu_i3_12100", cat="cpu", name="Core i3-12100", short="i3-12100", brand="Intel",
         socket="LGA1700", cores=4, threads=8, boost=4.3, tdp=60, heat=89, igpu=True,
         ram=["DDR4", "DDR5"], price=110,
         desc="A budget 4-core CPU with integrated graphics - great for school, office and "
              "everyday PCs without a graphics card."),
    dict(id="cpu_i5_12400f", cat="cpu", name="Core i5-12400F", short="i5-12400F", brand="Intel",
         socket="LGA1700", cores=6, threads=12, boost=4.4, tdp=65, heat=117, igpu=False,
         ram=["DDR4", "DDR5"], price=150,
         desc="The 'F' means no integrated graphics. A 6-core CPU that is a classic budget "
              "gaming choice; works with DDR4 or DDR5 depending on the board."),
    dict(id="cpu_i7_14700k", cat="cpu", name="Core i7-14700K", short="i7-14700K", brand="Intel",
         socket="LGA1700", cores=20, threads=28, boost=5.6, tdp=125, heat=253, igpu=True,
         ram=["DDR4", "DDR5"], price=400,
         desc="A 20-core powerhouse for video editing, 3D work and streaming. It can draw over "
              "250 W under load, so it needs strong cooling and a good power supply."),

    # ----------------------------------------------------------------------- COOLERS
    dict(id="cool_stock", cat="cooler", name="Basic Boxed Cooler", short="Boxed", brand="Generic",
         kind="stock", rating=90, height=60, sockets=["AM4", "AM5", "LGA1700"], price=0,
         desc="The small cooler bundled with some CPUs. Fine for low-power chips, loud and "
              "limited for hot ones."),
    dict(id="cool_tower", cat="cooler", name="Single-Tower Air Cooler", short="Tower", brand="Generic",
         kind="tower", rating=180, height=155, sockets=["AM4", "AM5", "LGA1700"], price=40,
         desc="Heat-pipes carry heat into a stack of aluminium fins cooled by a 120 mm fan. "
              "Quiet, reliable, and the best value cooling."),
    dict(id="cool_dual", cat="cooler", name="Dual-Tower Air Cooler", short="Dual Tower", brand="Generic",
         kind="dual", rating=250, height=165, sockets=["AM4", "AM5", "LGA1700"], price=90,
         desc="Two fin stacks and two fans give near-liquid-cooling performance without a pump. "
              "Very tall - check your case clearance!"),
    dict(id="cool_aio240", cat="cooler", name="240 mm AIO Liquid Cooler", short="240 AIO", brand="Generic",
         kind="aio", rating=280, rad=240, sockets=["AM4", "AM5", "LGA1700"], price=110,
         desc="A pump block on the CPU circulates coolant to a 240 mm radiator mounted at the "
              "top or front of the case."),
    dict(id="cool_aio360", cat="cooler", name="360 mm AIO Liquid Cooler", short="360 AIO", brand="Generic",
         kind="aio", rating=350, rad=360, sockets=["AM4", "AM5", "LGA1700"], price=150,
         desc="A large radiator with three fans for very hot CPUs. Needs a case that supports "
              "360 mm radiators."),

    # ---------------------------------------------------------------------------- RAM
    dict(id="ram_d4_8", cat="ram", name="DDR4 8GB 3200 MHz Stick", short="8GB D4", brand="Generic",
         type="DDR4", gb=8, mhz=3200, price=22,
         desc="One 8 GB DDR4 module. Buy two for dual-channel."),
    dict(id="ram_d4_16", cat="ram", name="DDR4 16GB 3600 MHz Stick", short="16GB D4", brand="Generic",
         type="DDR4", gb=16, mhz=3600, price=40,
         desc="One 16 GB DDR4 module - two of these give a comfortable 32 GB."),
    dict(id="ram_d5_16", cat="ram", name="DDR5 16GB 5600 MHz Stick", short="16GB D5", brand="Generic",
         type="DDR5", gb=16, mhz=5600, price=45,
         desc="One 16 GB DDR5 module. DDR5 is faster than DDR4 but uses a different notch, so "
              "they are not interchangeable."),
    dict(id="ram_d5_32", cat="ram", name="DDR5 32GB 6000 MHz Stick", short="32GB D5", brand="Generic",
         type="DDR5", gb=32, mhz=6000, price=85,
         desc="One 32 GB DDR5 module - two give 64 GB for editing and heavy multitasking."),

    # ---------------------------------------------------------------------------- GPUs
    dict(id="gpu_entry", cat="gpu", name="Entry Graphics Card 8GB", short="GPU 8GB", brand="Generic",
         vram=8, length=240, tdp=115, slots=2, tier=1, psu_rec=450, accent="#3ddc97", price=300,
         desc="A compact, efficient card for 1080p gaming. Short enough for small cases."),
    dict(id="gpu_mid", cat="gpu", name="Mid-Range Graphics Card 12GB", short="GPU 12GB", brand="Generic",
         vram=12, length=270, tdp=200, slots=2, tier=2, psu_rec=550, accent="#4cc9f0", price=500,
         desc="A strong card for high-refresh 1080p and 1440p gaming."),
    dict(id="gpu_high", cat="gpu", name="High-End Graphics Card 16GB", short="GPU 16GB", brand="Generic",
         vram=16, length=305, tdp=285, slots=3, tier=3, psu_rec=750, accent="#ffb347", price=800,
         desc="A big triple-fan card for 1440p ultra and entry-level 4K gaming."),
    dict(id="gpu_enth", cat="gpu", name="Enthusiast Graphics Card 24GB", short="GPU 24GB", brand="Generic",
         vram=24, length=336, tdp=450, slots=4, tier=4, psu_rec=850, accent="#ff5d8f", price=1600,
         desc="A huge, power-hungry card for 4K gaming, 3D rendering and AI work."),

    # ------------------------------------------------------------------------ STORAGE
    dict(id="sto_nvme_500", cat="storage", name="NVMe M.2 SSD 500GB", short="NVMe 500GB", brand="Generic",
         kind="nvme", size="500 GB", speed="~3,500 MB/s (PCIe Gen3)", price=40,
         desc="A gum-stick-sized drive that plugs straight into the motherboard. Much faster "
              "than SATA drives."),
    dict(id="sto_nvme_1t", cat="storage", name="NVMe M.2 SSD 1TB (Gen4)", short="NVMe 1TB", brand="Generic",
         kind="nvme", size="1 TB", speed="~7,000 MB/s (PCIe Gen4)", price=75,
         desc="A fast Gen4 NVMe drive - ideal as the main drive for Windows, games and projects."),
    dict(id="sto_ssd_1t", cat="storage", name="SATA SSD 1TB (2.5\")", short="SATA SSD 1TB", brand="Generic",
         kind="ssd", size="1 TB", speed="~550 MB/s (SATA III)", price=60,
         desc="A 2.5-inch solid-state drive that uses a SATA data cable and SATA power."),
    dict(id="sto_hdd_2t", cat="storage", name="Hard Drive 2TB (3.5\")", short="HDD 2TB", brand="Generic",
         kind="hdd", size="2 TB", speed="~150 MB/s (spinning platters)", price=55,
         desc="A mechanical drive: slow but cheap per terabyte - good for bulk storage and backups."),

    # ---------------------------------------------------------------------------- PSUs
    dict(id="psu_450", cat="psu", name="450W ATX 80+ Bronze", short="450W", brand="Generic",
         watts=450, eff="80+ Bronze", form="ATX", price=45,
         desc="Enough for a simple office PC without a graphics card."),
    dict(id="psu_650", cat="psu", name="650W ATX 80+ Gold", short="650W", brand="Generic",
         watts=650, eff="80+ Gold", form="ATX", price=80,
         desc="A well-balanced choice for mid-range gaming PCs."),
    dict(id="psu_850", cat="psu", name="850W ATX 80+ Gold", short="850W", brand="Generic",
         watts=850, eff="80+ Gold", form="ATX", price=130,
         desc="Plenty of headroom for powerful CPUs and high-end graphics cards."),
    dict(id="psu_1000", cat="psu", name="1000W ATX 80+ Platinum", short="1000W", brand="Generic",
         watts=1000, eff="80+ Platinum", form="ATX", price=200,
         desc="A top-tier unit for enthusiast and workstation builds."),
    dict(id="psu_sfx650", cat="psu", name="650W SFX 80+ Gold", short="650W SFX", brand="Generic",
         watts=650, eff="80+ Gold", form="SFX", price=120,
         desc="A small SFX-format power supply for compact cases. Costs more per watt."),
]

PARTS_BY_ID = {p["id"]: p for p in PARTS}


def spec_lines(p):
    """Return a list of (label, value) pairs describing a part."""
    c = p["cat"]
    L = []
    if c == "case":
        L = [("Supports boards", ", ".join(p["support"])), ("Max GPU length", f"{p['max_gpu']} mm"),
             ("Max cooler height", f"{p['max_cooler']} mm"), ("Max radiator", f"{p['max_rad']} mm"),
             ("PSU format", ", ".join(p["psu"])), ("Included fans", str(p["fans"]))]
    elif c == "mobo":
        L = [("CPU socket", p["socket"]), ("Chipset", p["chipset"]), ("Form factor", p["form"]),
             ("Memory", f"{p['ram']} x{p['dimms']} slots"), ("M.2 slots", str(p["m2"]))]
    elif c == "cpu":
        L = [("Socket", p["socket"]), ("Cores / threads", f"{p['cores']} / {p['threads']}"),
             ("Boost clock", f"{p['boost']} GHz"), ("Rated TDP", f"{p['tdp']} W"),
             ("Max heat to cool", f"~{p['heat']} W"),
             ("Integrated graphics", "Yes" if p["igpu"] else "No"),
             ("Memory support", "/".join(p["ram"]))]
    elif c == "cooler":
        if p["kind"] == "aio":
            L = [("Type", "All-in-one liquid"), ("Radiator", f"{p['rad']} mm")]
        else:
            L = [("Type", "Air cooler"), ("Height", f"{p['height']} mm")]
        L += [("Cooling rating", f"~{p['rating']} W"), ("Sockets", ", ".join(p["sockets"]))]
    elif c == "ram":
        L = [("Type", p["type"]), ("Capacity", f"{p['gb']} GB"), ("Speed", f"{p['mhz']} MHz")]
    elif c == "gpu":
        L = [("Video memory", f"{p['vram']} GB"), ("Length", f"{p['length']} mm"),
             ("Slot width", f"{p['slots']} slots"), ("Board power", f"{p['tdp']} W"),
             ("Suggested PSU", f"{p['psu_rec']} W+")]
    elif c == "storage":
        L = [("Type", CAT_LABEL[p["kind"]]), ("Capacity", p["size"]), ("Speed", p["speed"])]
    elif c == "psu":
        L = [("Output", f"{p['watts']} W"), ("Efficiency", p["eff"]), ("Format", p["form"])]
    if p.get("price") is not None:
        L.append(("Approx. price", f"${p['price']}" if p["price"] else "Bundled with CPU"))
    return L


INSTALL_TIPS = {
    "case": "Remove both side panels, check the standoffs match your board size, and keep the "
            "bag of screws handy. Install the loose I/O shield before the motherboard.",
    "mobo": "Build the core (CPU, RAM, M.2, cooler) on the board while it sits on its box or an "
            "anti-static mat, then screw it into the case on matching standoffs.",
    "cpu": "Lift the socket lever, match the small gold triangle on the CPU with the triangle on "
           "the socket, lower it gently, then close the lever. Never force it.",
    "cooler": "Peel the plastic film off the cooler base, add a pea-sized dot of thermal paste if "
              "none is pre-applied, tighten screws in an X pattern and plug into CPU_FAN.",
    "ram": "Open the DIMM clips, align the notch, and press firmly at both ends until the clips "
           "snap. With two sticks, use slots A2 and B2 (2nd and 4th from the CPU).",
    "gpu": "Remove the rear slot covers, open the PCIe latch, push the card straight into the "
           "top x16 slot until it clicks, screw the bracket down and plug in the PCIe power cables.",
    "storage": "NVMe: insert the stick at an angle into the M.2 slot and secure with the small "
               "screw. SATA: mount in a drive bay, then connect a SATA data and a SATA power cable.",
    "psu": "Slide it into the bottom shroud with its fan facing the vent, fix with four screws, "
           "and connect the 24-pin, CPU 8-pin, PCIe and SATA power cables.",
}

# --------------------------------------------------------------------- QUICK-START BUILDS
QUICK_BUILDS = [
    ("Budget gaming (AM4)", {
        "case": "case_atx_budget", "mobo": "mobo_b550m", "cpu": "cpu_r5_5600", "cooler": "cool_tower",
        "ram2": "ram_d4_16", "ram4": "ram_d4_16", "gpu": "gpu_mid", "m2_1": "sto_nvme_500",
        "psu": "psu_650"}),
    ("Home & office (no GPU)", {
        "case": "case_matx", "mobo": "mobo_h610m", "cpu": "cpu_i3_12100", "cooler": "cool_stock",
        "ram1": "ram_d4_8", "ram2": "ram_d4_8", "m2_1": "sto_nvme_500", "sata1": "sto_hdd_2t",
        "psu": "psu_450"}),
    ("High-end gaming (AM5)", {
        "case": "case_atx_air", "mobo": "mobo_b650", "cpu": "cpu_r7_7800x3d", "cooler": "cool_aio240",
        "ram2": "ram_d5_16", "ram4": "ram_d5_16", "gpu": "gpu_high", "m2_1": "sto_nvme_1t",
        "m2_2": "sto_nvme_500", "psu": "psu_850"}),
    ("Compact Mini-ITX", {
        "case": "case_itx", "mobo": "mobo_b650i", "cpu": "cpu_r5_7600", "cooler": "cool_stock",
        "ram1": "ram_d5_16", "ram2": "ram_d5_16", "gpu": "gpu_entry", "m2_1": "sto_nvme_500",
        "psu": "psu_sfx650"}),
    ("Creator workstation", {
        "case": "case_atx_air", "mobo": "mobo_z790", "cpu": "cpu_i7_14700k", "cooler": "cool_aio360",
        "ram2": "ram_d5_32", "ram4": "ram_d5_32", "gpu": "gpu_enth", "m2_1": "sto_nvme_1t",
        "m2_2": "sto_nvme_1t", "sata1": "sto_hdd_2t", "psu": "psu_1000"}),
]

# -------------------------------------------------------------------- GUIDED ASSEMBLY TEXT
GUIDE_STEPS = [
    dict(key="prep", title="Prepare your workspace",
         text="Clear a flat, well-lit table. Touch bare metal on the case (or wear an anti-static "
              "wrist strap) to discharge static electricity. Keep a Phillips #2 screwdriver, zip "
              "ties and thermal paste nearby, and leave parts in their anti-static bags until needed.",
         tip="Tip: read the motherboard manual - it shows exactly where each header is."),
    dict(key="mobo", title="Place the motherboard on the mat",
         text="The motherboard is the foundation that everything plugs into. Experienced builders "
              "assemble the 'core' (CPU, RAM, M.2, cooler) on the board OUTSIDE the case, where "
              "there is lots of room. Pick a motherboard in the library, then click the "
              "highlighted board area.",
         tip="Tip: the socket (AM4/AM5/LGA1700) decides which CPUs fit."),
    dict(key="cpu", title="Install the CPU",
         text="Lift the socket lever, align the small gold triangle on the CPU with the triangle "
              "on the socket, and lower the chip straight down - it should drop in with no force. "
              "Close the retention lever. Never touch the pins or contacts.",
         tip="Tip: a CPU only fits a matching socket - the app will explain mismatches."),
    dict(key="ram", title="Install the RAM (dual channel)",
         text="Open the clips at the ends of the DIMM slots, match the notch in the stick to the "
              "slot and press down on both ends until the clips click. With two sticks use "
              "slots A2 and B2 (the 2nd and 4th slot from the CPU) so they run in dual-channel mode.",
         tip="Tip: DDR4 and DDR5 are NOT interchangeable. Highlighted slots show the best positions."),
    dict(key="m2", title="Mount the M.2 NVMe SSD",
         text="Remove the slot's heatsink cover if there is one, insert the SSD at about a 30 degree "
              "angle, press it flat and fasten the small screw. This is the fastest storage "
              "you can add and needs no cables.",
         tip="Tip: skip this step if you prefer SATA drives (they come later).", optional=True),
    dict(key="cooler", title="Mount the CPU cooler",
         text="Peel the plastic film off the cooler base, add a pea-sized dot of thermal paste (if "
              "not pre-applied), lower the cooler straight on and tighten the screws in an X "
              "pattern. Plug the fan into the CPU_FAN header. For an AIO, the radiator goes in "
              "the case top/front later.",
         tip="Tip: a CPU without a cooler overheats and shuts down within seconds."),
    dict(key="case", title="Install the board in the case",
         text="Choose a case that supports your board size, cooler height and GPU length. Fit the "
              "I/O shield, check the standoffs, then lower the board in and fasten it with screws. "
              "Selecting a case in the app places your finished core inside it.",
         tip="Tip: the case decides the maximum GPU length and cooler height."),
    dict(key="psu", title="Install the power supply",
         text="Slide the PSU into the bottom bay with its fan facing the ventilated side and "
              "fasten it with four screws. Pick a wattage above your estimated load - the right "
              "panel shows an estimate that updates as you build.",
         tip="Tip: aim for 40-80% PSU load for efficiency and headroom."),
    dict(key="gpu", title="Install the graphics card",
         text="Remove the rear slot covers, open the latch on the top PCIe x16 slot, push the "
              "card straight in until it clicks, screw the bracket down and plug in the PCIe "
              "power cables. If your CPU has integrated graphics you can skip this.",
         tip="Tip: check the card length against the case limit.", optional=True),
    dict(key="sata", title="Add SATA drives (optional)",
         text="2.5-inch SSDs and 3.5-inch hard drives mount in the drive bays and need two "
              "cables each: a SATA data cable to the motherboard and a SATA power cable from "
              "the PSU.",
         tip="Tip: handy for extra storage - not required for a first build.", optional=True),
    dict(key="cables", title="Connect the cables",
         text="Connect: 24-pin ATX power (right edge of the board), 8-pin EPS CPU power (top-left), "
              "PCIe power to the GPU, SATA power to drives, front-panel header, USB headers and "
              "fan headers. Cables are drawn automatically in the app.",
         tip="Tip: press every connector in until the latch clicks."),
    dict(key="boot", title="Power on and first boot",
         text="Double-check everything, plug the monitor into the GRAPHICS CARD (not the "
              "motherboard) and press Power On. In the BIOS (Del or F2) enable XMP/EXPO to run "
              "RAM at full speed, then install an operating system from a USB stick.",
         tip="Tip: if nothing happens, re-seat the RAM and check the 8-pin CPU power."),
]

# ------------------------------------------------------------------------- LEARN CONTENT
LEARN = {
    "overview": dict(
        title="How a PC fits together", tagline="The big picture in 60 seconds",
        preview=["mobo_b650", "cpu_r5_7600", "ram_d5_16", "gpu_mid"],
        sections=[
            ("The idea", "A computer is a team. The CPU does the thinking, the RAM is its short-term "
                         "notepad, storage is long-term memory, the GPU draws the pictures, the PSU "
                         "supplies power, the cooler removes heat, the motherboard connects "
                         "everything and the case holds it all together."),
            ("Typical build order", [
                "1. Prepare workspace and discharge static",
                "2. Put the motherboard on a mat and install CPU, RAM and M.2 SSD",
                "3. Mount the CPU cooler",
                "4. Install the board in the case",
                "5. Install the power supply",
                "6. Install the graphics card and extra drives",
                "7. Connect all power and data cables",
                "8. Power on, update BIOS, install the operating system"]),
            ("Compatibility checklist", [
                "CPU socket = motherboard socket (AM4 / AM5 / LGA1700 ...)",
                "RAM type = motherboard memory type (DDR4 or DDR5)",
                "Motherboard size fits the case (ATX / mATX / ITX)",
                "Cooler is not taller than the case allows, and supports your socket",
                "GPU is shorter than the case allows",
                "PSU wattage covers the CPU + GPU with headroom",
                "PSU size format (ATX / SFX) fits the case"]),
            ("Safety", [
                "Touch bare metal to discharge static before handling parts",
                "Never force a part - if it will not go in, re-check alignment",
                "Unplug the PSU from the wall before opening or changing parts",
                "Hold cards by the edges; never touch contacts or CPU pins"]),
        ]),
    "cpu": dict(
        title="CPU - the brain", tagline="Central Processing Unit", preview=["cpu_r5_5600", "cpu_r5_7600", "cpu_i7_14700k"],
        sections=[
            ("What it does", "The CPU runs program instructions - opening files, running apps, "
                             "calculating game physics. It is a small chip under a metal lid (the "
                             "heat-spreader)."),
            ("Key terms", [
                "Cores / threads: more cores help multitasking and creative work",
                "Clock speed (GHz): how fast each core runs; higher helps games",
                "Socket: the physical connector (AM4, AM5, LGA1700) - must match the board",
                "TDP: rated heat output; sets how strong a cooler you need",
                "Integrated graphics (iGPU): lets the PC show pictures without a graphics card",
                "'F' Intel CPUs and AMD 'non-G' AM4 chips have NO integrated graphics"]),
            ("How to choose", "Gaming: strong per-core speed (or AMD X3D cache). Creative work: "
                              "many cores. Office PC: any modern 4-6 core CPU with integrated graphics."),
            ("Common mistakes", [
                "Buying a CPU for the wrong socket",
                "Forgetting the CPU has no iGPU and having no graphics card",
                "Skipping the cooler"]),
        ]),
    "mobo": dict(
        title="Motherboard - the backbone", tagline="Connects every part together",
        preview=["mobo_b650", "mobo_b550m", "mobo_b650i"],
        sections=[
            ("What it does", "The motherboard (mainboard) is a large circuit board with the CPU socket, "
                             "memory slots, PCIe slots for graphics cards, M.2 slots for fast SSDs, "
                             "SATA ports, power connectors and the back-panel ports."),
            ("Key terms", [
                "Socket: decides the CPU family",
                "Chipset (B650, B550, B760, Z790...): decides features such as overclocking and USB count",
                "Form factor: ATX (large), mATX (medium), Mini-ITX (small)",
                "VRM: the power-delivery circuit next to the CPU (the heatsinks around the socket)",
                "BIOS/UEFI: the firmware you enter at startup to change settings",
                "PCIe x16 slot: where the graphics card plugs in"]),
            ("Connectors to know", [
                "24-pin ATX: main power from the PSU",
                "8-pin EPS (CPU): extra power for the processor",
                "CPU_FAN / AIO_PUMP: cooler headers",
                "Front-panel header: case power button, LEDs",
                "SATA ports: data cables for drives"]),
            ("Common mistakes", [
                "Choosing a board with the wrong memory type (DDR4 vs DDR5)",
                "Buying an ATX board for a mATX case",
                "Not enough M.2 slots for your plans"]),
        ]),
    "ram": dict(
        title="RAM - short-term memory", tagline="Random Access Memory",
        preview=["ram_d4_16", "ram_d5_16", "ram_d5_32"],
        sections=[
            ("What it does", "RAM holds the data and programs you are using right now. It is much "
                             "faster than storage but forgets everything when the power is off."),
            ("Key terms", [
                "DDR4 / DDR5: generations - NOT interchangeable (different notch position)",
                "Capacity: 16 GB is a good start, 32 GB is comfortable, 64 GB+ for heavy work",
                "Speed (MHz): higher is faster, but must be enabled with XMP / EXPO in BIOS",
                "Dual channel: two sticks in the correct slots double the memory bandwidth"]),
            ("Which slots?", "On a 4-slot board, two sticks go in the 2nd and 4th slot from the "
                             "CPU (A2 and B2). The app highlights them during the guided build."),
            ("Common mistakes", [
                "Using one big stick instead of two matching sticks",
                "Not pressing hard enough - both clips must snap",
                "Forgetting to enable XMP/EXPO"]),
        ]),
    "gpu": dict(
        title="GPU - the graphics engine", tagline="Graphics Processing Unit",
        preview=["gpu_entry", "gpu_high", "gpu_enth"],
        sections=[
            ("What it does", "The GPU draws images for the monitor and does massive parallel math for "
                             "games, 3D rendering, video editing and AI."),
            ("Key terms", [
                "VRAM: dedicated video memory - more allows higher texture quality and resolution",
                "Length / slots: must physically fit in the case",
                "Board power: how many watts it can draw - affects PSU choice",
                "PCIe power connectors: 8-pin or 12VHPWR cables from the PSU"]),
            ("Important", "Plug your monitor into the graphics card, NOT the motherboard video "
                          "ports, otherwise you may see no image or be using the weaker iGPU."),
            ("Common mistakes", [
                "Card too long for the case",
                "PSU too weak for the card",
                "Forgetting to plug in the PCIe power cables"]),
        ]),
    "storage": dict(
        title="Storage - long-term memory", tagline="Where your files live",
        preview=["sto_nvme_1t", "sto_ssd_1t", "sto_hdd_2t"],
        sections=[
            ("Types", [
                "NVMe M.2 SSD: tiny stick on the motherboard, fastest (3,500-7,000+ MB/s)",
                "SATA SSD: 2.5-inch drive on a cable, ~550 MB/s, great for extra storage",
                "HDD: mechanical spinning disk, slow but cheap per terabyte"]),
            ("Recommended setup", "Install the operating system and your favourite games on an NVMe "
                                  "SSD. Use a larger SATA SSD or HDD for bulk files and backups."),
            ("Common mistakes", [
                "Forgetting storage entirely - there is nowhere to install an OS",
                "Plugging in a SATA drive without a power cable",
                "Not tightening the M.2 screw"]),
        ]),
    "psu": dict(
        title="PSU - the power station", tagline="Power Supply Unit",
        preview=["psu_650", "psu_1000", "psu_sfx650"],
        sections=[
            ("What it does", "It converts wall power (AC) into the low-voltage DC power that "
                             "components use, and distributes it through cables."),
            ("Key terms", [
                "Wattage: choose at least ~1.4x your estimated load for headroom",
                "80+ rating (Bronze, Gold, Platinum): efficiency - less wasted heat and power",
                "Modular: detachable cables keep the case tidy",
                "ATX vs SFX: the physical size - small cases often need SFX"]),
            ("Why quality matters", "A bad PSU can crash the PC or even damage parts. Never "
                                    "economise too much here."),
            ("Common mistakes", [
                "PSU too small for GPU spikes",
                "Not connecting the 8-pin CPU cable",
                "Wrong PSU format for the case"]),
        ]),
    "cooler": dict(
        title="Cooling - keep it cool", tagline="Moving heat away from the CPU",
        preview=["cool_stock", "cool_tower", "cool_dual", "cool_aio240"],
        sections=[
            ("What it does", "The cooler carries heat from the CPU into metal fins (or a radiator) "
                             "and a fan blows it away. Without it a CPU overheats in seconds."),
            ("Types", [
                "Boxed cooler: small, basic, fine for low-power CPUs",
                "Tower air cooler: heat-pipes + fins, excellent value and reliability",
                "AIO liquid cooler: pump block + radiator, very strong and tidy looking"]),
            ("Check before buying", [
                "Socket support (AM4, AM5, LGA1700...)",
                "Cooler height vs the case limit",
                "Radiator size vs the case limit",
                "Cooling rating vs CPU heat output"]),
            ("Thermal paste", "A thin layer of paste fills microscopic gaps between the CPU lid and "
                              "the cooler so heat can flow. A pea-sized dot is enough."),
        ]),
    "case": dict(
        title="Case - the housing", tagline="Holds, protects and ventilates everything",
        preview=["case_itx", "case_matx", "case_atx_air"],
        sections=[
            ("What it does", "The case protects components, routes cables and provides airflow with "
                             "fans through dust filters."),
            ("Size limits", [
                "Board support: ATX, mATX or Mini-ITX",
                "Max GPU length and max cooler height",
                "Radiator support (240 / 280 / 360 mm)",
                "PSU format (ATX or SFX)"]),
            ("Airflow", "Cool air enters at the front/bottom and warm air leaves at the rear/top. "
                        "A mesh front gives the best airflow for hot components."),
        ]),
}

GLOSSARY = [
    ("AIO", "All-In-One liquid cooler: sealed pump, tubes and radiator."),
    ("BIOS / UEFI", "Firmware on the motherboard that starts the PC and stores hardware settings."),
    ("Chipset", "A support chip on the motherboard that decides features and expansion options."),
    ("Dual channel", "Using two RAM sticks in the right slots so the CPU reads memory twice as wide."),
    ("ESD", "Electrostatic discharge - a static spark that can damage electronics."),
    ("Form factor", "The standard size/shape of a board, case or PSU (ATX, mATX, ITX, SFX)."),
    ("iGPU", "Integrated GPU: graphics built into the CPU."),
    ("M.2", "A small slot/card format used by fast SSDs."),
    ("NVMe", "A fast protocol for SSDs that talks directly over PCIe lanes."),
    ("PCIe", "PCI Express: the high-speed slot/bus for graphics cards and fast SSDs."),
    ("POST", "Power-On Self-Test: the startup check the PC performs before booting."),
    ("RGB", "Programmable LED lighting on fans, RAM and coolers."),
    ("SATA", "Older cable standard for connecting SSDs and hard drives."),
    ("Socket", "The CPU's physical connector on the motherboard."),
    ("TDP", "Thermal Design Power: a rough measure of CPU heat output."),
    ("Thermal paste", "A heat-conducting compound between the CPU and cooler."),
    ("VRM", "Voltage Regulator Module: the circuit that powers the CPU."),
    ("XMP / EXPO", "BIOS profiles that run RAM at its advertised speed (Intel XMP, AMD EXPO)."),
]

# ------------------------------------------------------------------------------- QUIZ
QUIZ = [
    ("Which component is often called the 'brain' of the computer?",
     ["GPU", "CPU", "PSU", "RAM"], 1,
     "The CPU executes program instructions and coordinates the work of the rest of the PC."),
    ("What does RAM do?",
     ["Stores files permanently", "Holds data that is in active use", "Cools the CPU", "Converts AC to DC"], 1,
     "RAM is fast, temporary working memory. It is cleared when the power goes off."),
    ("Which pair is physically NOT interchangeable?",
     ["DDR4 and DDR5 RAM", "Two 8GB DDR4 sticks", "Two NVMe SSDs", "Two case fans"], 0,
     "DDR4 and DDR5 have the notch in different places and different electrical standards."),
    ("A Ryzen CPU for socket AM5 will fit on which motherboard socket?",
     ["AM4", "LGA1700", "AM5", "Any socket"], 2,
     "The CPU socket must match exactly: AM5 CPU on an AM5 board."),
    ("Where should you plug your monitor when you have a graphics card?",
     ["Motherboard video port", "Graphics card video port", "PSU", "Any USB port"], 1,
     "Use the GPU's ports - the motherboard ports use the CPU's weaker integrated graphics."),
    ("Two RAM sticks on a 4-slot board should usually go in...",
     ["Slots 1 and 2", "Slots 2 and 4 (A2 & B2)", "Slots 3 and 4", "Any slots"], 1,
     "A2 and B2 give dual-channel operation on most boards - check your manual."),
    ("What is thermal paste for?",
     ["Gluing the cooler", "Filling microscopic gaps for better heat transfer", "Cleaning the CPU", "Insulating pins"], 1,
     "It improves heat transfer between the CPU lid and the cooler base."),
    ("Which storage type is typically the fastest?",
     ["HDD", "SATA SSD", "NVMe M.2 SSD", "Floppy disk"], 2,
     "NVMe SSDs talk over PCIe and reach thousands of MB/s."),
    ("Which form factor is the smallest?",
     ["ATX", "mATX", "Mini-ITX", "E-ATX"], 2,
     "Mini-ITX boards are only 170 x 170 mm."),
    ("An 80+ Gold rating on a PSU describes its...",
     ["Maximum wattage", "Efficiency", "Cable length", "Warranty"], 1,
     "80+ ratings certify efficiency: how little energy is wasted as heat."),
    ("A CPU with an 'F' suffix (like i5-12400F) means...",
     ["Faster clocks", "No integrated graphics", "Fanless", "Fewer cores"], 1,
     "'F' models have the iGPU disabled, so a graphics card is required."),
    ("What happens if you run a CPU without a cooler?",
     ["Nothing", "It overheats and shuts down or throttles", "It runs faster", "It uses less power"], 1,
     "Modern CPUs protect themselves by throttling or shutting down within seconds."),
    ("Before touching components you should...",
     ["Walk on carpet", "Discharge static by touching bare metal", "Wear wool gloves", "Power on the PC"], 1,
     "Touching grounded bare metal (or using a wrist strap) avoids ESD damage."),
    ("Which cable provides main power to the motherboard?",
     ["SATA power", "24-pin ATX", "PCIe 8-pin", "USB"], 1,
     "The 24-pin ATX connector delivers the main rails to the motherboard."),
    ("What does the 'M.2' slot hold?",
     ["Graphics cards", "Fast SSDs and some wireless cards", "RAM", "Fans"], 1,
     "M.2 is a compact connector, mostly used for NVMe SSDs."),
]
