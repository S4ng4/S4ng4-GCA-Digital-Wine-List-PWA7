#!/usr/bin/env python3
"""
Aggiorna le tasting_notes nel wines.json per eliminare i doppioni,
assegnando varianti uniche e coerenti per tipo di vino.
Genera anche il report dei doppioni (prima della modifica).
"""
import json
import os
from collections import defaultdict
from itertools import product

# Directory del progetto
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
WINES_JSON = os.path.join(PROJECT_DIR, "data", "wines.json")
REPORT_PATH = os.path.join(PROJECT_DIR, "data", "REPORT_DOPPIONI_TASTING_NOTES.md")


# Pool di varianti per "rosso generico" (102 vini) - combinazioni uniche
RED_GENERIC_VIS = [
    "Ruby with garnet rim.",
    "Deep ruby with garnet edge.",
    "Bright ruby with garnet rim.",
    "Ruby core with garnet rim.",
    "Vivid ruby with garnet reflections.",
    "Ruby with soft garnet rim.",
    "Clear ruby with garnet rim.",
]
RED_GENERIC_OLF = [
    "Red and black fruit, spice, floral notes.",
    "Black and red fruit, floral and spice.",
    "Red fruit, blackberry, spice, floral hints.",
    "Berry fruit, spice, light floral notes.",
    "Red cherry, black fruit, spice, floral.",
    "Plum, red fruit, spice, floral notes.",
    "Blackcurrant, red fruit, spice, floral.",
]
RED_GENERIC_GUST = [
    "Balanced structure, moderate tannins, fruity, pleasant finish.",
    "Moderate tannins, balanced, fruity finish.",
    "Good balance, soft tannins, fruity, easy finish.",
    "Balanced, moderate tannins, fruity, clean finish.",
    "Structured yet approachable, fruity, pleasant.",
    "Round tannins, balanced, fruity, agreeable finish.",
    "Supple structure, fruity, moderate tannins, pleasant.",
]

# "Bright colour" generico (52 vini) - bianchi/rossi misti
BRIGHT_VIS = [
    "Bright colour with good clarity.",
    "Clear, bright appearance.",
    "Luminous with good clarity.",
    "Bright and clear.",
    "Good clarity, bright hue.",
]
BRIGHT_OLF = [
    "Fruit and floral notes with regional character.",
    "Floral and fruit notes, regional typicity.",
    "Fruit, floral and regional character.",
    "Regional character, fruit and floral.",
    "Fruit, flowers and territorial notes.",
]
BRIGHT_GUST = [
    "Balanced and drinkable with a clean finish.",
    "Drinkable, balanced, clean finish.",
    "Clean finish, balanced and easy-drinking.",
    "Balanced, clean and pleasant finish.",
    "Easy-drinking, balanced, clean.",
]

# Franciacorta / metodo classico bianco (30 vini)
FRANCIACORTA_VIS = [
    "Straw yellow with fine, persistent perlage and greenish reflections.",
    "Pale straw yellow with fine perlage and green reflections.",
    "Straw yellow, fine bubbles, greenish hints.",
    "Bright straw with fine, persistent perlage.",
    "Straw yellow with elegant perlage and greenish rim.",
    "Pale straw, fine perlage, greenish reflections.",
]
FRANCIACORTA_OLF = [
    "Bread crust, white flowers, citrus, fresh almond, white-fruit notes.",
    "Brioche, white flowers, citrus, almond, white fruit.",
    "Yeast, white flowers, citrus, almond, apple notes.",
    "Bread crust, citrus, white flowers, almond.",
    "Brioche, citrus, white flowers, fresh almond.",
    "Autolytic notes, white flowers, citrus, almond.",
]
FRANCIACORTA_GUST = [
    "Crisp and elegant, vibrant acidity, creamy mousse, mineral, lingering finish.",
    "Elegant, crisp acidity, creamy mousse, mineral finish.",
    "Vibrant acidity, creamy mousse, mineral, lingering.",
    "Crisp, creamy mousse, mineral, elegant finish.",
    "Fresh acidity, creamy mousse, mineral, long finish.",
    "Elegant and crisp, mineral mousse, lingering.",
]

