# Edge cases for Learn Python world 4 (dicts, sets and tuples). Format: see python_level01.py.

import random

# Products stored in a fulfillment warehouse. _restock_order builds a fixed (seeded) stock dict and a long order list from them.
WAREHOUSE = ["wireless earbuds", "phone case", "yoga mat", "desk lamp", "board game", "water bottle", "coffee maker", "air fryer",
             "bluetooth speaker", "usb-c cable", "phone charger", "laptop stand", "mechanical keyboard", "wireless mouse", "webcam",
             "hdmi cable", "power bank", "smart watch band", "screen protector", "tablet cover", "dog leash", "cat litter",
             "dog food", "pet bed", "bath towel", "bed sheets", "throw pillow", "shower curtain", "kitchen knife set", "cutting board",
             "frying pan", "mixing bowls", "food storage containers", "electric kettle", "blender", "toaster", "paper towels",
             "toilet paper", "dish soap", "laundry detergent", "trash bags", "shampoo", "toothpaste", "electric toothbrush",
             "sunscreen", "hand cream", "hair dryer", "running shoes", "hiking socks", "rain jacket", "backpack", "suitcase",
             "sunglasses", "baseball cap", "dumbbells", "resistance bands", "jump rope", "tent", "sleeping bag", "camping stove",
             "jigsaw puzzle", "building blocks", "action figure", "plush toy", "crayons", "notebook", "gel pens", "printer paper",
             "wall calendar", "picture frame", "scented candle", "led light strip", "extension cord", "aa batteries", "light bulbs"]

def _restock_order(seed, *, stocked, lines, empty, unlisted):
    """A stock dict of `stocked` items (an `empty` share at 0 units) and an order of `lines` requests, with repeats and an
    `unlisted` share of items the warehouse doesn't carry at all."""
    rng = random.Random(seed)
    items = rng.sample(WAREHOUSE, len(WAREHOUSE))
    carried, uncarried = items[:stocked], items[stocked:]
    stock = {item: 0 if rng.random() < empty else rng.choice([1, 2, 5, 12, 24, 48, 150, 600, 2400]) for item in carried}
    order = [rng.choice(uncarried) if rng.random() < unlisted else rng.choice(carried) for _ in range(lines)]
    return [stock, order]


# Made-up supplier names. _supplier_quotes builds a fixed (seeded) dict of quotes, to the cent, for one order.
SUPPLIER_FIRST = ["Northgate", "Harbor Line", "Brightwell", "Cedar Ridge", "Pinecrest", "Lakeshore", "Willowbrook", "Amberfield",
                  "Ironvale", "Bluestone", "Summit Peak", "Redfern", "Copperleaf", "Silverbirch", "Maple Hollow", "Granite Bay"]
SUPPLIER_LAST = ["Supply", "Packaging", "Industrial", "Trading Co.", "Wholesale", "Distributors", "Materials", "Logistics",
                 "Manufacturing", "Goods", "Imports", "Provisions", "Hardware"]
SUPPLIERS = [f"{a} {b}" for a in SUPPLIER_FIRST for b in SUPPLIER_LAST]

def _supplier_quotes(seed, *, suppliers, base, tied):
    """Quotes from `suppliers` suppliers spread around `base` dollars. `tied` of them share the lowest price."""
    rng = random.Random(seed)
    names = rng.sample(SUPPLIERS, suppliers)
    quotes = {name: round(base * rng.uniform(0.9, 1.3), 2) for name in names}
    low = round(min(quotes.values()) - 0.01, 2)
    for name in rng.sample(names, tied):
        quotes[name] = low
    return [quotes]


EXHAUSTIVE = {"py-ds-pick-structure"}

