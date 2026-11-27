"""Starter data so the app has something to show on first run.

Figures are factory/period-published numbers, rounded. Double-check anything
you plan to present as fact.
"""

from sqlmodel import Session, select

from app.models import Generation, Trim

GENERATIONS = [
    (
        "C1",
        "Solid Axle",
        1953,
        1962,
        "The original. A fiberglass two-seater launched in 1953 with a Blue Flame inline-six, "
        "which found its footing when the small-block V8 arrived in 1955.",
    ),
    (
        "C2",
        "Sting Ray",
        1963,
        1967,
        "Introduced the Sting Ray name, independent rear suspension, and the one-year-only "
        "split-window coupe. Big-block power arrived in 1965.",
    ),
    (
        "C3",
        "Shark",
        1968,
        1982,
        "Coke-bottle styling that lasted 15 model years. Big-block muscle early on, "
        "then emissions-era power drops through the 1970s.",
    ),
    (
        "C4",
        "Clean Sheet",
        1984,
        1996,
        "There was no 1983 model year. A new chassis, a digital-era interior, and in 1990 "
        "the Lotus-designed LT5 V8 in the ZR-1.",
    ),
    (
        "C5",
        "LS1 Generation",
        1997,
        2004,
        "Hydroformed frame rails, a rear-mounted transaxle, and the all-aluminum LS1 V8. "
        "The Z06 name returned in 2001.",
    ),
    (
        "C6",
        "Everyday Supercar",
        2005,
        2013,
        "Shorter than the C5 with larger LS-family V8s, topped by the supercharged "
        "638 hp ZR1 in 2009.",
    ),
    (
        "C7",
        "Stingray Returns",
        2014,
        2019,
        "The Stingray name came back with an aluminum frame and direct-injected LT-series V8s, "
        "reaching 755 hp in the 2019 ZR1.",
    ),
    (
        "C8",
        "Mid-Engine",
        2020,
        None,
        "The first Corvette with the engine behind the driver. Dual-clutch transmission only. "
        "Variants include the Z06, the E-Ray hybrid, and the ZR1.",
    ),
]