# Bianco generico "Straw yellow with green" (34 vini)
WHITE_GREEN_VIS = [
    "Straw yellow with green reflections.",
    "Pale straw with green reflections.",
    "Straw yellow, green hints.",
    "Bright straw with green rim.",
    "Straw with greenish reflections.",
    "Pale straw yellow with green edge.",
]
WHITE_GREEN_OLF = [
    "White flowers, citrus, stone fruit, fresh.",
    "Citrus, white flowers, stone fruit, freshness.",
    "Stone fruit, citrus, white flowers, fresh.",
    "White flowers, stone fruit, citrus, clean.",
    "Citrus, stone fruit, white flowers.",
    "Fresh white flowers, citrus, stone fruit.",
]
WHITE_GREEN_GUST = [
    "Crisp and clean, balanced acidity, dry finish.",
    "Clean, crisp acidity, dry finish.",
    "Balanced acidity, crisp, dry finish.",
    "Crisp, dry, balanced acidity.",
    "Fresh acidity, clean, dry finish.",
    "Dry, crisp, balanced, clean finish.",
]

# Barolo/Nebbiolo style (26 vini)
GARNET_TAR_VIS = [
    "Deep garnet with orange rim and brick highlights.",
    "Garnet with orange rim and brick notes.",
    "Deep garnet, orange rim, brick.",
    "Garnet with brick and orange rim.",
    "Deep garnet, brick highlights, orange rim.",
]
GARNET_TAR_OLF = [
    "Tar, rose, red cherry, dried flower, spice, underbrush.",
    "Tar, rose, cherry, dried flowers, spice.",
    "Rose, tar, red cherry, underbrush, spice.",
    "Tar, dried rose, cherry, spice, underbrush.",
    "Rose, tar, dried flower, cherry, spice.",
]
GARNET_TAR_GUST = [
    "Powerful and structured, firm tannins, high acidity, long, complex finish.",
    "Structured, firm tannins, high acidity, long finish.",
    "Powerful, firm tannins, vibrant acidity, complex finish.",
    "Structured and powerful, firm tannins, long, complex.",
    "Firm tannins, high acidity, powerful, long finish.",
]

# Rosato generico (13 vini)
ROSE_VIS = [
    "Pale pink with salmon or copper reflections.",
    "Pale pink, salmon reflections.",
    "Pink with salmon or copper hints.",
    "Pale pink with copper rim.",
]
ROSE_OLF = [
    "Strawberry, raspberry, citrus, flowers, herbs.",
    "Red berries, strawberry, citrus, floral, herbs.",
    "Raspberry, strawberry, flowers, citrus, herbs.",
    "Strawberry, citrus, flowers, herbal notes.",
]
ROSE_GUST = [
    "Fresh and crisp, delicate fruit, clean, refreshing finish.",
    "Crisp, delicate fruit, clean, refreshing.",
    "Fresh, delicate fruit, clean finish.",
    "Crisp and fresh, delicate fruit, refreshing.",
]

# Rosso strutturato "Deep ruby sour cherry" (13 vini)
DEEP_RUBY_SOUR_VIS = [
    "Deep ruby with garnet rim.",
    "Deep ruby, garnet rim.",
    "Ruby with deep garnet rim.",
]
DEEP_RUBY_SOUR_OLF = [
    "Sour cherry, violet, tobacco, earth, spice.",
    "Violet, sour cherry, tobacco, spice, earth.",
    "Sour cherry, violet, tobacco, spice.",
]
DEEP_RUBY_SOUR_GUST = [
    "Full-bodied, dense tannins, bright acidity, long, savoury finish.",
    "Full-bodied, dense tannins, bright acidity, savoury finish.",
    "Dense tannins, full-bodied, long, savoury.",
]

# Amarone style (12 vini)
AMARONE_VIS = [
    "Deep ruby with garnet rim.",
    "Deep ruby, garnet rim.",
    "Ruby with deep garnet rim.",
]
AMARONE_OLF = [
    "Dried cherry, raisin, chocolate, spice, tobacco.",
    "Raisin, dried cherry, chocolate, tobacco, spice.",
    "Dried fruit, chocolate, tobacco, spice.",
]
AMARONE_GUST = [
    "Rich and powerful, velvety tannins, sweet fruit, long finish.",
    "Powerful, velvety tannins, rich fruit, long finish.",
    "Velvety tannins, rich, sweet fruit, long.",
]