EDGES = {
    "py-service-owner": [("only one service", [{"x": "y"}, "x"]), ("first key", [{"a": "Ada", "b": "Bo", "c": "Cy"}, "a"]),
                         ("last key", [{"a": "Ada", "b": "Bo", "c": "Cy"}, "c"]), ("two services, same team", [{"api": "Ada", "web": "Ada"}, "web"]),
                         ("key with a space", [{"user api": "Bo"}, "user api"]), ("empty team name", [{"legacy": ""}, "legacy"]),
                         ("similar keys", [{"search": "A", "searches": "B"}, "searches"])],
    "py-price-lookup": [("not sold", [{"tea": 3}, "cake"]), ("empty dict", [{}, "x"]), ("price of zero is still sold", [{"a": 0}, "a"]),
                        ("case matters", [{"Tea": 3}, "tea"]), ("decimal price", [{"gum": 0.5}, "gum"]), ("negative price", [{"refund": -2}, "refund"]), ('key with a space', [{'green tea': 4}, 'green tea'])],
    "py-word-frequencies": [("empty list", [[]]), ("one word many times", [["x", "x", "x", "x", "x"]]), ("all different", [["a", "b", "c"]]),
                            ("case matters", [["A", "a"]]), ("empty string word", [["", ""]]), ("one word", [["solo"]])],
    "py-invert-dict": [("empty dict", [{}]), ("one pair", [{"one": "1"}]), ("key equals value", [{"a": "a"}]), ("swapped pair", [{"a": "b", "b": "a"}]),
                       ("numbers as values", [{"x": 1, "y": 2}]), ("many pairs", [{"a": "z", "b": "y", "c": "x", "d": "w"}]), ('values with spaces', [{'en': 'English', 'fr': 'French'}])],
    "py-first-repeat": [("no repeats", [["x", "y"]]), ("empty list", [[]]), ("repeat right away", [["z", "z"]]), ("repeat at the very end", [["a", "b", "c", "a"]]),
                        ("case matters", [["A", "a"]]), ("three times", [["q", "q", "q"]]), ('two different repeats', [['x', 'y', 'y', 'x']])],
    "py-restock-list": [("nothing wanted", [{"wireless earbuds": 120}, []]),
                        ("everything in stock", [{"desk lamp": 14, "phone charger": 300, "board game": 9}, ["phone charger", "board game", "desk lamp"]]),
                        ("empty stock", [{}, ["air fryer", "sleeping bag"]]),
                        ("asked for twice", [{"yoga mat": 0}, ["yoga mat", "yoga mat"]]),
                        ("case matters", [{"Water Bottle": 6}, ["water bottle"]]),
                        ("mixed stock", [{"bath towel": 3, "dog food": 0, "notebook": 1}, ["notebook", "dog food", "backpack", "bath towel"]]),
                        ("large order, mostly in stock", _restock_order(4, stocked=40, lines=60, empty=0.08, unlisted=0.05)),
                        ("large order, lots to reorder", _restock_order(11, stocked=25, lines=120, empty=0.4, unlisted=0.3)),
                        ("very large order", _restock_order(27, stocked=60, lines=400, empty=0.15, unlisted=0.1))],
    "py-registry-names": [("empty registry", [{}]), ("one plugin", [{"a": 1}]), ("order isn't alphabetical", [{"z": 1, "a": 2}]),
                          ("same load order", [{"x": 1, "y": 1}]), ("many plugins", [{"p" + str(i): i for i in range(6)}]),
                          ("names with dashes", [{"auth-v2": 1, "cache": 2}]), ('one plugin, order zero', [{'core': 0}])],
    "py-total-stock": [("empty dict", [{}]), ("cancels out", [{"x": -1, "y": 1}]), ("one product", [{"a": 5}]), ("all zero", [{"a": 0, "b": 0}]),
                       ("large quantities", [{"a": 10**6, "b": 10**6}]), ("many products", [{c: 1 for c in "abcdefgh"}]), ('decimal quantities', [{'a': 0.5, 'b': 1.5}])],
    "py-sorted-keys": [("empty dict", [{}]), ("reverse order", [{"z": 0, "m": 0, "a": 0}]), ("capitals sort first", [{"b": 1, "B": 1, "a": 1}]),
                       ("one key", [{"only": 1}]), ("already sorted", [{"a": 1, "b": 2, "c": 3}]), ("keys with digits", [{"item10": 1, "item2": 1}]), ('keys with spaces', [{'b b': 1, 'a a': 2}])],
    "py-merge-settings": [("no defaults", [{}, {"a": 1}]), ("no overrides", [{"a": 1}, {}]), ("both empty", [{}, {}]),
                          ("override every key", [{"a": 1, "b": 2}, {"a": 9, "b": 8}]), ("override with None", [{"a": 1}, {"a": None}]),
                          ("new and replaced keys", [{"a": 1}, {"a": 2, "b": 3}]), ('nested value replaced whole', [{'a': {'x': 1}}, {'a': {'y': 2}}])],
    "py-pop-key": [("missing key", [{"a": 1}, "z"]), ("empty dict", [{}, "x"]), ("only key", [{"a": 1}, "a"]), ("value is None", [{"a": None, "b": 2}, "a"]),
                   ("last key", [{"a": 1, "b": 2, "c": 3}, "c"]), ("value is zero", [{"a": 0}, "a"]), ('value is a list', [{'a': [1, 2]}, 'a'])],
    "py-group-by-initial": [("empty list", [[]]), ("repeated word", [["x", "y", "x"]]), ("case matters", [["Apple", "avocado"]]),
                            ("one word", [["solo"]]), ("all the same letter", [["ab", "ac", "ad"]]), ("one-letter words", [["a", "b", "a"]]), ('digits as initials', [['1st', '2nd', '10th']])],
    "py-zip-to-dict": [("empty lists", [[], []]), ("repeated key keeps the last", [["x", "x"], [1, 2]]), ("one pair", [["a"], [1]]),
                       ("None values", [["a", "b"], [None, None]]), ("many columns", [list("abcdef"), list(range(6))]), ("numbers as keys", [[1, 2], ["a", "b"]]), ('mixed value types', [['n', 's'], [1, 'x']])],
    "py-cheapest-supplier": [("one supplier", [{"Ironvale Metals": 86.40}]),
                             ("tie goes alphabetical", [{"Redfern Hardware": 19.95, "Copperleaf Goods": 19.95}]),
                             ("cheapest listed first", [{"Summit Peak Logistics": 2150.00, "Granite Bay Freight": 2275.50}]),
                             ("free sample beats paid quotes", [{"Bluestone Materials": 48.00, "Maple Hollow Provisions": 0.0}]),
                             ("one cent apart", [{"Silverbirch Imports": 7.49, "Amberfield Wholesale": 7.50}]),
                             ("round dollars against cents", [{"Northgate Supply": 150.0, "Lakeshore Distributors": 149.99}]),
                             ("tie, alphabetical isn't insertion order", [{"Willowbrook Farms": 3.15, "Brightwell Industrial": 3.15, "Pinecrest Office Supply": 3.29}]),
                             ("many quotes", _supplier_quotes(3, suppliers=40, base=640.0, tied=1)),
                             ("many quotes, three-way tie", _supplier_quotes(8, suppliers=90, base=12.5, tied=3)),
                             ("every supplier in the catalogue", _supplier_quotes(21, suppliers=len(SUPPLIERS), base=18400.0, tied=2))],
    "py-has-repeat-visitor": [("no visitors", [[]]), ("immediate repeat", [["x", "x"]]), ("all different", [["a", "b", "c", "d"]]),
                              ("case matters", [["Ada", "ada"]]), ("repeat at the end", [["a", "b", "c", "a"]]), ("one visitor", [["a"]])],
    "py-unique-count": [("empty list", [[]]), ("all the same", [[7] * 10]), ("all different", [list(range(50))]), ("one item", [[4]]),
                        ("strings", [["a", "b", "a"]]), ("1 and 1.0 are equal", [[1, 1.0]]), ("negatives", [[-1, 1, -1]])],
    "py-dedupe-keep-order": [("empty list", [[]]), ("all the same", [[5, 5, 5]]), ("no duplicates", [[1, 2, 3]]), ("strings", [["b", "a", "b"]]),
                             ("duplicate at the end", [[1, 2, 3, 1]]), ("one item", [[9]]), ("descending", [[3, 2, 1, 3, 2, 1]])],
    "py-unique-letters-set": [("empty word", [""]), ("one letter repeated", ["aaa"]), ("all different", ["abc"]), ("case matters", ["Aa"]),
                              ("spaces count", ["a b"]), ("one letter", ["z"]), ('digits and letters', ['a1a1'])],
    "py-growth-report": [("app just launched", [[], []]), ("nobody came today", [["Maria", "James"], []]),
                         ("only regulars", [["Maria", "James", "Priya"], ["Priya", "Maria", "Priya"]]),
                         ("no regulars yet", [[], ["Liam", "Ava", "Liam", "Noah"]]),
                         ("regulars who didn't come", [["Maria", "James", "Priya"], ["Sofia"]]),
                         ("case matters", [["Maria"], ["maria"]]),
                         ("same new person many times", [["James"], ["Aisha", "Aisha", "Aisha", "Aisha", "Aisha", "Aisha"]]),
                         ("several new people", [["Chen"], ["Lucas", "Sofia", "Omar", "Chen", "Hannah"]])],
    "py-shared-deps": [("one side empty", [[], ["a"]]), ("identical", [["a"], ["a"]]), ("nothing shared", [["a", "b"], ["c", "d"]]),
                       ("both empty", [[], []]), ("one contains the other", [["a", "b", "c"], ["b"]]), ("case matters", [["Flask"], ["flask"]]), ('several shared', [['a', 'b', 'c'], ['c', 'b', 'd']])],
    "py-in-both": [("nothing shared", [[1], [2]]), ("both empty", [[], []]), ("duplicates", [[5, 5], [5]]), ("one empty", [[1, 2], []]),
                   ("identical", [[1, 2], [2, 1]]), ("negatives", [[-1, 0], [0, -1, 1]]), ('strings', [['a', 'b'], ['b', 'c']])],
    "py-in-either": [("both empty", [[], []]), ("one empty", [[1], []]), ("identical", [[1, 2], [1, 2]]), ("duplicates", [[3, 3], [3]]),
                     ("no overlap", [[1], [2]]), ("negatives", [[-1], [1]]), ('strings', [['a'], ['b', 'a']])],
    "py-only-in-first": [("everyone arrived", [["a"], ["a"]]), ("nobody invited", [[], ["x"]]), ("nobody arrived", [["z", "y"], []]),
                         ("gatecrasher", [["a"], ["b"]]), ("invited twice", [["a", "a", "b"], []]), ("case matters", [["Ada"], ["ada"]]), ('arrived but not invited ignored', [['a', 'b'], ['b', 'c']])],
    "py-in-exactly-one": [("identical", [[1], [1]]), ("one empty with duplicates", [[], [1, 1]]), ("no overlap", [[5, 6], [7, 8]]),
                          ("both empty", [[], []]), ("negatives", [[-2, 0], [0, 3]]), ("duplicates on both sides", [[1, 1, 2], [2, 2, 3]]), ('one side empty', [[3, 1], []])],
    "py-is-subset": [("nothing in the pantry", [["egg"], []]), ("nothing needed", [[], []]), ("needed twice", [["a", "a"], ["a"]]),
                     ("one missing", [["a", "b"], ["a"]]), ("case matters", [["Egg"], ["egg"]]), ("needed is empty, pantry full", [[], ["a"]]), ('pantry has repeats', [['a', 'b'], ['b', 'b', 'a', 'a']])],
    "py-unvisited-pages": [("no pages", [[], []]), ("all visited", [["a"], ["a"]]), ("none visited", [["a", "b"], []]),
                           ("visits to unknown pages", [["a"], ["b", "c"]]), ("repeats on both sides", [["a", "a", "b"], ["b", "b"]]), ("case matters", [["Home"], ["home"]]), ('long names', [['/docs/intro', '/docs/api'], ['/docs/api']])],
    "py-make-pair": [("zero price", ["tea", 0]), ("empty name", ["", 5]), ("decimal price", ["gum", 0.5]), ("negative price", ["refund", -3]),
                     ("name with spaces", ["green tea", 4]), ("large price", ["car", 25000]), ("None price", ["free sample", None])],
    "py-swap-pair": [("equal values", [0, 0]), ("negative", [-1, 5]), ("strings", ["a", "b"]), ("mixed types", [1, "x"]), ("None", [None, 1]),
                     ("decimals", [0.5, 2.5]), ('lists', [[1], [2]])],
    "py-min-max-tuple": [("one number", [[5]]), ("negatives", [[-1, -9, 4]]), ("all the same", [[2, 2, 2]]), ("already sorted", [[1, 2, 3]]),
                         ("decimals", [[0.5, -0.5]]), ("largest first", [[9, 1, 5]]), ('two numbers', [[4, -4]])],
    "py-head-tail": [("one item", [[9]]), ("two items", [[0, 0]]), ("strings", [["a", "b", "c"]]), ("None first", [[None, 1]]),
                     ("nested list", [[[1], [2]]]), ("longer list", [list(range(8))]), ('three Nones', [[None, None, None]])],
    "py-distance-tuples": [("same point", [[1, 1], [1, 1]]), ("negative coordinates", [[-1, -1], [2, 3]]), ("diagonal", [[0, 0], [1, 1]]),
                           ("along one axis", [[0, 0], [0, 7]]), ("order doesn't matter", [[3, 4], [0, 0]]), ("decimals", [[0.5, 0.5], [1.5, 0.5]]), ('large coordinates', [[0, 0], [300, 400]])],
    "py-tuple-from-list": [("empty list", [[]]), ("one item", [[7]]), ("duplicates", [[3, 3, 3]]), ("strings", [["a", "b"]]), ("nested list", [[[1, 2]]]),
                           ("None", [[None]]), ('mixed types', [[1, 'a', None]])],
    "py-best-sale": [("one sale", [[["x", 1]]]), ("tie keeps the first", [[["a", 5], ["b", 5]]]), ("best first", [[["a", 2], ["b", 1]]]),
                     ("best last", [[["a", 1], ["b", 2], ["c", 3]]]), ("zero prices", [[["a", 0], ["b", 0]]]), ("decimals", [[["a", 1.5], ["b", 1.25]]]), ('negative prices', [[['a', -2], ['b', -1]]])],
    "py-tuple-key": [("nothing recorded there", [[[0, 0, "desk"]], 1, 0]), ("no entries", [[], 3, 4]), ("x and y swapped", [[[1, 2, "lamp"]], 2, 1]),
                     ("negative position", [[[-1, -1, "plant"]], -1, -1]), ("later entry replaces earlier", [[[0, 0, "desk"], [0, 0, "chair"]], 0, 0]), ('several entries', [[[0, 0, 'a'], [0, 1, 'b'], [1, 0, 'c']], 1, 0])],
    "py-distinct-points": [("no clicks", [[]]), ("all the same", [[[0, 0]] * 5]), ("x and y swapped are different", [[[1, 2], [2, 1]]]),
                           ("one click", [[[3, 3]]]), ("negatives", [[[-1, 0], [1, 0], [-1, 0]]]), ('many points', [[[0, 0], [1, 1], [2, 0], [0, 1], [1, 0], [2, 1], [0, 0], [1, 1], [2, 0], [0, 1], [1, 0], [2, 1]]]), ('two different', [[[0, 0], [0, 1]]])],
    "py-point-counts": [("no clicks", [[]]), ("one click", [[[5, 5]]]), ("x and y swapped are different", [[[1, 2], [2, 1]]]),
                        ("all the same", [[[0, 0]] * 4]), ("negatives", [[[-1, -1], [-1, -1], [1, 1]]]), ('two spots', [[[0, 0], [0, 1], [0, 0]]]), ('large coordinates', [[[100, 200]]])],
    "py-same-letter-set": [("different counts, same letters", ["aab", "ab"]), ("one letter differs", ["abc", "abd"]), ("both empty", ["", ""]),
                           ("one empty", ["a", ""]), ("case matters", ["Ab", "ab"]), ("different order and counts", ["aabbc", "cab"]), ('spaces count', ['a b', 'ab'])],
    "py-group-by-letter-set": [("empty list", [[]]), ("repeated word", [["x", "y", "xy", "yx", "x"]]), ("all one group", [["ab", "ba", "aab"]]),
                               ("all different", [["a", "b", "c"]]), ("empty word", [["", "a", ""]]), ("case matters", [["Ab", "ab"]]), ('three groups', [['ab', 'c', 'ba', 'd', 'cc']])],
    "py-hash-equal": [("different strings", ["abc", "abd"]), ("both empty", ["", ""]), ("case matters", ["a", "A"]), ("True and 1", [True, 1]),
                      ("same number", [42, 42]), ("trailing space", ["a", "a "]), ('long equal strings', ['xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'])],
    "py-visited-squares": [("no moves", [""]), ("straight line", ["NNNN"]), ("back and forth", ["NSNS"]), ("east and back", ["EEWW"]),
                           ("one step", ["S"]), ("a bigger loop", ["NNEESSWW"]), ('lots of overlap', ['NENENWSWSW'])],
    "py-ds-guest-check": [("no guests", [[], []]), ("same person twice", [["a"], ["a", "a"]]), ("nobody arrives", [["a"], []]),
                          ("case matters", [["Ada"], ["ada"]]), ("empty guest list", [[], ["x"]]), ("everyone on the list", [["a", "b"], ["b", "a"]])],
    "py-ds-tally-and-order": [("no orders", [[]]), ("one order", [["x"]]), ("repeats spread out", [["a", "b", "a", "c", "b", "a"]]),
                              ("all the same", [["tea"] * 4]), ("all different", [["a", "b", "c"]]), ("case matters", [["Tea", "tea"]]), ('two dishes, interleaved', [['a', 'b', 'a', 'b']])],
    "py-ds-pick-structure": [("queue", ["queue"]), ("phonebook", ["phonebook"]), ("point", ["point"]), ("dedupe", ["dedupe"])],
    "py-review-loyal-customers": [("one day", [[["x"]]]), ("nobody every day", [[["a"], ["b"]]]), ("same users, different order", [[["a", "b"], ["b", "a"]]]),
                                  ("an empty day", [[["a"], []]]), ("repeated name in a day", [[["a", "a"], ["a"]]]), ("case matters", [[["Ada"], ["ada"]]]), ('four days', [[['a', 'b', 'c'], ['a', 'c'], ['c', 'a', 'd'], ['a', 'c']]])],
    "py-review-price-changes": [("both empty", [{}, {}]), ("price went down", [{"a": 5}, {"a": 2}]), ("nothing changed", [{"a": 1, "b": 2}, {"b": 2, "a": 1}]),
                                ("no shared products", [{"a": 1}, {"b": 1}]), ("several changes, sorted by name", [{"z": 1, "a": 1}, {"z": 2, "a": 0}]), ('change of zero ignored, others kept', [{'a': 1, 'b': 1, 'c': 5}, {'a': 1, 'b': 3, 'c': 4}])],
    "py-review-busiest-page": [("one visit", [[["x", "a"]]]), ("tie goes alphabetical", [[["a", "z"], ["b", "y"]]]), ("repeat visits count once", [[["a", "p"], ["a", "p"], ["a", "p"], ["b", "q"], ["c", "q"]]]),
                               ("one user, many pages", [[["a", "m"], ["a", "n"]]]), ("clear winner", [[["a", "s"], ["b", "s"], ["c", "s"], ["a", "t"]]]), ('three-way tie', [[['a', 'c'], ['b', 'b'], ['c', 'a']]])],
}