# (generation, name, model_year, engine, hp, torque lb-ft, 0-60 s, notes)
TRIMS = [
    (
        "C1",
        "Base Six",
        1953,
        "235 cu in Blue Flame I6",
        150,
        223,
        11.0,
        "Powerglide automatic only. First model year, assembled by hand in Flint, Michigan.",
    ),
    (
        "C1",
        "Fuel Injected 283",
        1957,
        "283 cu in fuel-injected V8",
        283,
        290,
        5.7,
        "Advertised at one horsepower per cubic inch.",
    ),
    (
        "C2",
        "Sting Ray Fuel Injected",
        1963,
        "327 cu in fuel-injected V8",
        360,
        352,
        5.8,
        "Available in the one-year-only split-window coupe.",
    ),
    (
        "C2",
        "L78 396",
        1965,
        "396 cu in big-block V8",
        425,
        415,
        4.8,
        "The first big-block Sting Ray.",
    ),
    (
        "C2",
        "L88 427",
        1967,
        "427 cu in big-block V8",
        430,
        450,
        4.3,
        "Race-oriented. Horsepower was famously underrated. Only 20 were built in 1967.",
    ),
    (
        "C3",
        "L71 427 Tri-Power",
        1968,
        "427 cu in big-block V8",
        435,
        460,
        5.7,
        "Three two-barrel carburetors.",
    ),
    (
        "C3",
        "ZL1",
        1969,
        "427 cu in all-aluminum big-block V8",
        430,
        450,
        None,
        "Rated far below its real output. Only two were built in 1969.",
    ),
    (
        "C3",
        "LS6 454",
        1970,
        "454 cu in big-block V8",
        450,
        500,
        5.3,
        "Peak of the muscle-car era for Corvette.",
    ),
    (
        "C3",
        "L82 Silver Anniversary",
        1978,
        "350 cu in small-block V8",
        220,
        260,
        7.0,
        "25th-anniversary model with two-tone silver paint and fastback rear glass.",
    ),
    (
        "C3",
        "Collector Edition",
        1982,
        "350 cu in Cross-Fire Injection V8",
        200,
        285,
        8.1,
        "Final C3. First fuel-injected Corvette since 1965, and the first with a hatchback.",
    ),
    (
        "C4",
        "Base L83",
        1984,
        "350 cu in Cross-Fire Injection V8",
        205,
        290,
        6.7,
        "Debut of the C4 platform.",
    ),
    (
        "C4",
        "ZR-1",
        1990,
        "350 cu in Lotus-designed LT5 V8",
        375,
        370,
        4.5,
        "Dual-overhead-cam aluminum V8 built by Mercury Marine. Rose to 405 hp in 1993.",
    ),
    (
        "C4",
        "Grand Sport",
        1996,
        "350 cu in LT4 V8",
        330,
        340,
        4.8,
        "Final-year edition in Admiral Blue with a white stripe and red hash marks. 1,000 built.",
    ),
    ("C5", "Base LS1", 1997, "346 cu in LS1 V8", 345, 350, 4.8, "Debut of the aluminum LS1."),
    (
        "C5",
        "Z06 385 hp",
        2001,
        "346 cu in LS6 V8",
        385,
        385,
        4.0,
        "The Z06 returned as a lightweight fixed-roof model.",
    ),
    (
        "C5",
        "Z06 405 hp",
        2002,
        "346 cu in LS6 V8",
        405,
        400,
        3.9,
        "Power bump for 2002 through 2004.",
    ),
    (
        "C6",
        "Base LS2",
        2005,
        "6.0L LS2 V8",
        400,
        400,
        4.2,
        "Larger displacement than the C5's LS1.",
    ),
    (
        "C6",
        "Grand Sport",
        2010,
        "6.2L LS3 V8",
        430,
        424,
        4.0,
        "Wide-body Z06 styling with a base-model engine.",
    ),
    (
        "C6",
        "Z06",
        2006,
        "7.0L LS7 V8",
        505,
        470,
        3.6,
        "Hand-built dry-sump V8 with titanium connecting rods.",
    ),
    (
        "C6",
        "ZR1",
        2009,
        "6.2L supercharged LS9 V8",
        638,
        604,
        3.4,
        "The first production Corvette over 600 hp.",
    ),
    ("C7", "Stingray", 2014, "6.2L LT1 V8", 455, 460, 3.8, "Aluminum frame and direct injection."),
    (
        "C7",
        "Z06",
        2015,
        "6.2L supercharged LT4 V8",
        650,
        650,
        2.95,
        "Supercharged and track-focused.",
    ),
    (
        "C7",
        "Grand Sport",
        2017,
        "6.2L LT1 V8",
        460,
        465,
        3.6,
        "Z06 chassis and wide body with the naturally aspirated engine.",
    ),
    (
        "C7",
        "ZR1",
        2019,
        "6.2L supercharged LT5 V8",
        755,
        715,
        2.85,
        "The most powerful front-engine Corvette.",
    ),
    (
        "C8",
        "Stingray",
        2020,
        "6.2L LT2 V8",
        495,
        470,
        2.8,
        "First mid-engine production Corvette. 0-60 time is with the Z51 package.",
    ),
    (
        "C8",
        "Z06",
        2023,
        "5.5L flat-plane-crank LT6 V8",
        670,
        460,
        2.6,
        "The most powerful naturally aspirated V8 in a production car at its launch.",
    ),
    (
        "C8",
        "E-Ray",
        2024,
        "6.2L LT2 V8 plus front electric motor",
        655,
        470,
        2.5,
        "Hybrid all-wheel drive. Horsepower is combined; torque shown is the V8's.",
    ),
    (
        "C8",
        "ZR1",
        2025,
        "5.5L twin-turbo flat-plane-crank LT7 V8",
        1064,
        828,
        2.3,
        "The most powerful production Corvette so far.",
    ),
]


def seed_database(session: Session) -> None:
    """Insert starter data, but only when the database is empty."""
    if session.exec(select(Generation)).first() is not None:
        return

    by_code: dict[str, Generation] = {}
    for code, nickname, start, end, description in GENERATIONS:
        generation = Generation(
            code=code, nickname=nickname, year_start=start, year_end=end, description=description
        )
        session.add(generation)
        by_code[code] = generation
    session.commit()

    for code, name, year, engine, hp, tq, zero_sixty, notes in TRIMS:
        session.add(
            Trim(
                generation_id=by_code[code].id,
                name=name,
                model_year=year,
                engine=engine,
                horsepower=hp,
                torque_lb_ft=tq,
                zero_to_sixty=zero_sixty,
                notes=notes,
            )
        )
    session.commit()