# Prosecco (11 vini)
PROSECCO_VIS = [
    "Pale straw with fine, lively perlage.",
    "Pale straw, fine, lively bubbles.",
    "Straw with fine, lively perlage.",
]
PROSECCO_OLF = [
    "White flowers, pear, apple, acacia, green almond.",
    "Pear, apple, white flowers, acacia, almond.",
    "Apple, pear, white flowers, acacia.",
]
PROSECCO_GUST = [
    "Fresh and easy-drinking, gentle acidity, floral, clean finish.",
    "Easy-drinking, gentle acidity, floral, clean.",
    "Fresh, gentle acidity, floral finish.",
]

# Super Tuscan / Bolgheri (11 vini)
SUPERTUSCAN_VIS = [
    "Luminous garnet with orange rim.",
    "Garnet with luminous orange rim.",
    "Deep garnet, orange rim.",
]
SUPERTUSCAN_OLF = [
    "Rose petal, wild cherry, licorice, crushed mint.",
    "Wild cherry, rose, licorice, mint.",
    "Rose, cherry, licorice, mint.",
]
SUPERTUSCAN_GUST = [
    "Structured yet refined, firm tannins, vibrant acidity, saline finish.",
    "Refined, firm tannins, vibrant acidity, saline.",
    "Structured, firm tannins, saline finish.",
]

# Cabernet/Barbera style (11 vini)
CAB_GARNET_VIS = [
    "Deep ruby to garnet.",
    "Deep ruby with garnet.",
    "Ruby to deep garnet.",
]
CAB_GARNET_OLF = [
    "Blackcurrant, plum, vanilla, tobacco, spice.",
    "Plum, blackcurrant, vanilla, tobacco, spice.",
    "Blackcurrant, plum, tobacco, spice.",
]
CAB_GARNET_GUST = [
    "Full-bodied, structured tannins, ripe fruit, long finish.",
    "Structured tannins, full-bodied, ripe fruit, long.",
    "Full-bodied, ripe fruit, structured, long finish.",
]

# Sicilian red (9 vini)
SICILIAN_VIS = [
    "Deep ruby with purple rim.",
    "Deep ruby, purple rim.",
    "Ruby with purple rim.",
]
SICILIAN_OLF = [
    "Dark fruit, black cherry, herbs, spice.",
    "Black cherry, dark fruit, herbs, spice.",
    "Dark fruit, herbs, black cherry, spice.",
]
SICILIAN_GUST = [
    "Warm and rounded, firm tannins, ripe fruit, Mediterranean.",
    "Rounded, firm tannins, ripe fruit, Mediterranean.",
    "Warm, firm tannins, ripe fruit, Mediterranean finish.",
]

# Chianti style (9 vini)
CHIANTI_VIS = [
    "Bright ruby with violet reflections.",
    "Ruby with violet reflections.",
    "Bright ruby, violet hints.",
]
CHIANTI_OLF = [
    "Sour cherry, violet, dried herbs, tobacco.",
    "Violet, sour cherry, dried herbs, tobacco.",
    "Sour cherry, violet, herbs, tobacco.",
]
CHIANTI_GUST = [
    "Medium-bodied, crisp acidity, fine tannins, savoury finish.",
    "Crisp acidity, medium-bodied, fine tannins, savoury.",
    "Medium-bodied, fine tannins, savoury finish.",
]

# Bianco golden (7 vini)
WHITE_GOLD_VIS = [
    "Straw yellow with golden hints.",
    "Straw yellow, golden hints.",
    "Pale straw with golden reflections.",
]
WHITE_GOLD_OLF = [
    "Stone fruit, hazelnut, flowers, honey.",
    "Hazelnut, stone fruit, flowers, honey.",
    "Stone fruit, flowers, hazelnut, honey.",
]
WHITE_GOLD_GUST = [
    "Round and textured, ripe fruit, mineral, persistent.",
    "Textured, round, ripe fruit, mineral finish.",
    "Round, mineral, ripe fruit, persistent.",
]

# Vermentino/coastal (7 vini)
VERMENTINO_VIS = [
    "Straw yellow with green hints.",
    "Straw yellow, green hints.",
    "Pale straw with green hints.",
]
VERMENTINO_OLF = [
    "Citrus, Mediterranean herbs, white flowers, saline.",
    "Mediterranean herbs, citrus, white flowers, saline.",
    "Citrus, white flowers, saline, herbs.",
]
VERMENTINO_GUST = [
    "Fresh and savoury, good acidity, mineral, coastal.",
    "Savoury, fresh acidity, mineral, coastal.",
    "Fresh, mineral, good acidity, coastal finish.",
]

# Alpine white (6 vini)
ALPINE_VIS = [
    "Pale straw with green reflections.",
    "Pale straw, green reflections.",
    "Straw with green reflections.",
]
ALPINE_OLF = [
    "Apple, pear, white flowers, mountain herbs.",
    "Pear, apple, white flowers, mountain herbs.",
    "White flowers, apple, pear, mountain herbs.",
]
ALPINE_GUST = [
    "Crisp and clean, alpine freshness, mineral.",
    "Alpine freshness, crisp, mineral.",
    "Clean, alpine freshness, mineral finish.",
]

# Valpolicella (6 vini)
VALPOLICELLA_VIS = [
    "Bright ruby with purple rim.",
    "Bright ruby, purple rim.",
    "Ruby with purple rim.",
]
VALPOLICELLA_OLF = [
    "Red cherry, violet, almond, pepper.",
    "Cherry, violet, almond, pepper.",
    "Violet, red cherry, almond, pepper.",
]
VALPOLICELLA_GUST = [
    "Light and fresh, soft tannins, drinkable, fruity finish.",
    "Fresh, soft tannins, drinkable, fruity.",
    "Light, soft tannins, fruity finish.",
]

# Lacrima / Conero (6 vini)
LACRIMA_VIS = [
    "Bright ruby with violet rim and purple reflections.",
    "Ruby with violet rim, purple reflections.",
    "Bright ruby, violet and purple.",
]
LACRIMA_OLF = [
    "Violet, rose, blackberry, blueberry, pepper, distinctive floral lift.",
    "Rose, violet, blackberry, blueberry, pepper.",
    "Violet, blackberry, rose, pepper, floral.",
]
LACRIMA_GUST = [
    "Soft and fragrant, gentle tannins, juicy fruit, floral, easy finish.",
    "Fragrant, gentle tannins, juicy fruit, floral finish.",
    "Soft, gentle tannins, juicy fruit, easy finish.",
]

# Primitivo/Negroamaro (6 vini)
PRIMITIVO_VIS = [
    "Deep ruby with garnet rim.",
    "Deep ruby, garnet rim.",
]
PRIMITIVO_OLF = [
    "Prune, black cherry, dried herbs, earth.",
    "Black cherry, prune, dried herbs, earth.",
]
PRIMITIVO_GUST = [
    "Rounded and warm, soft tannins, ripe fruit, easy.",
    "Warm, soft tannins, ripe fruit, rounded finish.",
]

# Franciacorta rosé (5 vini)
FRANCIACORTA_ROSE_VIS = [
    "Pale pink with fine, persistent perlage and salmon reflections.",
    "Pale pink, fine perlage, salmon reflections.",
]
FRANCIACORTA_ROSE_OLF = [
    "Red berries, wild strawberry, rose, brioche, citrus zest.",
    "Wild strawberry, red berries, rose, brioche, citrus.",
]
FRANCIACORTA_ROSE_GUST = [
    "Elegant and crisp, vibrant acidity, creamy mousse, delicate red fruit, mineral finish.",
    "Crisp, vibrant acidity, creamy mousse, delicate red fruit, mineral.",
]

# Moscato/Asti (4 vini)
MOSCATO_VIS = [
    "Pale straw with delicate, fleeting bubbles.",
    "Pale straw, delicate, fleeting bubbles.",
]
MOSCATO_OLF = [
    "Peach, apricot, white flowers, grapey muscat.",
    "Apricot, peach, white flowers, muscat.",
]
MOSCATO_GUST = [
    "Sweet and fresh, low alcohol, floral, fruity finish.",
    "Fresh, sweet, low alcohol, floral, fruity.",
]

# Bianco "pale straw green rim" (4 vini)
WHITE_PALE_RIM_VIS = [
    "Pale straw with green rim.",
    "Pale straw, green rim.",
]
WHITE_PALE_RIM_OLF = [
    "White peach, apple, flowers, herbs.",
    "Apple, white peach, flowers, herbs.",
]
WHITE_PALE_RIM_GUST = [
    "Fresh and fruity, soft acidity, easy-drinking.",
    "Fruity, fresh, soft acidity, easy-drinking.",
]

# Pinot Grigio (2 vini)
PG_VIS = ["Straw with copper or pink hints.", "Straw, copper or pink hints."]
PG_OLF = ["Pear, apple, white flowers, almond.", "Apple, pear, white flowers, almond."]
PG_GUST = ["Crisp and clean, light body, dry, refreshing.", "Clean, crisp, light body, dry."]

# Ribolla/Tunina (2 vini)
RIBOLLA_VIS = ["Pale straw, sometimes hazy.", "Pale straw with slight haze."]
RIBOLLA_OLF = ["Citrus, white flowers, stone fruit, mineral.", "White flowers, citrus, stone fruit, mineral."]
RIBOLLA_GUST = ["Lean and mineral, crisp acidity, long finish.", "Mineral, lean, crisp acidity, long."]

# Petite Arvine / Blanc de Morgex (2 vini)
ALPINE2_VIS = ["Pale straw with green rim.", "Pale straw, green rim."]
ALPINE2_OLF = ["Citrus, flowers, herbs, mineral.", "Flowers, citrus, herbs, mineral."]
ALPINE2_GUST = ["Nervy and mineral, high altitude freshness.", "Mineral, nervy, high altitude freshness."]

# Soave (2 vini)
SOAVE_VIS = ["Pale straw with green reflections.", "Pale straw, green reflections."]
SOAVE_OLF = ["Almond, white flowers, citrus, stone fruit.", "White flowers, almond, citrus, stone fruit."]
SOAVE_GUST = ["Light and crisp, delicate, almond finish.", "Crisp, light, delicate, almond finish."]

# Morellino (2 vini)
MORELLINO_VIS = ["Ruby with garnet rim.", "Ruby, garnet rim."]
MORELLINO_OLF = ["Red cherry, wild berry, herbs, spice.", "Wild berry, red cherry, herbs, spice."]
MORELLINO_GUST = ["Medium-bodied, supple tannins, fresh acidity, savoury.", "Supple tannins, medium-bodied, fresh acidity, savoury."]

# Cabernet / Raboso (2 vini)
CAB2_VIS = ["Ruby with garnet reflections.", "Ruby, garnet reflections."]
CAB2_OLF = ["Red fruit, cherry, spice, almond.", "Cherry, red fruit, spice, almond."]
CAB2_GUST = ["Medium-bodied, balanced, fruity, smooth finish.", "Balanced, medium-bodied, fruity, smooth."]

# Barbera (2 vini)
BARBERA_VIS = ["Deep ruby with purple rim.", "Deep ruby, purple rim."]
BARBERA_OLF = ["Sour cherry, blackberry, violet, spice.", "Blackberry, sour cherry, violet, spice."]
BARBERA_GUST = ["Juicy acidity, medium tannin, fruity, food-friendly.", "Medium tannin, juicy acidity, fruity, food-friendly."]


def make_variants(vis_list, olf_list, gust_list, max_n=999):
    """Genera liste di triple (visual, olfactory, gustatory) uniche."""
    out = []
    for v, o, g in product(vis_list, olf_list, gust_list):
        out.append({"visual": v, "olfactory": o, "gustatory": g})
        if len(out) >= max_n:
            break
    return out


def detect_template(visual, olfactory, gustatory):
    """Associa la tripla corrente a un template di varianti."""
    # Match per stringa esatta (primi caratteri) per robustezza
    v, o, g = (visual or "").strip(), (olfactory or "").strip(), (gustatory or "").strip()
    if "Ruby with garnet rim" in v and "Red and black fruit" in o and "Balanced structure" in g:
        return make_variants(RED_GENERIC_VIS, RED_GENERIC_OLF, RED_GENERIC_GUST)
    if "Bright colour with good clarity" in v and "Fruit and floral notes" in o:
        return make_variants(BRIGHT_VIS, BRIGHT_OLF, BRIGHT_GUST)
    if "Straw yellow with green reflections" in v and "White flowers, citrus, stone fruit" in o:
        return make_variants(WHITE_GREEN_VIS, WHITE_GREEN_OLF, WHITE_GREEN_GUST)
    if "Straw yellow with fine, persistent perlage" in v and "Bread crust, white flowers" in o and "Crisp and elegant" in g:
        return make_variants(FRANCIACORTA_VIS, FRANCIACORTA_OLF, FRANCIACORTA_GUST)
    if "Deep garnet with orange rim" in v and "Tar, rose" in o and "Powerful and structured" in g:
        return make_variants(GARNET_TAR_VIS, GARNET_TAR_OLF, GARNET_TAR_GUST)
    if "Pale pink with salmon or copper" in v and "Strawberry, raspberry" in o:
        return make_variants(ROSE_VIS, ROSE_OLF, ROSE_GUST)
    if v == "Deep ruby with garnet rim." and "Sour cherry, violet, tobacco" in o and "Full-bodied, dense tannins" in g:
        return make_variants(DEEP_RUBY_SOUR_VIS, DEEP_RUBY_SOUR_OLF, DEEP_RUBY_SOUR_GUST)
    if "Deep ruby with garnet rim" in v and "Dried cherry, raisin, chocolate" in o and "Rich and powerful" in g:
        return make_variants(AMARONE_VIS, AMARONE_OLF, AMARONE_GUST)
    if "Pale straw with fine, lively perlage" in v and "White flowers, pear, apple" in o:
        return make_variants(PROSECCO_VIS, PROSECCO_OLF, PROSECCO_GUST)
    if "Luminous garnet with orange rim" in v and "Rose petal, wild cherry" in o:
        return make_variants(SUPERTUSCAN_VIS, SUPERTUSCAN_OLF, SUPERTUSCAN_GUST)
    if "Deep ruby to garnet" in v and "Blackcurrant, plum, vanilla" in o:
        return make_variants(CAB_GARNET_VIS, CAB_GARNET_OLF, CAB_GARNET_GUST)
    if "Deep ruby with purple rim" in v and "Dark fruit, black cherry" in o and "Warm and rounded" in g:
        return make_variants(SICILIAN_VIS, SICILIAN_OLF, SICILIAN_GUST)
    if "Bright ruby with violet reflections" in v and "Sour cherry, violet, dried herbs" in o and "Medium-bodied, crisp acidity" in g:
        return make_variants(CHIANTI_VIS, CHIANTI_OLF, CHIANTI_GUST)
    if "Straw yellow with golden hints" in v and "Stone fruit, hazelnut" in o:
        return make_variants(WHITE_GOLD_VIS, WHITE_GOLD_OLF, WHITE_GOLD_GUST)
    if "Straw yellow with green hints" in v and "Citrus, Mediterranean herbs" in o:
        return make_variants(VERMENTINO_VIS, VERMENTINO_OLF, VERMENTINO_GUST)
    if "Pale straw with green reflections" in v and "Apple, pear, white flowers" in o and "Crisp and clean, alpine" in g:
        return make_variants(ALPINE_VIS, ALPINE_OLF, ALPINE_GUST)
    if "Bright ruby with purple rim" in v and "Red cherry, violet, almond" in o and "Light and fresh" in g:
        return make_variants(VALPOLICELLA_VIS, VALPOLICELLA_OLF, VALPOLICELLA_GUST)
    if "Bright ruby with violet rim" in v and "Violet, rose, blackberry" in o:
        return make_variants(LACRIMA_VIS, LACRIMA_OLF, LACRIMA_GUST)
    if "Deep ruby with garnet rim" in v and "Prune, black cherry" in o and "Rounded and warm" in g:
        return make_variants(PRIMITIVO_VIS, PRIMITIVO_OLF, PRIMITIVO_GUST)
    if "Pale pink with fine, persistent perlage and salmon" in v and "Red berries, wild strawberry" in o and "Elegant and crisp" in g:
        return make_variants(FRANCIACORTA_ROSE_VIS, FRANCIACORTA_ROSE_OLF, FRANCIACORTA_ROSE_GUST)
    if "Pale straw with delicate, fleeting" in v and "Peach, apricot" in o and "Sweet and fresh" in g:
        return make_variants(MOSCATO_VIS, MOSCATO_OLF, MOSCATO_GUST)
    if "Pale straw with green rim" in v and "White peach, apple" in o and "Fresh and fruity" in g:
        return make_variants(WHITE_PALE_RIM_VIS, WHITE_PALE_RIM_OLF, WHITE_PALE_RIM_GUST)
    if "Straw with copper or pink" in v and "Pear, apple, white flowers" in o:
        return make_variants(PG_VIS, PG_OLF, PG_GUST)
    if "Pale straw, sometimes hazy" in v and "Citrus, white flowers, stone fruit" in o:
        return make_variants(RIBOLLA_VIS, RIBOLLA_OLF, RIBOLLA_GUST)
    if "Pale straw with green rim" in v and "Citrus, flowers, herbs, mineral" in o and "Nervy and mineral" in g:
        return make_variants(ALPINE2_VIS, ALPINE2_OLF, ALPINE2_GUST)
    if "Pale straw with green reflections" in v and "Almond, white flowers, citrus" in o and "Light and crisp" in g:
        return make_variants(SOAVE_VIS, SOAVE_OLF, SOAVE_GUST)
    if "Ruby with garnet rim" in v and "Red cherry, wild berry" in o and "Medium-bodied, supple" in g:
        return make_variants(MORELLINO_VIS, MORELLINO_OLF, MORELLINO_GUST)
    if "Ruby with garnet reflections" in v and "Red fruit, cherry, spice" in o:
        return make_variants(CAB2_VIS, CAB2_OLF, CAB2_GUST)
    if "Deep ruby with purple rim" in v and "Sour cherry, blackberry" in o and "Juicy acidity" in g:
        return make_variants(BARBERA_VIS, BARBERA_OLF, BARBERA_GUST)
    return None


def main():
    with open(WINES_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    wines = data["wines"]
    by_notes = defaultdict(list)
    for w in wines:
        tn = w.get("tasting_notes")
        if not tn or not isinstance(tn, dict):
            continue
        v = (tn.get("visual") or "", tn.get("olfactory") or "", tn.get("gustatory") or "")
        by_notes[v].append(w)

    # Report doppioni (prima delle modifiche)
    dup_groups = [(k, items) for k, items in by_notes.items() if len(items) > 1]
    dup_groups.sort(key=lambda x: -len(x[1]))

    report_lines = [
        "# Report doppioni – Tasting notes (prima della modifica)",
        "",
        f"**Gruppi di doppioni:** {len(dup_groups)}",
        f"**Vini coinvolti:** {sum(len(i) for _, i in dup_groups)}",
        "",
        "---",
        "",
    ]

    for (visual, olfactory, gustatory), items in dup_groups:
        report_lines.append(f"## Doppione: {len(items)} vini")
        report_lines.append("")
        report_lines.append("- **Visual:** " + (visual or ""))
        report_lines.append("- **Olfactory:** " + (olfactory or ""))
        report_lines.append("- **Gustatory:** " + (gustatory or ""))
        report_lines.append("")
        report_lines.append("| N° | Produttore | Nome vino | Tipo | Categoria |")
        report_lines.append("|----|------------|--------|------|-----------|")
        for w in items:
            num = w.get("wine_number") or ""
            prod = (w.get("wine_producer") or "").replace("|", "\\|")
            name = (w.get("wine_name") or "")[:50].replace("|", "\\|")
            wtype = (w.get("wine_type") or "").replace("|", "\\|")
            cat = (w.get("category") or "").replace("|", "\\|")
            report_lines.append(f"| {num} | {prod} | {name} | {wtype} | {cat} |")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    # Assegna varianti uniche
    for (visual, olfactory, gustatory), items in dup_groups:
        variants = detect_template(visual, olfactory, gustatory)
        if not variants:
            # Nessun template: lascia la prima nota uguale, le altre le variamo con una sola variante ripetuta
            for i, w in enumerate(items):
                if i == 0:
                    continue
                # Usa varianti generiche in base a categoria
                cat = (w.get("category") or "").upper()
                if "ROSSI" in cat or "ROSSO" in str(w.get("wine_type") or "").upper():
                    pool = make_variants(RED_GENERIC_VIS, RED_GENERIC_OLF, RED_GENERIC_GUST, max_n=len(items))
                else:
                    pool = make_variants(BRIGHT_VIS, BRIGHT_OLF, BRIGHT_GUST, max_n=len(items))
                if i < len(pool):
                    w["tasting_notes"] = pool[i]
            continue
        for i, w in enumerate(items):
            chosen = variants[i % len(variants)]
            w["tasting_notes"] = {"visual": chosen["visual"], "olfactory": chosen["olfactory"], "gustatory": chosen["gustatory"]}

    with open(WINES_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Aggiornamento completato.")
    print(f"Report doppioni salvato in: {REPORT_PATH}")
    print(f"Gruppi doppioni segnalati: {len(dup_groups)}")


if __name__ == "__main__":
    main()
