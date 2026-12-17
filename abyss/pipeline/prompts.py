"""The 25 dives: 175 prompts, their sources, and the manual pass.

Manual-pass keys (all optional):
  plankton/schooler/rare/deepcut: force answers into a tier (fixes homonyms,
      e.g. 'Georgia' is common text because of the US state)
  clever: the go-to "obscure" pick that isn't actually obscure (15 pts)
  gem:    {answer: quip}, the One in a Billion answer (100 pts), picked for fun
  add / drop / rel / alias / no_alias: edit the merged answer set
  fam:    'mix' (text frequency + Wikipedia coverage), 'zipf' or 'sl'
"""
from sourcing import (capitals, country_where, hand, items, merged, taxon, us_capitals, us_states, wlist, words)
import words as W

P = {}


def add(pid, text, src, **kw):
    assert pid not in P, pid
    P[pid] = dict(id=pid, text=text, src=src, **kw)


def film(where):
    return f"{where} ?item wdt:P31/wdt:P279* wd:Q11424 . FILTER NOT EXISTS {{ ?item wdt:P31/wdt:P279* wd:Q24862 }}"


def songs(artist):
    return f"?item wdt:P175 wd:{artist} ; wdt:P31 ?t . VALUES ?t {{ wd:Q7366 wd:Q134556 wd:Q105543609 }}"


SONG_REL = r"\s*[\(\[](Taylor's Version|From the Vault|Remastered|Remix|Live|demo|single version)[^\)\]]*[\)\]]"

US_STATE_NAMES = {
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii",
    "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan",
    "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York",
    "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming", "American Samoa",
    "U.S. Virgin Islands", "California and Nevada", "Alaska[c]",
}

# =====================================================================  GEOGRAPHY
add("g-africa", "Name a country in Africa", lambda: country_where(lambda c: "Q15" in c["cont"]), fam="zipf",
    plankton=["Egypt", "Nigeria", "South Africa", "Kenya", "Morocco"], schooler=["Chad", "Niger", "Guinea", "Sudan"],
    clever=["Djibouti", "Burkina Faso"],
    gem={"São Tomé and Príncipe": "Africa's second-smallest country. The equator runs across one of its islets."})
add("g-landlocked", "Name a landlocked country", lambda: country_where(lambda c: "Q123480" in c["type"]), fam="zipf",
    add=["Andorra", "Armenia", "Azerbaijan", "Liechtenstein", "Paraguay", "Rwanda", "Uzbekistan"], added_rank=0.5,
    plankton=["Switzerland", "Austria", "Bolivia", "Mongolia"], clever=["Liechtenstein"],
    gem={"Uzbekistan": "One of only two doubly landlocked countries (every neighbour is landlocked too). The other is Liechtenstein."})
add("g-ia", "Name a country whose name ends in IA", lambda: country_where(lambda c: c["label"].lower().endswith("ia")), fam="zipf",
    plankton=["Australia", "India", "Russia"], clever=["Micronesia"],
    gem={"North Macedonia": "It was plain 'Macedonia' until 2019, when it added 'North' in a deal with Greece."})
add("g-capital", "Name a country's capital city", capitals, fam="mix",
    plankton=["London", "Paris", "Tokyo", "Washington, D.C.", "Rome", "Berlin"], clever=["Canberra", "Ouagadougou"],
    drop=["Bern"], add=[("Bern", ["Berne"])], alias={"DC": "Washington, D.C.", "Washington DC": "Washington, D.C."},
    gem={"Ngerulmud": "Palau's capital is a government complex with only a few hundred residents."})
add("g-island", "Name an island country", lambda: country_where(lambda c: "Q112099" in c["type"]), fam="zipf",
    plankton=["Japan", "Iceland", "Madagascar", "Philippines", "New Zealand"], clever=["Tuvalu", "Nauru"],
    gem={"Kiribati": "The only country that sits in all four hemispheres."})
add("g-europe", "Name a country in Europe", lambda: country_where(lambda c: "Q46" in c["cont"]), fam="zipf",
    plankton=["France", "Germany", "Spain", "Italy", "United Kingdom"], clever=["Liechtenstein", "Andorra"],
    gem={"San Marino": "Claims to be the world's oldest surviving republic, traditionally founded in 301 AD."})
add("g-china", "Name a country that borders China", lambda: country_where(lambda c: "Q148" in c["bord"]), fam="zipf",
    plankton=["Russia", "India", "Mongolia", "North Korea"],
    gem={"Afghanistan": "Its border with China is a short, roadless stretch high in the Wakhan Corridor."})
add("g-spanish", "Name a country where Spanish is an official language", lambda: country_where(lambda c: "Q1321" in c["lang"]), fam="zipf",
    plankton=["Spain", "Mexico", "Argentina"], clever=["Equatorial Guinea"],
    gem={"Paraguay": "Its flag has a different emblem on each side."})
add("g-french", "Name a country where French is an official language", lambda: country_where(lambda c: "Q150" in c["lang"]), fam="zipf",
    plankton=["France", "Canada", "Belgium", "Switzerland"], clever=["Haiti"],
    gem={"Vanuatu": "About 300,000 people and well over 100 languages: more per person than anywhere else."})
add("g-asia", "Name a country in Asia", lambda: country_where(lambda c: "Q48" in c["cont"]), fam="zipf",
    plankton=["China", "Japan", "India", "South Korea", "Thailand"], clever=["Bhutan"],
    gem={"East Timor": "Became independent in 2002, the first new sovereign state of the 21st century."})
add("g-uscap", "Name a US state capital", us_capitals, fam="mix", add=["Juneau"],
    plankton=["Sacramento", "Austin", "Boston", "Atlanta"], clever=["Pierre", "Montpelier"],
    gem={"Juneau": "Alaska's capital can't be reached by road from the rest of North America."})
add("g-uscity", "Name a US city with more than 100,000 people",
    lambda: wlist("List of United States cities by population", "td", drop=r"^(Population|Cities|Urban|Metro|Combined|North American|Megaregion)"),
    fam="mix", drop=sorted(US_STATE_NAMES - {"New York", "Washington"}), plankton=["New York", "Los Angeles", "Chicago", "Houston", "Miami"], alias={"NYC": "New York", "New York City": "New York", "LA": "Los Angeles", "Philly": "Philadelphia", "Vegas": "Las Vegas"},
    gem={"Anchorage": "The municipality covers about 1,700 square miles of land, more than the whole of Rhode Island."})
add("g-usstate", "Name a US state", us_states, fam="sl",
    plankton=["California", "Texas", "Florida", "New York"], clever=["Wyoming"], deepcut=["North Dakota", "South Dakota", "Nebraska", "Kansas", "Iowa", "Delaware"],
    gem={"Delaware": "The First State: on 7 December 1787 it ratified the US Constitution before anyone else."})
add("g-parks", "Name a US national park",
    lambda: wlist("List of national parks of the United States", "td", keep=lambda t: t not in US_STATE_NAMES),
    fam="mix", plankton=["Yellowstone", "Grand Canyon", "Yosemite"], schooler=["Zion", "Grand Teton", "Glacier", "Rocky Mountain", "Great Smoky Mountains", "Acadia", "Arches"],
    gem={"Gates of the Arctic": "The least-visited US national park: no roads, no trails, no visitor services inside."})
add("g-rivers", "Name a river that's over 1,000 km long",
    lambda: wlist("List of river systems by length", "td1", drop=r"^(Asia|Africa|Europe|North America|South America|Oceania|Australia|Antarctica)$"),
    fam="mix", plankton=["Nile", "Amazon", "Mississippi", "Yangtze"], clever=["Yenisey"],
    gem={"Zambezi": "Home to Victoria Falls, on the border of Zambia and Zimbabwe."})
add("g-greekisle", "Name a Greek island", lambda: items("?item wdt:P31/wdt:P279* wd:Q23442 ; wdt:P17 wd:Q41 .", min_sl=4, tag="greekisl"),
    fam="mix", plankton=["Crete", "Santorini", "Mykonos", "Rhodes", "Corfu"], clever=["Ithaca"],
    alias={"Kefalonia": "Cephalonia"}, gem={"Cephalonia": "Setting of the novel Captain Corelli's Mandolin."})
add("g-volcano", "Name a volcano", lambda: items("?item wdt:P31/wdt:P279* wd:Q8072 .", min_sl=10, tag="volcano"),
    fam="mix", plankton=["Mount Vesuvius", "Mount Etna", "Mount Fuji", "Mount St. Helens", "Kilimanjaro"], clever=["Krakatoa"], add=["Krakatoa"],
    gem={"Parícutin": "Erupted out of a farmer's cornfield in Mexico in 1943 and grew into a mountain."})
add("g-sea", "Name a sea (not an ocean)", lambda: items("?item wdt:P31/wdt:P279* wd:Q165 .", min_sl=8, tag="sea"),
    fam="mix", plankton=["Mediterranean Sea", "Caribbean Sea", "Red Sea", "Black Sea", "Dead Sea"], clever=["Sargasso Sea"], add=["Dead Sea"],
    gem={"Weddell Sea": "Shackleton's ship Endurance sank there in 1915. The wreck was found in 2022."})
add("g-desert", "Name a desert", lambda: items("?item wdt:P31/wdt:P279* wd:Q8514 .", min_sl=6, tag="desert"),
    fam="mix", plankton=["Sahara", "Gobi Desert", "Mojave Desert", "Kalahari Desert"],
    gem={"Atacama Desert": "One of the driest places on Earth. NASA has tested Mars rovers there."})
add("g-four", "Name a country with a four-letter name", lambda: country_where(lambda c: len(c["label"]) == 4), fam="zipf",
    plankton=["Peru", "Cuba", "Iran"], counts=(3, 3, 2),
    gem={"Laos": "The most heavily bombed country per person in history."})
add("g-americas", "Name a country in North or South America (Caribbean included)",
    lambda: country_where(lambda c: c["cont"] & {"Q49", "Q18", "Q828"}), fam="zipf",
    plankton=["United States", "Canada", "Mexico", "Brazil", "Argentina"], clever=["Belize"],
    gem={"Suriname": "South America's smallest country, and its official language is Dutch."})
add("g-lake", "Name a lake", lambda: items("VALUES ?cls { wd:Q23397 wd:Q188025 wd:Q131681 wd:Q204324 wd:Q211302 } ?item wdt:P31 ?cls ; wikibase:sitelinks ?s0 . FILTER(?s0 >= 12)", min_sl=12, tag="lake2"),
    fam="mix", plankton=["Lake Superior", "Lake Michigan", "Lake Victoria", "Lake Tahoe"], clever=["Loch Ness"],
    gem={"Lake Baikal": "Holds about a fifth of all the unfrozen fresh water on Earth's surface."})
add("g-euro", "Name a country that uses the euro", lambda: country_where(lambda c: "Q4916" in c["cur"]), fam="zipf",
    plankton=["Germany", "France", "Italy", "Spain"], clever=["Montenegro", "Kosovo"], add=["Bulgaria"],
    gem={"Bulgaria": "The newest member: it swapped the lev for the euro on 1 January 2026."})
add("g-olympics", "Name a city that has hosted the Summer Olympics",
    lambda: hand(["Athens", "Paris", "St. Louis", "London", "Stockholm", "Antwerp", "Amsterdam", "Los Angeles", "Berlin", "Helsinki",
                  "Melbourne", "Rome", "Tokyo", "Mexico City", "Munich", "Montreal", "Moscow", "Seoul", "Barcelona", "Atlanta", "Sydney",
                  "Beijing", "Rio de Janeiro"]), enrich_titles=True,
    fam="mix", plankton=["London", "Paris", "Los Angeles", "Tokyo", "Beijing"], alias={"Rio": "Rio de Janeiro", "LA": "Los Angeles", "Saint Louis": "St. Louis"},
    gem={"Helsinki": "Hosted in 1952. It had also been handed the 1940 Games, which were cancelled by war."})
add("g-ranges", "Name a mountain range", lambda: items("?item wdt:P31/wdt:P279* wd:Q46831 .", min_sl=20, tag="ranges"),
    fam="mix", plankton=["Himalayas", "Alps", "Andes", "Rocky Mountains", "Appalachian Mountains"],
    gem={"Drakensberg": "Its name means 'dragon mountain' in Afrikaans."})

# =====================================================================  NATURE
add("n-dino", "Name a dinosaur", lambda: wlist("List of dinosaur genera", "li", drop=r"^(Junior synonym|Nomen|Preoccupied|Archosaur|Bird|Dinosaur)"),
    fam="mix", plankton=["Tyrannosaurus", "Triceratops", "Velociraptor", "Stegosaurus", "Brachiosaurus", "Spinosaurus"],
    alias={"T. rex": "Tyrannosaurus", "T rex": "Tyrannosaurus", "Trex": "Tyrannosaurus", "Tyrannosaurus rex": "Tyrannosaurus", "Raptor": "Velociraptor", "Brontosaur": "Brontosaurus"},
    clever=["Parasaurolophus"],
    gem={"Irritator": "Named for the frustration of scientists who found its skull had been faked up by fossil dealers."})
add("n-dog", "Name a dog breed", lambda: items("?item wdt:P31 wd:Q39367 .", min_sl=1, tag="dogs"), fam="mix",
    plankton=["Labrador Retriever", "German Shepherd", "Golden Retriever", "Poodle", "Bulldog", "Beagle", "Chihuahua"],
    drop=["Dingo"], alias={"Lab": "Labrador Retriever", "Labrador": "Labrador Retriever", "Husky": "Siberian Husky", "Yorkie": "Yorkshire Terrier", "Doxie": "Dachshund", "Golden": "Golden Retriever", "Corgi": "Pembroke Welsh Corgi"},
    clever=["Xoloitzcuintle"],
    gem={"Lagotto Romagnolo": "An Italian water dog that's now the go-to breed for sniffing out truffles."})
add("n-cat", "Name a cat breed", lambda: items("?item wdt:P31 wd:Q43577 .", tag="cats"), fam="mix",
    plankton=["Siamese", "Persian cat", "Maine Coon", "Bengal cat", "Sphynx"], drop=["Mixed breed cat"],
    gem={"Turkish Van": "Nicknamed the swimming cat, it's unusually fond of water."})
add("n-shark", "Name a type of shark", lambda: taxon("Q7372", min_sl=2), fam="mix",
    plankton=["Great white shark", "Hammerhead shark", "Tiger shark", "Whale shark", "Bull shark"], clever=["Goblin shark", "Megalodon"],
    add=[("Hammerhead shark", ["hammerhead"]), ("Megalodon", ["otodus megalodon"])],
    gem={"Greenland shark": "May live 400 years or more, longer than any other known vertebrate."})
add("n-whale", "Name a whale, dolphin or porpoise", lambda: taxon("Q160", min_sl=3), fam="mix",
    plankton=["Blue whale", "Orca", "Humpback whale", "Bottlenose dolphin"], clever=["Narwhal"],
    alias={"Killer whale": "Orca"}, add=["Beluga whale", ("Sperm whale", ["cachalot"])],
    gem={"Vaquita": "The rarest marine mammal on Earth: only a handful survive in Mexico's Gulf of California."})
add("n-owl", "Name a type of owl", lambda: taxon("Q25222", min_sl=3), fam="mix",
    plankton=["Barn owl", "Snowy owl", "Great horned owl"],
    gem={"Burrowing owl": "Lives underground, and its chicks hiss like a rattlesnake to scare off intruders."})
add("n-parrot", "Name a parrot", lambda: taxon("Q31431", min_sl=3), fam="mix",
    add=[("Macaw", []), ("Cockatoo", []), ("Parakeet", []), ("Lovebird", []), ("Cockatiel", []), ("Lorikeet", []), ("Conure", []), ("Budgerigar", ["budgie"]), ("African grey parrot", ["african grey"])],
    plankton=["Macaw", "Cockatoo", "Parakeet", "Budgerigar"], schooler=["Lovebird", "Cockatiel", "African grey parrot", "Lorikeet", "Conure"], clever=["Kakapo"],
    gem={"Kea": "A New Zealand mountain parrot notorious for pulling cars apart."})
add("n-horse", "Name a horse breed", lambda: items("?item wdt:P31 wd:Q1160573 .", min_sl=2, tag="horses"), fam="mix",
    plankton=["Arabian horse", "Thoroughbred", "Clydesdale horse", "Mustang"], clever=["Akhal-Teke"],
    gem={"Falabella": "One of the world's smallest horse breeds, often under 80 cm tall."})
add("n-wildcat", "Name a species of wild cat", lambda: taxon("Q25265", min_sl=3), fam="mix",
    plankton=["Lion", "Tiger", "Cheetah", "Leopard", "Jaguar"], add=["Puma", ("Bobcat", []), ("Lynx", [])], alias={"Cougar": "Cougar", "Mountain lion": "Cougar"},
    drop=["Cat", "Felis"], clever=["Ocelot"],
    gem={"Pallas's cat": "A fluffy, permanently grumpy-looking cat of the Central Asian steppes."})
add("n-primate", "Name a monkey or ape", lambda: taxon("Q7380", min_sl=4), fam="mix",
    add=["Gorilla", "Chimpanzee", "Orangutan", "Baboon", "Gibbon", "Macaque", "Capuchin monkey", "Spider monkey", "Howler monkey", "Marmoset", "Mandrill", "Tamarin", "Bonobo", "Lemur"],
    drop=["Human", "Homo"], plankton=["Gorilla", "Chimpanzee", "Orangutan", "Baboon"], clever=["Aye-aye"],
    gem={"Proboscis monkey": "Males grow a huge, dangling nose that makes their calls louder."})
add("n-snake", "Name a snake", lambda: wlist("List of snakes by common name", "li"), fam="mix",
    add=["Cobra", "Python", "Rattlesnake", "Anaconda", "Boa", "Viper", "Mamba", "Garter snake", "Copperhead", "Cottonmouth", "Adder", "Coral snake", "Corn snake", "King cobra", "Black mamba", "Taipan", "Kingsnake", "Sea snake"],
    plankton=["Cobra", "Python", "Rattlesnake", "Anaconda"], schooler=["Boa", "Viper", "Garter snake", "Black mamba", "King cobra"], clever=["Inland taipan"],
    gem={"Gaboon viper": "Has the longest fangs of any snake, up to about 5 cm."})
add("n-raptor", "Name a bird of prey that isn't an owl",
    lambda: merged(taxon("Q21736", min_sl=4), taxon("Q25370", min_sl=4)), fam="mix",
    add=["Eagle", "Hawk", "Falcon", "Vulture", "Kite", "Buzzard", "Osprey", "Kestrel", "Condor", "Harrier", "Goshawk", "Sparrowhawk"],
    plankton=["Bald eagle", "Eagle", "Hawk", "Falcon", "Golden eagle"], schooler=["Peregrine falcon", "Osprey", "Vulture", "Red-tailed hawk", "Kestrel", "Condor"], clever=["Harpy eagle"],
    gem={"Secretarybird": "Hunts on foot and stomps snakes to death with its long legs."})
add("n-marsupial", "Name a marsupial", lambda: taxon("Q25336", min_sl=4), fam="mix",
    add=["Kangaroo", "Wallaby", "Opossum", "Possum", "Wombat", "Koala", "Bandicoot", "Sugar glider", "Tasmanian devil", "Quoll", "Bilby", "Numbat", "Quokka", "Tasmanian tiger"],
    plankton=["Kangaroo", "Koala", "Opossum", "Wombat"], schooler=["Wallaby", "Tasmanian devil", "Possum", "Sugar glider"], clever=["Quokka"],
    gem={"Numbat": "A termite specialist that can eat around 20,000 termites a day."})
add("n-rodent", "Name a rodent", lambda: taxon("Q10850", min_sl=6), fam="mix",
    add=["Mouse", "Rat", "Squirrel", "Hamster", "Gerbil", "Guinea pig", "Beaver", "Chipmunk", "Porcupine", "Chinchilla", "Capybara", "Lemming", "Vole", "Groundhog", "Marmot", "Prairie dog", "Dormouse", "Jerboa", "Muskrat", "Gopher", "Mole-rat"],
    drop=["House mouse", "Brown rat"], plankton=["Mouse", "Rat", "Squirrel", "Hamster", "Beaver"], schooler=["Guinea pig", "Gerbil", "Chipmunk", "Porcupine", "Chinchilla", "Groundhog"], clever=["Capybara"],
    gem={"Naked mole-rat": "Barely ages, rarely gets cancer, and can survive 18 minutes without oxygen."})
add("n-penguin", "Name a penguin species", lambda: taxon("Q9147", min_sl=3), fam="mix",
    plankton=["Emperor penguin", "King penguin"], clever=["Macaroni penguin"],
    gem={"Little penguin": "The smallest penguin, about 30 cm tall. Some Australians call it the fairy penguin."})
add("n-chicken", "Name a breed of chicken", lambda: items("?item wdt:P31 wd:Q15304943 .", tag="chicken"), fam="mix",
    plankton=["Rhode Island Red", "Silkie", "Leghorn", "Plymouth Rock"],
    gem={"Ayam Cemani": "Black all the way through: feathers, skin, comb and even its bones."})
add("n-frog", "Name a frog or toad", lambda: taxon("Q53636", min_sl=8), fam="mix",
    add=["Tree frog", "Poison dart frog", "Cane toad", "Glass frog", "Toad", "Horned frog", "Spring peeper", "Goliath frog", "Common frog", "Natterjack toad"],
    plankton=["American bullfrog", "Tree frog", "Poison dart frog", "Toad", "Cane toad"],
    gem={"Glass frog": "Its belly skin is see-through: you can watch its heart beat."})
add("n-deer", "Name a member of the deer family", lambda: taxon("Q23390", min_sl=4), fam="mix",
    add=["Moose", "Elk", "Reindeer", "Caribou", "Moose", "Fallow deer", "Red deer", "Roe deer", "Muntjac", "White-tailed deer", "Mule deer", "Sika deer", "Chital"],
    plankton=["Moose", "Elk", "Reindeer", "White-tailed deer"], clever=["Muntjac"],
    gem={"Pudu": "The world's smallest deer: about knee-high to an adult."})
add("n-cattle", "Name a breed of cattle", lambda: items("?item wdt:P31 wd:Q12045585 .", min_sl=2, tag="cattle"), fam="mix",
    plankton=["Aberdeen Angus", "Holstein", "Hereford", "Jersey cattle", "Texas Longhorn"], alias={"Angus": "Aberdeen Angus", "Black Angus": "Aberdeen Angus", "Jersey": "Jersey cattle", "Hereford cattle": "Hereford", "Longhorn": "Texas Longhorn"},
    gem={"Highland cattle": "Scotland's shaggy, long-horned cows. A herd is traditionally called a fold."})
add("n-duck", "Name a duck, goose or swan", lambda: taxon("Q7556", min_sl=5), fam="mix",
    add=["Duck", "Goose", "Swan", "Teal", "Wigeon", "Eider", "Merganser", "Scaup", "Shelduck", "Pintail"],
    plankton=["Mallard", "Canada goose", "Mute swan", "Duck", "Goose", "Swan"], clever=["Mandarin duck"],
    gem={"Common eider": "Its soft down is collected from nests to stuff eiderdown quilts."})
add("n-bird", "Name a bird", lambda: wlist("List of birds by common name", "li"), fam="mix",
    add=["Eagle", "Hawk", "Owl", "Parrot", "Penguin", "Robin", "Crow", "Sparrow", "Pigeon", "Dove", "Duck", "Goose", "Swan", "Flamingo", "Ostrich", "Emu", "Kiwi", "Peacock", "Hummingbird", "Woodpecker", "Seagull", "Pelican", "Stork", "Heron", "Toucan", "Cardinal", "Blue jay", "Finch", "Canary", "Falcon", "Vulture", "Turkey", "Chicken", "Albatross", "Puffin", "Magpie", "Raven", "Starling", "Wren", "Swallow", "Kingfisher", "Crane", "Owl", "Parakeet", "Macaw", "Cockatoo", "Condor", "Pheasant", "Quail", "Dodo", "Cuckoo", "Nightingale", "Lark", "Blackbird", "Oriole", "Warbler", "Tit", "Kookaburra", "Cassowary", "Roadrunner", "Ibis", "Egret", "Cormorant", "Loon", "Grouse", "Partridge"],
    added_rank=0.6, plankton=["Eagle", "Robin", "Owl", "Penguin", "Parrot", "Crow", "Pigeon"], clever=["Dodo"],
    gem={"Shoebill": "A huge, prehistoric-looking stork relative with a bill shaped like a clog."})
add("n-butterfly", "Name a butterfly", lambda: taxon("Q756153", min_sl=6), fam="mix",
    add=["Swallowtail", "Monarch butterfly", "Painted lady", "Red admiral", "Cabbage white", "Blue morpho", "Skipper", "Fritillary", "Hairstreak", "Copper", "Peacock butterfly", "Birdwing", "Glasswing butterfly"],
    plankton=["Monarch butterfly", "Swallowtail", "Painted lady"], clever=["Blue morpho"],
    gem={"Glasswing butterfly": "Its wings are clear like glass, so you can see right through them."})
add("n-myth", "Name a mythical creature", lambda: items("?item wdt:P31/wdt:P279* wd:Q2239243 .", min_sl=12, tag="myth"), fam="mix",
    add=["Dragon", "Unicorn", "Phoenix", "Mermaid", "Griffin", "Centaur", "Pegasus", "Kraken", "Yeti", "Bigfoot", "Minotaur", "Cyclops", "Hydra", "Medusa", "Werewolf", "Vampire", "Fairy", "Goblin", "Troll", "Basilisk", "Chimera", "Sphinx", "Leprechaun", "Loch Ness Monster", "Chupacabra", "Banshee", "Gargoyle", "Kitsune", "Manticore", "Wendigo", "Kelpie", "Selkie", "Cerberus"],
    plankton=["Dragon", "Unicorn", "Phoenix", "Mermaid"], schooler=["Griffin", "Centaur", "Pegasus", "Yeti", "Bigfoot", "Kraken"], clever=["Chupacabra"],
    gem={"Kelpie": "A Scottish water spirit that appears as a horse and drags riders into the loch."})
add("n-gem", "Name a gemstone", lambda: merged(items("?item wdt:P31/wdt:P279* wd:Q83437 .", min_sl=5, tag="gem1"), items("?item wdt:P279+ wd:Q83437 .", min_sl=5, tag="gem2")),
    fam="mix", plankton=["Diamond", "Ruby", "Emerald", "Sapphire"], schooler=["Amethyst", "Opal", "Topaz", "Pearl", "Jade", "Garnet"], drop=["Gemstone"],
    add=["Diamond", "Ruby", "Sapphire", "Emerald", "Opal", "Topaz", "Garnet", "Amethyst", "Pearl", "Jade", "Turquoise", "Peridot", "Aquamarine",
         "Tourmaline", "Citrine", "Onyx", "Moonstone", "Lapis lazuli", "Tanzanite", "Alexandrite", "Agate", "Jasper", "Spinel", "Zircon", "Amber",
         "Coral", "Obsidian", "Malachite", "Morganite", "Kunzite", "Bloodstone", "Carnelian", "Chrysoberyl", "Beryl", "Quartz", "Rose quartz",
         "Smoky quartz", "Labradorite", "Sunstone", "Iolite", "Tiger's eye", "Fluorite", "Rhodonite", "Sodalite", "Chalcedony", "Andalusite",
         "Benitoite", "Taaffeite", "Painite", "Red beryl", "Jadeite", "Nephrite", "Larimar", "Moldavite", "Ammolite", "Heliodor", "Demantoid",
         "Tsavorite", "Chrysoprase", "Rhodolite", "Hiddenite", "Sphene", "Kyanite", "Apatite", "Amazonite", "Aventurine", "Jet"], added_rank=0.5,
    gem={"Alexandrite": "Changes colour from green in daylight to red under lamplight."})
add("n-rock", "Name a type of rock", lambda: items("?item wdt:P279+ wd:Q8063 .", min_sl=12, tag="rocks"), fam="mix",
    plankton=["Granite", "Basalt", "Marble", "Limestone", "Sandstone"], schooler=["Obsidian", "Slate", "Pumice", "Shale", "Quartzite"],
    gem={"Pumice": "So full of gas bubbles it can float on water."})

# =====================================================================  WORDS (dictionary + familiarity database)
WK = dict(kind="words")
add("w-ology", "Name a word ending in -OLOGY", lambda: words(W.ending("ology")), **WK, clever=["Ornithology"], add=["oology"],
    gem={"Oology": "The study of birds' eggs. Short, odd, and real."})
add("w-palindrome", "Name a word that's spelled the same backwards (like LEVEL)", lambda: words(W.palindromes()), **WK, drop=["level"],
    clever=["racecar"], add=["racecar", "tattarrattat"],
    gem={"tattarrattat": "Coined by James Joyce in Ulysses: the longest palindrome in the Oxford English Dictionary."})
add("w-aeiou", "Name a word that contains all five vowels (A, E, I, O and U)", lambda: words(W.all_vowels()), **WK, clever=["facetious"],
    gem={"sequoia": "Just 7 letters, yet it holds all five vowels."})
add("w-qnou", "Name a word with a Q that isn't followed by a U", lambda: words(W.q_no_u()), **WK, add=["iraqi", "burqa", "qatari", "qigong", "niqab", "qi"],
    clever=["qi"], gem={"qanat": "An ancient underground channel that carries water from hills to farms."})
add("w-doubles", "Name a word with two different sets of double letters (like COFFEE)", lambda: words(W.two_doubles()), **WK, drop=["coffee"],
    clever=["bookkeeper"], gem={"woolly": "Two doubles back to back (OO, LL): a 6-letter word that's two-thirds pairs."})
add("w-cat", "Name a word that rhymes with CAT", lambda: words(W.rhymes("cat")), **WK,
    gem={"thermostat": "A long rhyme for a short word."})
add("w-moon", "Name a word that rhymes with MOON", lambda: words(W.rhymes("moon")), **WK, add=["macaroon"],
    gem={"macaroon": "A sweet, three-syllable rhyme."})
add("w-zz", "Name a word containing ZZ", lambda: words(W.containing("zz")), **WK, clever=["pizzazz"], add=["pizzazz"],
    gem={"mozzarella": "Italian for a little 'cut' cheese, and two Zs in a row."})
add("w-fire", "Name a word containing FIRE (like CAMPFIRE)", lambda: words(W.containing("fire", 5)), **WK, drop=["fires", "fired"],
    gem={"spitfire": "A fiery person, and a famous WWII fighter plane."})
add("w-novowel", "Name a word with no A, E, I, O or U", lambda: words(W.no_vowels()), **WK, clever=["rhythm"], add=["crwth", "cwm"],
    gem={"crwth": "An ancient Welsh lyre, spelled with no vowels at all (W counts as one in Welsh)."})
add("w-x", "Name a word that starts with X", lambda: words(W.starting("x")), **WK, clever=["xylophone"],
    gem={"xenial": "Kind and hospitable to guests, from the Greek 'xenos', stranger."})
add("w-reverse", "Name a word that spells a different word backwards (like STRESSED → DESSERTS)", lambda: words(W.reversals_known()), **WK,
    drop=["stressed", "desserts"], clever=["drawer"],
    gem={"diaper": "Backwards it's REPAID."})
add("w-alpha", "Name a word with 5+ letters whose letters are in alphabetical order (like FIRST)", lambda: words(W.alphabetical(5)), **WK,
    drop=["first"], clever=["almost"], gem={"chintz": "Six letters, all in alphabetical order."})
add("w-oo", "Name a word ending in OO", lambda: words(W.ending("oo", 4)), **WK, clever=["didgeridoo"],
    gem={"hullabaloo": "A noisy commotion, and a joy to say."})
add("w-japanese", "Name an English word that came from Japanese", lambda: words(W.loanwords("List of English words of Japanese origin")), **WK,
    drop=["ahegao", "hentai", "bukkake"], add=["tsunami", "karaoke", "emoji", "sushi", "anime", "tycoon", "honcho", "origami", "karate", "ninja", "samurai", "manga", "ramen", "tofu", "typhoon", "haiku", "futon", "bonsai", "kimono", "wasabi", "teriyaki", "tempura", "judo", "sudoku", "zen", "geisha", "sake", "umami", "matcha", "kawaii", "edamame", "skosh"],
    clever=["tycoon"], gem={"honcho": "Means 'squad leader' in Japanese; US soldiers brought it home after the Korean War."})
add("w-hindi", "Name an English word that came from Hindi or Urdu", lambda: words(W.loanwords("List of English words of Hindi or Urdu origin")), **WK,
    add=["shampoo", "jungle", "bungalow", "pajamas", "loot", "thug", "guru", "karma", "avatar", "pundit", "bangle", "cot", "chutney", "khaki", "cushy", "dinghy", "juggernaut", "verandah", "bandana", "yoga", "curry", "chit", "mantra", "nirvana", "cheetah", "punch", "dungarees", "pashmina", "chai", "bazaar"],
    clever=["shampoo"], gem={"cushy": "From Hindi 'khush', meaning pleasant. Picked up by British soldiers in India."})
add("w-spanish", "Name an English word that came from Spanish", lambda: words(W.loanwords("List of English words of Spanish origin")), **WK,
    add=["mosquito", "tornado", "canyon", "rodeo", "patio", "cafeteria", "tornado", "guerrilla", "alligator", "cockroach", "lasso", "ranch", "mustang", "stampede", "breeze", "hurricane", "tomato", "chocolate", "vanilla", "cargo", "macho", "embargo", "plaza", "siesta", "fiesta", "salsa", "burrito", "taco", "nacho", "guacamole", "avocado", "potato", "barbecue", "savvy", "armada", "renegade", "bonanza", "desperado"],
    clever=["siesta"], gem={"cockroach": "From Spanish 'cucaracha', bent by English speakers into 'cock' + 'roach'."})
add("w-ghf", "Name a word where GH sounds like F", lambda: words(W.gh_as_f()), **WK, clever=["laugh"],
    gem={"draught": "British spelling, rhymes with 'craft'."})
add("w-silentk", "Name a word that starts with a silent K", lambda: words(W.silent_k()), **WK, clever=["knight"],
    gem={"knapsack": "From the Low German 'knappen', to bite: originally a bag for snacks."})
add("w-phobia", "Name a phobia", lambda: items("{ ?item wdt:P31/wdt:P279* wd:Q175854 } UNION { ?item wdt:P279+ wd:Q175854 }", min_sl=3, tag="phobia"),
    fam="mix", plankton=["Arachnophobia", "Claustrophobia", "Acrophobia"], clever=["Hippopotomonstrosesquipedaliophobia"],
    add=[("Hippopotomonstrosesquipedaliophobia", ["fear of long words", "Hippopotomonstrosesquippedaliophobia"])], drop=["Phobia"],
    gem={"Nomophobia": "Fear of being without your phone: short for 'no-mobile-phone phobia'."})
add("w-catin", "Name a word containing CAT (like LOCATION)", lambda: words(W.containing("cat", 5)), **WK, drop=["location"],
    clever=["catastrophe"], gem={"scatterbrain": "A word you can lose a CAT inside."})
add("w-graphy", "Name a word ending in -GRAPHY", lambda: words(W.ending("graphy")), **WK, clever=["calligraphy"],
    gem={"orthography": "The art of correct spelling, fittingly a hard word to spell."})
add("w-xy", "Name a word containing XY (like OXYGEN)", lambda: words(W.containing("xy", 3)), **WK, drop=["oxygen"],
    gem={"oxymoron": "From Greek for 'sharp-dull': itself a tiny oxymoron."})
add("w-ium", "Name a word ending in -IUM", lambda: words(W.ending("ium", 5)), **WK, clever=["delirium"],
    gem={"pandemonium": "Coined by John Milton in Paradise Lost as the capital of Hell."})

add("w-ough", "Name a word containing OUGH (like THOUGH)", lambda: words(W.ough()), **WK, drop=["though"],
    gem={"hiccough": "An old spelling of hiccup, and it's pronounced the same way."})

# =====================================================================  POP CULTURE
add("p-pixar", "Name a Pixar movie", lambda: items(film("?item wdt:P272 wd:Q127552 ."), tag="pixar"), fam="sl",
    plankton=["Toy Story", "Finding Nemo", "Cars", "Up", "Inside Out"],
    gem={"Onward": "Pixar's 2020 elf road-trip, released days before cinemas shut for the pandemic."})
add("p-disney", "Name a Walt Disney Animation Studios movie",
    lambda: items(film("?item wdt:P272 ?c . VALUES ?c { wd:Q1047410 wd:Q7414 wd:Q191224 } ?item wdt:P364 ?lang ."), min_sl=8, tag="disneyfilms"),
    fam="sl", plankton=["Frozen", "The Lion King", "Moana", "Aladdin", "Snow White and the Seven Dwarfs"],
    gem={"Bolt": "A 2008 hit about a dog who thinks his TV superpowers are real."})
add("p-bestpic", "Name a movie that won the Oscar for Best Picture", lambda: items(film("?item wdt:P166 wd:Q102427 ."), tag="bestpic"), fam="sl",
    plankton=["Titanic", "The Godfather", "Forrest Gump", "Casablanca"],
    gem={"Wings": "The very first Best Picture winner (1929), a silent film about WWI fighter pilots."})
add("p-tswift", "Name a Taylor Swift song", lambda: items(songs("Q26876"), tag="tswift"), fam="sl", rel_re=SONG_REL,
    plankton=["Shake It Off", "Love Story", "Blank Space", "Anti-Hero"], clever=["All Too Well"],
    gem={"The Last Great American Dynasty": "Tells the true story of Rebekah Harkness, the previous owner of Swift's Rhode Island house."})
add("p-beatles", "Name a Beatles song", lambda: items(songs("Q1299"), tag="beatles"), fam="sl", rel_re=SONG_REL, split=" / ",
    plankton=["Hey Jude", "Yesterday", "Let It Be", "Here Comes the Sun", "Yellow Submarine"], clever=["Eleanor Rigby"],
    gem={"Octopus's Garden": "One of only two Beatles songs written solely by Ringo Starr."})
add("p-ghibli", "Name a Studio Ghibli movie", lambda: items(film("?item wdt:P272 wd:Q182950 ."), min_sl=5, tag="ghibli"), fam="sl",
    plankton=["Spirited Away", "My Neighbor Totoro", "Howl's Moving Castle"],
    gem={"Porco Rosso": "A WWI flying ace who has been cursed to look like a pig."})
add("p-mcu", "Name a Marvel Cinematic Universe movie",
    lambda: items(film("?item wdt:P179|wdt:P8345|wdt:P1434 ?x . VALUES ?x { wd:Q642878 wd:Q931597 }"), min_sl=10, tag="mcu"), fam="sl",
    plankton=["Iron Man", "The Avengers", "Avengers: Endgame", "Black Panther"],
    gem={"Shang-Chi and the Legend of the Ten Rings": "The first MCU film with an Asian lead, and a bus fight to remember."})
add("p-pokemon", "Name a Pokémon", lambda: items("?item wdt:P31/wdt:P279 wd:Q3966183 .", tag="pokemon"), fam="mix",
    plankton=["Pikachu", "Charizard", "Bulbasaur", "Squirtle", "Eevee", "Mewtwo"], clever=["Magikarp", "Ditto"],
    gem={"Wobbuffet": "Team Rocket's accidental Pokémon, which answers everything with its own name."})
add("p-hp", "Name a Harry Potter character",
    lambda: items("{ ?item wdt:P1080 wd:Q5410773 } UNION { ?item wdt:P1441 ?w . ?w wdt:P179 wd:Q8337 } ?item wdt:P31/wdt:P279* wd:Q95074 .", min_sl=3, tag="hpchars"),
    fam="mix", plankton=["Harry Potter", "Hermione Granger", "Ron Weasley", "Albus Dumbledore", "Lord Voldemort"], people=True,
    gem={"Peeves": "The poltergeist was cut from the films, so only readers know him."})
add("p-simpsons", "Name a Simpsons character", lambda: items("?item wdt:P1441 wd:Q886 ; wdt:P31/wdt:P279* wd:Q95074 .", min_sl=2, tag="simpsons"),
    fam="mix", plankton=["Homer Simpson", "Bart Simpson", "Marge Simpson", "Lisa Simpson"], people=True,
    gem={"Hans Moleman": "Springfield's unluckiest resident, who has 'died' many times."})
add("p-starwars", "Name a Star Wars character",
    lambda: items("{ ?item wdt:P1080 wd:Q19786052 } UNION { ?item wdt:P8345 wd:Q462 } ?item wdt:P31/wdt:P279* wd:Q95074 .", min_sl=5, tag="swchars"),
    fam="mix", plankton=["Darth Vader", "Luke Skywalker", "Han Solo", "Yoda", "Princess Leia"], people=True,
    gem={"Admiral Ackbar": "'It's a trap!': one line, and a meme for decades."})
add("p-mario", "Name a character from the Super Mario games", lambda: items("?item wdt:P31 wd:Q33093124 .", tag="mario"), fam="mix",
    plankton=["Mario", "Luigi", "Princess Peach", "Bowser", "Yoshi", "Toad"],
    gem={"Lakitu": "The turtle on a cloud who throws Spinies, and films your races in Mario Kart."})
add("p-console", "Name a video game console", lambda: items("?item wdt:P31/wdt:P279* wd:Q8076 .", min_sl=6, tag="consoles"), fam="mix",
    plankton=["PlayStation", "Xbox", "Nintendo Switch", "Wii", "PlayStation 2"],
    gem={"Virtual Boy": "Nintendo's red-and-black 3D headset of 1995, a famous flop."})
add("p-board", "Name a board game", lambda: items("?item wdt:P31/wdt:P279* wd:Q131436 .", min_sl=6, tag="boardgames"), fam="mix",
    plankton=["Monopoly", "Chess", "Scrabble", "Checkers", "Clue"], alias={"Draughts": "Checkers", "Cluedo": "Clue"},
    gem={"Mouse Trap": "A board game that's really an excuse to build a Rube Goldberg machine."})
add("p-cards", "Name a card game", lambda: items("?item wdt:P31/wdt:P279* wd:Q142714 .", min_sl=6, tag="cardgames"), fam="mix",
    plankton=["Poker", "Uno", "Solitaire", "Go Fish", "Blackjack"], clever=["Canasta"],
    gem={"Egyptian Ratscrew": "A slapping card game: hit the pile first when a pair appears."})
add("p-spongebob", "Name a SpongeBob SquarePants character", lambda: items("{ ?item wdt:P1441 wd:Q83279 } UNION { ?item wdt:P8345 wd:Q83279 } ?item wdt:P31/wdt:P279* wd:Q95074 .", tag="sponge"),
    fam="mix", plankton=["SpongeBob SquarePants", "Patrick Star", "Squidward Tentacles", "Mr. Krabs"],
    add=["Gary the Snail", "Plankton", "Sandy Cheeks", "Mrs. Puff", "Pearl Krabs", "Larry the Lobster", "Mermaid Man", "Barnacle Boy", "Flying Dutchman", "Squilliam Fancyson", "Bubble Bass", "Karen", "Patchy the Pirate", "King Neptune", "Man Ray", "DoodleBob", "Old Man Jenkins", "Fred"],
    gem={"DoodleBob": "The scribbled SpongeBob that Squidward's magic pencil brought to life. Me hoy minoy!"})
add("p-shakespeare", "Name a play by Shakespeare", lambda: items("?item wdt:P50 wd:Q692 ; wdt:P31/wdt:P279* wd:Q25379 .", tag="shakes"), fam="sl",
    plankton=["Romeo and Juliet", "Hamlet", "Macbeth", "Othello", "A Midsummer Night's Dream"], clever=["Titus Andronicus"],
    gem={"The Winter's Tale": "Contains the most famous stage direction ever: 'Exit, pursued by a bear.'"})
add("p-dahl", "Name a Roald Dahl book", lambda: items("?item wdt:P50 wd:Q25161 ; wdt:P31/wdt:P279* wd:Q7725634 .", tag="dahl"), fam="sl",
    plankton=["Charlie and the Chocolate Factory", "Matilda", "The BFG", "James and the Giant Peach"],
    gem={"Esio Trot": "Its title is 'tortoise' backwards, sort of."})
add("p-mj", "Name a Michael Jackson song", lambda: items(songs("Q2831"), tag="mj"), fam="sl", rel_re=SONG_REL,
    plankton=["Thriller", "Billie Jean", "Beat It", "Smooth Criminal", "Man in the Mirror"],
    gem={"Leave Me Alone": "Its video won a Grammy and parodied the tabloid stories about him."})
add("p-musical", "Name a stage musical", lambda: items("?item wdt:P31 wd:Q2743 .", min_sl=6, tag="musicals"), fam="mix",
    plankton=["Hamilton", "The Phantom of the Opera", "Les Misérables", "Wicked", "The Lion King", "Cats"],
    gem={"Starlight Express": "Andrew Lloyd Webber's musical with the whole cast on roller skates."})
add("p-sitcom", "Name an American sitcom", lambda: items("?item wdt:P136 wd:Q170238 ; wdt:P495 wd:Q30 ; wdt:P31/wdt:P279* wd:Q5398426 .", min_sl=12, tag="sitcoms"),
    fam="sl", plankton=["Friends", "The Office", "Seinfeld", "The Big Bang Theory", "How I Met Your Mother"],
    gem={"Malcolm in the Middle": "The show that made Bryan Cranston famous before Breaking Bad."})
add("p-avengers", "Name a member of the Avengers (comics or films)", lambda: items("?item wdt:P463 wd:Q322646 .", min_sl=3, tag="avengers"),
    fam="sl", plankton=["Iron Man", "Captain America", "Thor", "Hulk", "Black Widow", "Spider-Man"],
    gem={"Squirrel Girl": "Marvel says she's 'unbeatable': she has defeated Doctor Doom and Thanos."})
add("p-minecraft", "Name a Minecraft mob", lambda: items("?item wdt:P31/wdt:P279* wd:Q113904998 .", tag="mcmobs"), fam="mix",
    add=["Creeper", "Zombie", "Skeleton", "Enderman", "Spider", "Villager", "Pig", "Cow", "Sheep", "Chicken", "Wolf", "Ender Dragon", "Wither", "Ghast", "Blaze", "Slime", "Witch", "Iron Golem", "Axolotl", "Warden", "Piglin", "Allay", "Sniffer", "Camel", "Bee", "Phantom", "Drowned", "Husk", "Guardian", "Elder Guardian", "Shulker", "Evoker", "Vex", "Pillager", "Ravager", "Hoglin", "Strider", "Llama", "Panda", "Fox", "Frog", "Goat", "Squid", "Glow Squid", "Turtle", "Dolphin", "Parrot", "Ocelot", "Cat", "Horse", "Donkey", "Mule", "Rabbit", "Bat", "Polar bear", "Silverfish", "Endermite", "Magma Cube", "Zoglin", "Wandering Trader", "Breeze", "Armadillo", "Bogged", "Mooshroom", "Snow Golem", "Stray", "Cave Spider", "Zombie Villager", "Vindicator", "Tadpole", "Trader Llama", "Skeleton Horse", "Zombified Piglin", "Piglin Brute", "Creaking"],
    added_rank=0.5, plankton=["Creeper", "Zombie", "Skeleton", "Enderman"], schooler=["Spider", "Villager", "Pig", "Cow", "Ender Dragon", "Wither", "Ghast", "Iron Golem", "Warden"],
    gem={"Sniffer": "Won the 2022 mob vote. It digs up ancient seeds that grow plants found nowhere else."})
add("p-anime", "Name an anime series", lambda: items("?item wdt:P31/wdt:P279* wd:Q63952888 .", min_sl=10, tag="anime"), fam="sl",
    plankton=["Naruto", "One Piece", "Dragon Ball Z", "Pokémon", "Attack on Titan"], alias={"Shingeki no Kyojin": "Attack on Titan", "AOT": "Attack on Titan", "DBZ": "Dragon Ball Z", "JJK": "Jujutsu Kaisen", "MHA": "My Hero Academia"},
    gem={"Mob Psycho 100": "By ONE, the creator of One-Punch Man: a psychic kid who just wants a normal life."})
add("p-bond", "Name a James Bond film", lambda: hand([
    "Dr. No", "From Russia with Love", "Goldfinger", "Thunderball", "You Only Live Twice", "On Her Majesty's Secret Service", "Diamonds Are Forever",
    "Live and Let Die", "The Man with the Golden Gun", "The Spy Who Loved Me", "Moonraker", "For Your Eyes Only", "Octopussy", "A View to a Kill",
    "The Living Daylights", "Licence to Kill", "GoldenEye", "Tomorrow Never Dies", "The World Is Not Enough", "Die Another Day", "Casino Royale",
    "Quantum of Solace", "Skyfall", "Spectre", "No Time to Die", "Never Say Never Again"]),
    enrich_titles=True, fam="zipf", plankton=["Goldfinger", "Skyfall", "Casino Royale", "Dr. No"], clever=["Octopussy"],
    gem={"Never Say Never Again": "The unofficial Bond: Sean Connery's 1983 comeback, made outside the main series."})

# =====================================================================  FOOD
add("f-cheese", "Name a cheese", lambda: merged(items("?item wdt:P279+ wd:Q10943 .", min_sl=3, tag="cheese1"), items("?item wdt:P31/wdt:P279* wd:Q10943 .", min_sl=3, tag="cheese2")),
    fam="mix", plankton=["Cheddar", "Mozzarella", "Brie", "Parmesan", "Swiss cheese"], schooler=["Gouda", "Feta", "Camembert", "Gruyère", "Provolone", "Ricotta", "Blue cheese", "American cheese", "Monterey Jack"],
    drop=["Cheese"], clever=["Casu marzu"],
    gem={"Halloumi": "A squeaky Cypriot cheese that's firm enough to grill without melting."})
add("f-pasta", "Name a pasta shape", lambda: merged(items("?item wdt:P279+ wd:Q178 .", min_sl=2, tag="pasta1"), items("?item wdt:P31/wdt:P279* wd:Q178 .", min_sl=2, tag="pasta2")),
    fam="mix", plankton=["Spaghetti", "Penne", "Macaroni", "Fettuccine", "Lasagna"], drop=["Pasta"], clever=["Orecchiette"],
    gem={"Radiatori": "Shaped like little radiators, invented in the 1960s."})
add("f-bread", "Name a type of bread", lambda: merged(items("?item wdt:P279+ wd:Q7802 .", min_sl=4, tag="bread1"), items("?item wdt:P31 wd:Q7802 .", min_sl=4, tag="bread2")),
    fam="mix", plankton=["Baguette", "Sourdough", "Bagel", "Croissant", "Pita"], drop=["Bread"],
    gem={"Pumpernickel": "Dense German rye bread baked low and slow for up to 24 hours."})
add("f-dumpling", "Name a type of dumpling", lambda: merged(items("?item wdt:P279+ wd:Q1854639 .", min_sl=2, tag="dump1"), items("?item wdt:P31/wdt:P279* wd:Q1854639 .", min_sl=2, tag="dump2")),
    fam="mix", plankton=["Gyoza", "Dim sum", "Ravioli", "Pierogi", "Wonton"], drop=["Dumpling"], clever=["Xiaolongbao"],
    gem={"Khinkali": "A twisted Georgian dumpling: you hold the knot, slurp the broth, and leave the knot."})
add("f-sandwich", "Name a type of sandwich", lambda: merged(items("?item wdt:P279+ wd:Q28803 .", min_sl=3, tag="sand1"), items("?item wdt:P31/wdt:P279* wd:Q28803 .", min_sl=3, tag="sand2")),
    fam="mix", plankton=["BLT", "Club sandwich", "Grilled cheese", "Hamburger", "Hot dog", "Sub"], drop=["Sandwich"],
    gem={"Fluffernutter": "Peanut butter and marshmallow fluff on white bread, a New England classic."})
add("f-fruit", "Name a fruit", lambda: wlist("List of culinary fruits", "td", drop=r"^(Common name|Name|Fruit)$"), fam="mix",
    add=["Banana", "Strawberry", "Blueberry", "Watermelon", "Pineapple", "Mango", "Peach", "Pear", "Cherry", "Grape", "Kiwi", "Lemon", "Orange", "Apple", "Plum", "Raspberry", "Coconut", "Papaya", "Pomegranate", "Lime"],
    plankton=["Apple", "Banana", "Orange", "Strawberry", "Grape"], clever=["Durian", "Dragon fruit"],
    gem={"Miracle fruit": "A West African berry that makes sour foods taste sweet for about an hour."})
add("f-veg", "Name a vegetable", lambda: wlist("List of vegetables", "td", drop=r"^(Vernacular name|Name)$"), fam="mix",
    add=[("Romanesco", ["Romanesco broccoli"]), "Carrot", "Broccoli", "Potato", "Tomato", "Lettuce", "Onion", "Spinach", "Cucumber", "Pepper", "Celery", "Corn", "Peas", "Cabbage", "Cauliflower", "Zucchini", "Eggplant", "Kale", "Asparagus", "Brussels sprout", "Green bean", "Radish", "Beet", "Turnip", "Squash", "Pumpkin", "Garlic", "Leek", "Artichoke", "Okra", "Parsnip"],
    plankton=["Carrot", "Broccoli", "Potato", "Lettuce", "Spinach"], clever=["Kohlrabi"],
    gem={"Romanesco": "A green cauliflower cousin that grows in a near-perfect fractal spiral."})
add("f-spice", "Name a herb or spice", lambda: wlist("List of culinary herbs and spices", "li"), fam="mix",
    add=["Salt", "Black pepper", "Cinnamon", "Basil", "Oregano", "Paprika", "Cumin", "Turmeric", "Ginger", "Garlic", "Nutmeg", "Rosemary", "Thyme", "Parsley", "Mint", "Saffron", "Vanilla", "Chili powder", "Cayenne pepper", "Cloves", "Dill", "Sage", "Coriander", "Cardamom", "Bay leaf"],
    drop=["Salt"], plankton=["Black pepper", "Cinnamon", "Basil", "Oregano", "Paprika"], clever=["Saffron"],
    gem={"Grains of paradise": "A peppery West African seed, once sold in Europe as a pepper substitute with a fancy name."})
add("f-apple", "Name a variety of apple", lambda: items("?item wdt:P31 wd:Q15731356 .", min_sl=1, tag="apples"), fam="mix",
    plankton=["Granny Smith", "Honeycrisp", "Gala", "Fuji", "Red Delicious"], clever=["Cosmic Crisp"],
    gem={"Cox's Orange Pippin": "England's classic apple, grown from a pip planted around 1830."})
add("f-coffee", "Name a coffee drink", lambda: merged(items("?item wdt:P279+ wd:Q8486 .", min_sl=4, tag="coffee1"), items("?item wdt:P31/wdt:P279* wd:Q37756327 .", min_sl=4, tag="coffee2")),
    fam="mix", plankton=["Latte", "Cappuccino", "Espresso", "Americano", "Mocha"], drop=["Coffee"],
    add=["Flat white", "Macchiato", "Cortado", "Affogato", "Iced coffee", "Cold brew", "Frappuccino", "Irish coffee", "Turkish coffee", "Red eye", "Ristretto", "Lungo", "Café au lait", "Vienna coffee", "Dalgona coffee", "Vietnamese iced coffee"],
    gem={"Affogato": "Not quite a drink: a scoop of gelato 'drowned' in a shot of espresso."})
add("f-dessert", "Name a dessert", lambda: items("{ ?item wdt:P279+ wd:Q182940 } UNION { ?item wdt:P31 wd:Q182940 }", min_sl=12, tag="desserts"), fam="mix",
    plankton=["Ice cream", "Cake", "Brownie", "Cheesecake", "Apple pie"], drop=["Dessert"], add=["Ice cream", "Cake", "Brownie", "Cheesecake", "Apple pie", "Cookie", "Pudding", "Tiramisu", "Crème brûlée"],
    gem={"Baked Alaska": "Ice cream inside hot, toasted meringue that somehow doesn't melt."})
add("f-soup", "Name a soup", lambda: items("{ ?item wdt:P279+ wd:Q41415 } UNION { ?item wdt:P31 wd:Q41415 }", min_sl=5, tag="soups"), fam="mix",
    plankton=["Chicken soup", "Tomato soup", "Minestrone", "Clam chowder", "French onion soup"], drop=["Soup"], clever=["Gazpacho"],
    gem={"Bird's nest soup": "Made from the hardened saliva nests of swiftlets."})
add("f-sauce", "Name a sauce", lambda: items("{ ?item wdt:P279+ wd:Q178359 } UNION { ?item wdt:P31 wd:Q178359 }", min_sl=6, tag="sauces"), fam="mix",
    plankton=["Ketchup", "Mayonnaise", "Barbecue sauce", "Soy sauce", "Mustard"], drop=["Sauce"], clever=["Worcestershire sauce"],
    gem={"Chimichurri": "Argentina's green steak sauce of parsley, garlic, oil and vinegar."})
add("f-cake", "Name a type of cake", lambda: items("{ ?item wdt:P279+ wd:Q13276 } UNION { ?item wdt:P31 wd:Q13276 }", min_sl=6, tag="cakes"), fam="mix",
    plankton=["Chocolate cake", "Cheesecake", "Carrot cake", "Red velvet cake", "Sponge cake"], drop=["Cake"],
    gem={"Baumkuchen": "The German 'tree cake', baked one thin layer at a time on a spit so it shows rings when sliced."})
add("f-choc", "Name a chocolate bar", lambda: items("{ ?item wdt:P279 wd:Q1361086 } UNION { ?item wdt:P31 wd:Q1361086 }", min_sl=2, tag="chocbars"), fam="mix",
    plankton=["Snickers", "Kit Kat", "Twix", "Milky Way", "Hershey bar"],
    add=["Snickers", "Kit Kat", "Twix", "Milky Way", "Hershey bar", "Mars", "Toblerone", "Butterfinger", "3 Musketeers", "Reese's", "Baby Ruth", "Crunch", "Kinder Bueno", "Aero", "Wispa", "Twirl", "Dairy Milk", "Galaxy", "Bounty", "Lion", "Yorkie", "PayDay", "Almond Joy", "Mounds", "100 Grand", "Heath", "Caramello", "Mr. Goodbar", "Oh Henry!", "Turtles", "Crunchie", "Double Decker", "Boost", "Picnic", "Topic", "Fry's Turkish Delight", "Ritter Sport", "Milka"],
    gem={"Fry's Chocolate Cream": "Launched in 1866, often called the world's first mass-produced chocolate bar."})
add("f-cereal", "Name a breakfast cereal", lambda: items("{ ?item wdt:P31/wdt:P279* wd:Q768267 } UNION { ?item wdt:P279+ wd:Q768267 }", min_sl=2, tag="cereal"), fam="mix",
    add=["Cheerios", "Frosted Flakes", "Corn Flakes", "Lucky Charms", "Froot Loops", "Cinnamon Toast Crunch", "Cap'n Crunch", "Rice Krispies", "Cocoa Puffs", "Honey Nut Cheerios", "Special K", "Raisin Bran", "Frosted Mini-Wheats", "Apple Jacks", "Trix", "Fruity Pebbles", "Cocoa Pebbles", "Golden Grahams", "Honey Bunches of Oats", "Wheaties", "Kix", "Chex", "Reese's Puffs", "Count Chocula", "Grape-Nuts", "Shredded Wheat", "Weetabix", "Coco Pops", "Crunchy Nut", "Life", "Corn Pops", "Golden Crisp", "Honey Smacks", "Cookie Crisp", "Franken Berry", "Boo Berry", "Oatmeal", "Granola", "Muesli", "Porridge"],
    added_rank=0.5, plankton=["Cheerios", "Frosted Flakes", "Lucky Charms", "Froot Loops", "Corn Flakes"], clever=["Grape-Nuts"],
    gem={"Boo Berry": "General Mills' blue, ghostly monster cereal, mostly sold around Halloween."})
add("f-fastfood", "Name a fast food chain", lambda: items("?item wdt:P31 wd:Q18509232 .", min_sl=4, tag="fastfood"), fam="mix",
    plankton=["McDonald's", "Burger King", "KFC", "Wendy's", "Taco Bell", "Subway"], alias={"Mickey D's": "McDonald's", "Maccas": "McDonald's"},
    add=["In-N-Out Burger", "Chick-fil-A", "Popeyes", "Five Guys", "Shake Shack", "Jack in the Box", "Sonic Drive-In", "Arby's", "Whataburger", "Carl's Jr.", "Hardee's", "White Castle", "Culver's", "Chipotle", "Panda Express", "Wingstop", "Del Taco", "Krystal", "Checkers", "Long John Silver's", "Raising Cane's", "Zaxby's", "Bojangles", "Church's Texas Chicken", "Dairy Queen", "Nando's", "Greggs", "Domino's", "Pizza Hut", "Little Caesars", "Papa John's", "Jollibee", "Tim Hortons", "Dunkin'", "Starbucks", "El Pollo Loco", "Steak 'n Shake", "Freddy's", "A&W"],
    gem={"Jollibee": "The Philippines' beloved chain, where fried chicken comes with sweet spaghetti."})
add("f-soda", "Name a soft drink", lambda: items("{ ?item wdt:P31/wdt:P279* wd:Q147538 } UNION { ?item wdt:P279+ wd:Q147538 }", min_sl=6, tag="sodas"), fam="mix",
    add=["Coca-Cola", "Pepsi", "Sprite", "Fanta", "Dr Pepper", "Mountain Dew", "7 Up", "Root beer", "Ginger ale", "Canada Dry", "A&W Root Beer", "Crush", "Sunkist", "Mug Root Beer", "Barq's", "Squirt", "Fresca", "Cream soda", "Irn-Bru", "Tango", "Big Red", "Faygo", "Jarritos", "Inca Kola", "Vimto", "Dr. Brown's", "RC Cola", "Shasta", "Sierra Mist", "Starry", "Surge", "Tab", "Moxie", "Sun Drop", "Cheerwine", "Mello Yello", "Orangina", "Schweppes", "Lilt", "Ramune", "Mirinda", "Diet Coke", "Coke Zero"],
    added_rank=0.55, plankton=["Coca-Cola", "Pepsi", "Sprite", "Dr Pepper", "Fanta"], alias={"Coke": "Coca-Cola", "Mtn Dew": "Mountain Dew", "7UP": "7 Up"}, clever=["Irn-Bru"],
    gem={"Inca Kola": "A golden, bubble-gum-ish Peruvian soda that outsold Coca-Cola in Peru."})
add("f-noodle", "Name a type of noodle", lambda: items("{ ?item wdt:P279+ wd:Q192874 } UNION { ?item wdt:P31 wd:Q192874 }", min_sl=4, tag="noodles"), fam="mix",
    plankton=["Ramen", "Udon", "Soba", "Lo mein", "Rice noodles"], drop=["Noodle"],
    gem={"Biangbiang noodles": "Wide Shaanxi noodles whose name is written with one of the most complex Chinese characters."})
add("f-cookie", "Name a type of cookie or biscuit", lambda: items("{ ?item wdt:P279+ wd:Q13266 } UNION { ?item wdt:P31 wd:Q13266 }", min_sl=4, tag="cookies"), fam="mix",
    plankton=["Chocolate chip cookie", "Oatmeal raisin cookie", "Snickerdoodle", "Sugar cookie", "Oreo"], drop=["Cookie"], add=["Oreo", "Fig Newton", "Girl Scout cookies", "Thin Mints"],
    gem={"Snickerdoodle": "Its silly name may come from the German 'Schneckennudeln', snail noodles."})
add("f-rice", "Name a rice dish", lambda: items("{ ?item wdt:P279+ wd:Q21976260 } UNION { ?item wdt:P31/wdt:P279* wd:Q21976260 }", min_sl=4, tag="rice"), fam="mix",
    plankton=["Fried rice", "Risotto", "Paella", "Sushi", "Biryani"], add=["Rice pudding", "Jambalaya", "Pilaf", "Jollof rice", "Congee", "Bibimbap", "Arancini", "Onigiri", "Dolma", "Gumbo"],
    gem={"Jollof rice": "Spicy tomato rice behind West Africa's friendly 'Jollof wars' between Nigeria and Ghana."})
add("f-potato", "Name a potato dish", lambda: items("{ ?item wdt:P279+ wd:Q10514020 } UNION { ?item wdt:P31/wdt:P279* wd:Q10514020 }", min_sl=3, tag="potato"), fam="mix",
    add=["French fries", "Mashed potatoes", "Baked potato", "Hash browns", "Potato chips", "Tater tots", "Potato salad", "Scalloped potatoes", "Gnocchi", "Latkes", "Poutine", "Rösti", "Shepherd's pie", "Potato wedges", "Curly fries", "Twice-baked potato", "Home fries", "Bubble and squeak", "Colcannon", "Pierogi", "Aloo gobi", "Patatas bravas", "Gratin dauphinois", "Duchess potatoes", "Hasselback potatoes", "Boxty", "Knish", "Samosa", "Vichyssoise"],
    added_rank=0.5, plankton=["French fries", "Mashed potatoes", "Baked potato", "Hash browns", "Potato chips"], clever=["Poutine"],
    gem={"Hasselback potatoes": "Sliced like an accordion and roasted, named after a Stockholm restaurant."})
add("f-citrus", "Name a citrus fruit", lambda: merged(taxon("Q81513", min_sl=3), items("?item wdt:P279+ wd:Q81513 .", min_sl=3, tag="citrus2")), fam="mix",
    add=["Orange", "Lemon", "Lime", "Grapefruit", "Tangerine", "Clementine", "Mandarin orange", "Kumquat", "Yuzu", "Pomelo", "Citron", "Blood orange", "Key lime", "Satsuma", "Bergamot orange", "Ugli fruit", "Meyer lemon", "Finger lime", "Calamansi", "Buddha's hand", "Kaffir lime", "Navel orange", "Tangelo", "Sudachi", "Dekopon"],
    added_rank=0.5, plankton=["Orange", "Lemon", "Lime", "Grapefruit"], clever=["Yuzu"], drop=["Citrus"],
    gem={"Buddha's hand": "A lemon-scented citron that grows in finger-like segments and has almost no pulp."})
add("f-nut", "Name a nut", lambda: wlist("List of culinary nuts", "li", drop=r"^(botanical nuts|Drupes|Gymnosperm|Angiosperm|Article|Read)$"), fam="mix",
    add=["Almond", "Walnut", "Cashew", "Pecan", "Pistachio", "Hazelnut", "Macadamia", "Brazil nut", "Peanut", "Chestnut", "Pine nut", "Acorn", "Coconut"],
    plankton=["Peanut", "Almond", "Walnut", "Cashew"], clever=["Macadamia"],
    gem={"Kola nut": "A caffeine-rich West African nut that gave cola drinks their name."})
add("f-sausage", "Name a type of sausage", lambda: items("{ ?item wdt:P279+ wd:Q131419 } UNION { ?item wdt:P31 wd:Q131419 }", min_sl=4, tag="sausage"), fam="mix",
    plankton=["Hot dog", "Bratwurst", "Pepperoni", "Chorizo", "Salami"], drop=["Sausage"], add=["Hot dog", "Pepperoni"],
    gem={"Haggis": "Not technically a sausage? It's cooked in a sheep's stomach, which is a casing, so it counts here."})

# =====================================================================  SCIENCE / TECH
add("s-element", "Name a chemical element", lambda: items("?item wdt:P31 wd:Q11344 ; wdt:P1086 ?n . FILTER(?n <= 118)", tag="elements"), fam="mix",
    plankton=["Oxygen", "Hydrogen", "Gold", "Carbon", "Iron", "Helium"], alias={"Aluminum": "Aluminium", "Sulphur": "Sulfur", "Caesium": "Cesium"},
    clever=["Oganesson", "Tungsten"],
    gem={"Yttrium": "One of four elements named after the same Swedish village, Ytterby."})
add("s-element1", "Name an element whose chemical symbol is a single letter",
    lambda: items("?item wdt:P31 wd:Q11344 ; wdt:P246 ?sym . FILTER(STRLEN(?sym) = 1)", tag="el1"), fam="mix",
    plankton=["Hydrogen", "Oxygen", "Carbon", "Nitrogen"], alias={"Wolfram": "Tungsten"},
    gem={"Tungsten": "Its symbol W comes from its other name, wolfram."})
add("s-moon", "Name a moon in our Solar System", lambda: items("?item wdt:P31/wdt:P279* wd:Q2537 ; wdt:P397 ?p . VALUES ?p { wd:Q405 wd:Q111 wd:Q319 wd:Q193 wd:Q324 wd:Q332 wd:Q339 wd:Q2 }", min_sl=2, tag="moons",
    keep=lambda r: not any(ch.isdigit() for ch in r["label"])), fam="mix",
    add=[("Moon", ["luna", "the moon", "earth's moon"])], plankton=["Moon", "Titan", "Europa", "Phobos", "Ganymede"], clever=["Charon"],
    gem={"Miranda": "A small moon of Uranus with Verona Rupes, a cliff around 20 km tall, among the tallest known in the Solar System."})
add("s-constellation", "Name a constellation", lambda: items("?item wdt:P31 wd:Q8928 ; wdt:P1813 ?abbr .", tag="constel"), fam="mix",
    plankton=["Orion", "Ursa Major", "Ursa Minor", "Cassiopeia", "Scorpius"], alias={"Big Dipper": "Ursa Major", "Great Bear": "Ursa Major", "Little Dipper": "Ursa Minor", "Scorpio": "Scorpius", "Capricorn": "Capricornus"},
    add=["Ophiuchus", "Crux"], gem={"Camelopardalis": "The giraffe. It's big but faint, so almost nobody can find it."})
add("s-bone", "Name a bone in the human body", lambda: wlist("List of bones of the human skeleton", "li", drop=r"(bones$|^Cranial|^Facial|^Bones|^Phalanges|^Intermediate|^Distal|^Proximal)"),
    fam="zipf", add=[("Femur", ["thigh bone", "thighbone"]), ("Tibia", ["shin bone", "shinbone"]), ("Patella", ["kneecap", "knee cap"]), ("Clavicle", ["collarbone", "collar bone"]), ("Scapula", ["shoulder blade"]), ("Sternum", ["breastbone"]), ("Mandible", ["jawbone", "jaw bone", "lower jaw"]), ("Skull", ["cranium"]), ("Rib", ["ribs"]), ("Pelvis", ["hip bone"]), ("Vertebra", ["vertebrae", "backbone"]), ("Humerus", ["funny bone"]), ("Coccyx", ["tailbone", "tail bone"]), "Radius", "Ulna", "Fibula", "Stapes", "Incus", "Malleus", "Hyoid bone", "Phalanges", "Metacarpals", "Metatarsals", "Talus", "Calcaneus", "Sacrum"],
    plankton=["Femur", "Skull", "Rib", "Tibia", "Patella"], clever=["Stapes"],
    gem={"Hyoid bone": "The only bone in your body that doesn't touch another bone."})
add("s-proglang", "Name a programming language", lambda: items("?item wdt:P31/wdt:P279* wd:Q9143 .", min_sl=8, tag="proglang"), fam="sl",
    plankton=["Python", "Java", "JavaScript", "C", "C++"], alias={"JS": "JavaScript", "Golang": "Go", "C sharp": "C#", "Cpp": "C++"}, clever=["COBOL"],
    gem={"Scratch": "The drag-and-drop language from MIT that millions of kids learn to code with."})
add("s-font", "Name a font", lambda: items("?item wdt:P31/wdt:P279* wd:Q17451 .", min_sl=3, tag="fonts"), fam="sl",
    plankton=["Arial", "Times New Roman", "Comic Sans MS", "Helvetica", "Calibri"], alias={"Comic Sans": "Comic Sans MS"}, clever=["Wingdings", "Papyrus"],
    gem={"Johnston": "The typeface of the London Underground, designed in 1916."})
add("s-car", "Name a car brand", lambda: merged(items("?item wdt:P31/wdt:P279* wd:Q10429667 .", min_sl=10, tag="carbrand"), items("?item wdt:P31 wd:Q786820 .", min_sl=25, tag="automaker")),
    fam="mix", plankton=["Toyota", "Ford", "Honda", "BMW", "Tesla", "Chevrolet"], alias={"Chevy": "Chevrolet", "VW": "Volkswagen", "Merc": "Mercedes-Benz", "Mercedes": "Mercedes-Benz"},
    clever=["Lamborghini"], gem={"Koenigsegg": "A Swedish hypercar maker whose ghost logo honours the air-force squadron that once used its factory."})
add("s-length", "Name a unit of length", lambda: items("?item wdt:P31/wdt:P279* wd:Q1978718 .", min_sl=6, tag="lengthunits"), fam="mix",
    plankton=["Metre", "Inch", "Foot", "Mile", "Centimetre", "Kilometre"], alias={"Meter": "Metre", "Centimeter": "Centimetre", "Kilometer": "Kilometre", "Millimeter": "Millimetre", "Feet": "Foot", "Inches": "Inch"},
    clever=["Light-year"], gem={"Smoot": "MIT students measured a Boston bridge in 1958 using their friend Oliver Smoot. It's 364.4 smoots long."},
    add=[("Smoot", ["smoots"])])
add("s-currency", "Name a currency", lambda: items("?item wdt:P31/wdt:P279* wd:Q8142 ; wdt:P498 ?iso .", min_sl=10, tag="currency"), fam="mix",
    plankton=["United States dollar", "Euro", "Pound sterling", "Japanese yen"], alias={"Dollar": "United States dollar", "US dollar": "United States dollar", "Pound": "Pound sterling", "Yen": "Japanese yen", "British pound": "Pound sterling", "Peso": "Mexican peso", "Rupee": "Indian rupee", "Ruble": "Russian ruble", "Rouble": "Russian ruble"},
    gem={"Ngultrum": "Bhutan's currency, pegged one-to-one to the Indian rupee."})
add("s-language", "Name a language", lambda: items("?item wdt:P218 ?iso1 .", tag="langs"), fam="mix",
    plankton=["English", "Spanish", "French", "Chinese", "German"], alias={"Mandarin": "Chinese", "Farsi": "Persian"}, clever=["Esperanto"],
    gem={"Basque": "A language isolate: it isn't related to any other language on Earth."})
add("s-mineral", "Name a mineral", lambda: items("?item wdt:P31 wd:Q12089225 .", min_sl=12, tag="minerals"), fam="mix",
    plankton=["Quartz", "Diamond", "Gold", "Talc", "Gypsum"],
    gem={"Jadarite": "Found in Serbia in 2004 with almost the exact formula of Superman's kryptonite (minus the fluorine)."})
add("s-probe", "Name a space probe", lambda: items("?item wdt:P31/wdt:P279* wd:Q26529 .", min_sl=10, tag="probes"), fam="sl",
    plankton=["Voyager 1", "Voyager 2", "Cassini–Huygens", "New Horizons", "Juno"], alias={"Voyager": "Voyager 1", "Cassini": "Cassini–Huygens"},
    gem={"Rosetta": "Spent ten years chasing a comet, then dropped the Philae lander onto it in 2014."})
add("s-browser", "Name a web browser", lambda: items("?item wdt:P31/wdt:P279* wd:Q6368 .", min_sl=4, tag="browsers"), fam="sl",
    plankton=["Google Chrome", "Safari", "Mozilla Firefox", "Microsoft Edge", "Internet Explorer"], alias={"Chrome": "Google Chrome", "Firefox": "Mozilla Firefox", "Edge": "Microsoft Edge", "IE": "Internet Explorer"},
    clever=["Lynx"], gem={"WorldWideWeb": "The very first web browser, written by Tim Berners-Lee in 1990."})
add("s-os", "Name a computer or phone operating system", lambda: items("?item wdt:P31/wdt:P279* wd:Q9135 .", min_sl=12, tag="os"), fam="sl",
    plankton=["Microsoft Windows", "macOS", "Linux", "Android", "iOS"], alias={"Windows": "Microsoft Windows", "Mac OS": "macOS", "OS X": "macOS"},
    gem={"BeOS": "A 1990s OS so slick that Apple nearly bought it instead of NeXT."})
add("s-polygon", "Name a polygon (a flat shape with straight sides)", lambda: merged(items("?item wdt:P279+ wd:Q37555 .", min_sl=8, tag="poly1"), items("?item wdt:P31/wdt:P279* wd:Q37555 .", min_sl=8, tag="poly2")),
    fam="mix", plankton=["Triangle", "Square", "Rectangle", "Pentagon", "Hexagon"], drop=["Polygon"], clever=["Dodecagon"],
    gem={"Apeirogon": "A 'polygon' with infinitely many sides."})
add("s-cloud", "Name a type of cloud", lambda: items("?item wdt:P279+ wd:Q8074 .", min_sl=8, tag="clouds"), fam="mix",
    plankton=["Cumulus", "Cirrus", "Stratus", "Cumulonimbus", "Nimbus"], drop=["Cloud"], add=["Nimbus", "Mammatus cloud", "Lenticular cloud", "Noctilucent cloud"],
    gem={"Mammatus cloud": "Pouches hanging under a storm cloud, named after the Latin for 'udder'."})
add("s-social", "Name a social media platform", lambda: items("?item wdt:P31/wdt:P279* wd:Q3220391 .", min_sl=10, tag="social"), fam="sl",
    plankton=["Instagram", "TikTok", "Facebook", "Snapchat", "YouTube", "X"], add=["YouTube", "Discord", "Reddit", "BeReal", "Threads", "Bluesky", "Twitch"], alias={"Twitter": "X", "Insta": "Instagram", "FB": "Facebook", "Snap": "Snapchat"},
    clever=["Myspace"], gem={"Vine": "Six-second looping videos, killed in 2017, still quoted today."})
add("s-crypto", "Name a cryptocurrency", lambda: items("?item wdt:P31/wdt:P279* wd:Q13479982 .", min_sl=3, tag="crypto"), fam="sl",
    plankton=["Bitcoin", "Ethereum", "Dogecoin"], alias={"BTC": "Bitcoin", "ETH": "Ethereum", "Doge": "Dogecoin"},
    gem={"Litecoin": "Made in 2011 as the 'silver' to Bitcoin's gold."})
add("s-instrument", "Name a musical instrument", lambda: wlist("List of musical instruments", "td"), fam="mix",
    add=["Piano", "Guitar", "Violin", "Drums", "Flute", "Trumpet", "Saxophone", "Cello", "Clarinet", "Harp", "Trombone", "Ukulele", "Bass guitar", "Tuba", "Oboe", "Bassoon", "French horn", "Viola", "Banjo", "Harmonica", "Accordion", "Xylophone", "Triangle", "Tambourine", "Bagpipes", "Recorder", "Keyboard", "Organ", "Synthesizer", "Sitar", "Didgeridoo", "Theremin"],
    plankton=["Piano", "Guitar", "Violin", "Drums", "Flute"], clever=["Theremin", "Kazoo"],
    gem={"Hurdy-gurdy": "A crank turns a rosined wheel that bows the strings, like a violin played by a machine."})
add("s-dance", "Name a style of dance", lambda: items("{ ?item wdt:P279+ wd:Q11639 } UNION { ?item wdt:P31/wdt:P279* wd:Q11639 }", min_sl=15, tag="dance"), fam="mix",
    plankton=["Ballet", "Hip hop dance", "Tango", "Salsa", "Tap dance"], drop=["Dance"],
    gem={"Haka": "The Māori ceremonial dance made world-famous by New Zealand's rugby team."})
add("s-physics", "Name a Nobel Prize in Physics winner", lambda: items("?item wdt:P166 wd:Q38104 ; wdt:P31 wd:Q5 .", tag="nobelphys"), fam="mix", people=True,
    plankton=["Albert Einstein", "Marie Curie", "Niels Bohr", "Richard Feynman"],
    gem={"John Bardeen": "The only person to win the Physics prize twice: for the transistor and for superconductivity."})
add("s-muscle", "Name a muscle in the human body", lambda: wlist("List of skeletal muscles of the human body", "td"), fam="zipf",
    add=[("Biceps", ["bicep", "biceps brachii"]), ("Triceps", ["tricep", "triceps brachii"]), ("Quadriceps", ["quads", "quad"]), ("Hamstring", ["hamstrings"]), ("Gluteus maximus", ["glutes", "glute"]), ("Deltoid", ["delts", "deltoids"]), ("Pectoralis major", ["pecs", "pectorals", "pec"]), ("Abdominal muscles", ["abs", "rectus abdominis", "six pack"]), "Heart", ("Calf muscle", ["calf", "calves", "gastrocnemius"]), ("Latissimus dorsi", ["lats"]), "Diaphragm", "Trapezius", "Tongue"],
    plankton=["Biceps", "Triceps", "Quadriceps", "Abdominal muscles", "Heart"], clever=["Gluteus maximus"],
    gem={"Stapedius": "The smallest skeletal muscle in the body, about 1 mm long, inside your ear."})
add("s-sinunit", "Name a unit of measurement named after a person", lambda: hand([
    ("Newton", []), ("Joule", []), ("Watt", []), ("Volt", []), ("Ampere", ["amp"]), ("Kelvin", []), ("Pascal", []), ("Hertz", []), ("Ohm", []),
    ("Coulomb", []), ("Tesla", []), ("Weber", []), ("Henry", []), ("Siemens", []), ("Gray", []), ("Sievert", []), ("Becquerel", []),
    ("Degree Celsius", ["celsius"]), ("Degree Fahrenheit", ["fahrenheit"]), ("Gauss", []), ("Curie", []), ("Rankine", []), ("Ångström", ["angstrom"]),
    ("Maxwell", []), ("Oersted", []), ("Faraday", []), ("Gilbert", []), ("Röntgen", ["roentgen"]), ("Torr", []), ("Decibel", ["db", "bel"]),
    ("Poise", []), ("Stokes", []), ("Debye", []), ("Jansky", []), ("Mach number", ["mach"]), ("Smoot", [])]),
    enrich_titles=True, fam="zipf", plankton=["Newton", "Watt", "Volt", "Degree Celsius", "Kelvin"], schooler=["Joule", "Ampere", "Hertz", "Ohm", "Degree Fahrenheit"], clever=["Tesla"],
    gem={"Torr": "Named after Evangelista Torricelli, who invented the barometer."})
add("s-3letter", "Name a part of the body with exactly three letters", lambda: hand([
    "Arm", "Leg", "Eye", "Ear", "Hip", "Lip", "Toe", "Jaw", "Gum", "Rib", "Gut", "Lap", "Lid", "Pec", "Abs", "Bum", "Tum", "Pit"]),
    fam="zipf", counts=(4, 5, 5), plankton=["Arm", "Leg", "Eye", "Ear"], clever=["Gut"], gem={"Lid": "Your eyelid: three letters, and you blink it around 15 times a minute."})

# =====================================================================  PEOPLE / HISTORY / SPORT
PEOPLE = dict(people=True)
add("h-president", "Name a US president", lambda: items("?item wdt:P39 wd:Q11696 ; wdt:P31 wd:Q5 .", tag="presidents"), fam="mix", **PEOPLE,
    plankton=["George Washington", "Abraham Lincoln", "Barack Obama", "Donald Trump"], alias={"FDR": "Franklin Delano Roosevelt", "JFK": "John F. Kennedy", "LBJ": "Lyndon B. Johnson", "Teddy Roosevelt": "Theodore Roosevelt", "Ike": "Dwight D. Eisenhower"},
    clever=["Millard Fillmore"], gem={"Chester A. Arthur": "Nicknamed 'Elegant Arthur'; he reportedly owned 80 pairs of trousers."})
add("h-peace", "Name a Nobel Peace Prize winner (person or organisation)", lambda: items("?item wdt:P166 wd:Q35637 .", tag="peace"), fam="mix", **PEOPLE,
    plankton=["Martin Luther King Jr.", "Nelson Mandela", "Malala Yousafzai", "Barack Obama", "Mother Teresa"], alias={"MLK": "Martin Luther King Jr.", "Malala": "Malala Yousafzai", "UN": "United Nations", "Red Cross": "International Committee of the Red Cross"},
    gem={"Theodore Roosevelt": "The first American to win a Nobel Prize, in 1906, for brokering the end of the Russo-Japanese War."})
add("h-roman", "Name a Roman emperor", lambda: items("?item wdt:P39 wd:Q842606 ; wdt:P31 wd:Q5 .", tag="romanemp"), fam="mix",
    plankton=["Augustus", "Nero", "Caligula", "Marcus Aurelius"], clever=["Commodus"],
    gem={"Elagabalus": "A teenage emperor famous for scandal, said to have smothered dinner guests under rose petals."})
add("h-greek", "Name a Greek god or goddess", lambda: items("?item wdt:P31/wdt:P279* wd:Q22989102 .", min_sl=8, tag="greekgods"), fam="mix",
    plankton=["Zeus", "Athena", "Poseidon", "Aphrodite", "Hades", "Apollo"], clever=["Persephone"],
    gem={"Hecate": "Goddess of crossroads, magic and ghosts, often shown with three faces."})
add("h-norse", "Name a Norse god or goddess", lambda: items("?item wdt:P31/wdt:P279* wd:Q16513881 .", min_sl=4, tag="norse"), fam="mix",
    plankton=["Thor", "Odin", "Loki"], clever=["Freyja"],
    gem={"Heimdall": "Guardian of the rainbow bridge, said to hear grass growing."})
add("h-nfl", "Name an NFL team", lambda: hand([
    ("Arizona Cardinals", ["cardinals"]), ("Atlanta Falcons", ["falcons"]), ("Baltimore Ravens", ["ravens"]), ("Buffalo Bills", ["bills"]), ("Carolina Panthers", ["panthers"]),
    ("Chicago Bears", ["bears"]), ("Cincinnati Bengals", ["bengals"]), ("Cleveland Browns", ["browns"]), ("Dallas Cowboys", ["cowboys"]), ("Denver Broncos", ["broncos"]),
    ("Detroit Lions", ["lions"]), ("Green Bay Packers", ["packers"]), ("Houston Texans", ["texans"]), ("Indianapolis Colts", ["colts"]), ("Jacksonville Jaguars", ["jaguars", "jags"]),
    ("Kansas City Chiefs", ["chiefs"]), ("Las Vegas Raiders", ["raiders", "oakland raiders"]), ("Los Angeles Chargers", ["chargers"]), ("Los Angeles Rams", ["rams"]),
    ("Miami Dolphins", ["dolphins"]), ("Minnesota Vikings", ["vikings"]), ("New England Patriots", ["patriots", "pats"]), ("New Orleans Saints", ["saints"]),
    ("New York Giants", ["giants"]), ("New York Jets", ["jets"]), ("Philadelphia Eagles", ["eagles"]), ("Pittsburgh Steelers", ["steelers"]),
    ("San Francisco 49ers", ["49ers", "niners"]), ("Seattle Seahawks", ["seahawks"]), ("Tampa Bay Buccaneers", ["buccaneers", "bucs"]), ("Tennessee Titans", ["titans"]),
    ("Washington Commanders", ["commanders"])]), enrich_titles=True, fam="mix",
    plankton=["Dallas Cowboys", "New England Patriots", "Kansas City Chiefs", "Green Bay Packers"], deepcut=["Jacksonville Jaguars", "Tennessee Titans", "Houston Texans", "Arizona Cardinals", "Carolina Panthers", "Indianapolis Colts"],
    gem={"Cleveland Browns": "Named after its first coach, Paul Brown."})
add("h-nba", "Name an NBA team", lambda: hand([
    ("Atlanta Hawks", ["hawks"]), ("Boston Celtics", ["celtics"]), ("Brooklyn Nets", ["nets"]), ("Charlotte Hornets", ["hornets"]), ("Chicago Bulls", ["bulls"]),
    ("Cleveland Cavaliers", ["cavaliers", "cavs"]), ("Dallas Mavericks", ["mavericks", "mavs"]), ("Denver Nuggets", ["nuggets"]), ("Detroit Pistons", ["pistons"]),
    ("Golden State Warriors", ["warriors", "dubs"]), ("Houston Rockets", ["rockets"]), ("Indiana Pacers", ["pacers"]), ("LA Clippers", ["clippers", "los angeles clippers"]),
    ("Los Angeles Lakers", ["lakers", "la lakers"]), ("Memphis Grizzlies", ["grizzlies"]), ("Miami Heat", ["heat"]), ("Milwaukee Bucks", ["bucks"]),
    ("Minnesota Timberwolves", ["timberwolves", "wolves"]), ("New Orleans Pelicans", ["pelicans"]), ("New York Knicks", ["knicks"]), ("Oklahoma City Thunder", ["thunder", "okc"]),
    ("Orlando Magic", ["magic"]), ("Philadelphia 76ers", ["76ers", "sixers"]), ("Phoenix Suns", ["suns"]), ("Portland Trail Blazers", ["trail blazers", "blazers"]),
    ("Sacramento Kings", ["kings"]), ("San Antonio Spurs", ["spurs"]), ("Toronto Raptors", ["raptors"]), ("Utah Jazz", ["jazz"]), ("Washington Wizards", ["wizards"])]),
    enrich_titles=True, fam="mix", plankton=["Los Angeles Lakers", "Chicago Bulls", "Golden State Warriors", "Boston Celtics"],
    gem={"Utah Jazz": "Named in New Orleans, the home of jazz, and kept the name after moving to Utah in 1979."})
add("h-mlb", "Name an MLB team", lambda: hand([
    ("Arizona Diamondbacks", ["diamondbacks", "dbacks"]), ("Atlanta Braves", ["braves"]), ("Baltimore Orioles", ["orioles", "os"]), ("Boston Red Sox", ["red sox"]),
    ("Chicago Cubs", ["cubs"]), ("Chicago White Sox", ["white sox"]), ("Cincinnati Reds", ["reds"]), ("Cleveland Guardians", ["guardians", "cleveland indians"]),
    ("Colorado Rockies", ["rockies"]), ("Detroit Tigers", ["tigers"]), ("Houston Astros", ["astros"]), ("Kansas City Royals", ["royals"]), ("Los Angeles Angels", ["angels"]),
    ("Los Angeles Dodgers", ["dodgers"]), ("Miami Marlins", ["marlins"]), ("Milwaukee Brewers", ["brewers"]), ("Minnesota Twins", ["twins"]), ("New York Mets", ["mets"]),
    ("New York Yankees", ["yankees"]), ("Athletics", ["oakland athletics", "a's", "oakland a's", "sacramento athletics"]), ("Philadelphia Phillies", ["phillies"]),
    ("Pittsburgh Pirates", ["pirates"]), ("San Diego Padres", ["padres"]), ("San Francisco Giants", ["sf giants"]), ("Seattle Mariners", ["mariners"]),
    ("St. Louis Cardinals", ["st louis cardinals"]), ("Tampa Bay Rays", ["rays"]), ("Texas Rangers", ["rangers"]), ("Toronto Blue Jays", ["blue jays"]), ("Washington Nationals", ["nationals", "nats"])]),
    enrich_titles=True, fam="mix", plankton=["New York Yankees", "Boston Red Sox", "Los Angeles Dodgers", "Chicago Cubs"],
    gem={"Milwaukee Brewers": "Their mid-game Sausage Race has costumed sausages sprinting around the field."})
add("h-epl", "Name a club that has played in the Premier League", lambda: wlist("List of Premier League clubs", "td"), fam="mix",
    plankton=["Manchester United", "Liverpool", "Arsenal", "Chelsea", "Manchester City"], alias={"Man United": "Manchester United", "Man Utd": "Manchester United", "Man City": "Manchester City", "Spurs": "Tottenham Hotspur", "Wolves": "Wolverhampton Wanderers"},
    gem={"Swindon Town": "Played just one Premier League season, 1993–94, and let in 100 goals."})
add("h-olysport", "Name a sport at the Olympics (summer or winter)", lambda: items("?item wdt:P31 wd:Q212434 .", min_sl=8, tag="olysports"), fam="mix",
    add=["Swimming", "Athletics", "Gymnastics", "Basketball", "Football", "Tennis", "Volleyball", "Boxing", "Cycling", "Diving", "Fencing", "Judo", "Rowing", "Sailing", "Shooting", "Archery", "Badminton", "Table tennis", "Weightlifting", "Wrestling", "Taekwondo", "Handball", "Hockey", "Golf", "Rugby sevens", "Equestrian", "Canoeing", "Triathlon", "Modern pentathlon", "Skateboarding", "Surfing", "Sport climbing", "Breaking", "Water polo", "Beach volleyball", "Trampoline", "Artistic swimming", "Alpine skiing", "Biathlon", "Bobsleigh", "Cross-country skiing", "Curling", "Figure skating", "Freestyle skiing", "Ice hockey", "Luge", "Nordic combined", "Short track speed skating", "Skeleton", "Ski jumping", "Snowboarding", "Speed skating", "Ski mountaineering", "BMX", "Marathon", "Baseball", "Softball"],
    added_rank=0.5, plankton=["Swimming", "Gymnastics", "Athletics", "Basketball", "Football"], alias={"Track and field": "Athletics", "Soccer": "Football", "Ping pong": "Table tennis", "Breakdancing": "Breaking", "Field hockey": "Hockey"},
    clever=["Curling"], gem={"Skeleton": "Head-first down an ice track at over 130 km/h on a tiny sled."})
add("h-f1", "Name a Formula One world champion driver",
    lambda: items("?s wdt:P3450 wd:Q1968 ; wdt:P1346 ?item . ?item wdt:P31 wd:Q5 .", tag="f1champs"), fam="mix", **PEOPLE,
    plankton=["Lewis Hamilton", "Michael Schumacher", "Ayrton Senna", "Max Verstappen"],
    gem={"Jochen Rindt": "The only driver to win the title after his death, in 1970."})
add("h-martial", "Name a martial art", lambda: items("{ ?item wdt:P31/wdt:P279* wd:Q11417 } UNION { ?item wdt:P279+ wd:Q11417 }", min_sl=10, tag="martial"), fam="mix",
    plankton=["Karate", "Judo", "Taekwondo", "Kung fu", "Jujutsu"], drop=["Martial arts"], alias={"Jiu jitsu": "Jujutsu", "Jiu-jitsu": "Jujutsu", "MMA": "Mixed martial arts"},
    clever=["Krav Maga"], gem={"Capoeira": "Brazilian martial art disguised as a dance, played to live music."})
add("h-monarch", "Name a monarch of England or the UK (since 1066)",
    lambda: items("?item wdt:P39 ?pos . VALUES ?pos { wd:Q18810062 wd:Q9134365 wd:Q110324075 } ?item wdt:P31 wd:Q5 .", tag="monarchs"), fam="mix",
    plankton=["Elizabeth II", "Henry VIII", "Queen Victoria", "Charles III"], alias={"Queen Elizabeth": "Elizabeth II", "Victoria": "Queen Victoria", "King Charles": "Charles III"},
    gem={"Lady Jane Grey": "Queen for just nine days in 1553."})
add("h-pm", "Name a British prime minister", lambda: items("?item wdt:P39 wd:Q14211 ; wdt:P31 wd:Q5 .", tag="ukpm"), fam="mix", **PEOPLE,
    plankton=["Winston Churchill", "Margaret Thatcher", "Tony Blair", "Boris Johnson"],
    gem={"Liz Truss": "The shortest-serving prime minister: 49 days in 2022."})
add("h-egypt", "Name an ancient Egyptian god or goddess", lambda: items("?item wdt:P31/wdt:P279* wd:Q146083 .", min_sl=8, tag="egypt"), fam="mix",
    plankton=["Ra", "Anubis", "Osiris", "Isis", "Horus"], clever=["Bastet"],
    gem={"Taweret": "A protective goddess of childbirth with the head of a hippo."})
add("h-renaissance", "Name a Renaissance artist",
    lambda: items("?item wdt:P135 ?mov . VALUES ?mov { wd:Q4692 wd:Q1474884 wd:Q2111645 wd:Q131808 wd:Q1404472 } ?item wdt:P31 wd:Q5 .", min_sl=10, tag="renaiss"),
    fam="sl", **PEOPLE, plankton=["Leonardo da Vinci", "Michelangelo", "Raphael", "Donatello"], clever=["Sandro Botticelli"],
    alias={"Da Vinci": "Leonardo da Vinci", "Leonardo": "Leonardo da Vinci", "Botticelli": "Sandro Botticelli"},
    gem={"Hieronymus Bosch": "His paintings are packed with strange hybrid monsters, centuries before surrealism."})
add("h-firstlady", "Name a US First Lady", lambda: items("?item wdt:P39 wd:Q7166256 ; wdt:P31 wd:Q5 .", tag="flotus"), fam="mix", **PEOPLE,
    plankton=["Michelle Obama", "Melania Trump", "Jacqueline Kennedy Onassis", "Hillary Clinton"], alias={"Jackie Kennedy": "Jacqueline Kennedy Onassis", "Jackie O": "Jacqueline Kennedy Onassis"},
    gem={"Dolley Madison": "Saved George Washington's portrait as the British burned the White House in 1814."})
add("h-ballondor", "Name a Ballon d'Or winner", lambda: items("?item wdt:P166 wd:Q166177 ; wdt:P31 wd:Q5 .", tag="ballon"), fam="mix", **PEOPLE,
    plankton=["Lionel Messi", "Cristiano Ronaldo", "Ronaldinho", "Kaká"], alias={"Messi": "Lionel Messi", "Ronaldo": "Cristiano Ronaldo", "CR7": "Cristiano Ronaldo"},
    gem={"Lev Yashin": "The only goalkeeper ever to win it, in 1963."})
add("h-nbamvp", "Name an NBA MVP", lambda: items("?item wdt:P166 wd:Q222047 ; wdt:P31 wd:Q5 .", tag="nbamvp"), fam="mix", **PEOPLE,
    plankton=["Michael Jordan", "LeBron James", "Stephen Curry", "Kobe Bryant"], alias={"MJ": "Michael Jordan", "Steph Curry": "Stephen Curry", "Magic": "Magic Johnson", "KD": "Kevin Durant", "Giannis": "Giannis Antetokounmpo", "Shaq": "Shaquille O'Neal"},
    gem={"Bob Pettit": "Won the very first NBA MVP award, in 1956."})
add("h-moon", "Name someone who has walked on the Moon", lambda: hand([
    "Neil Armstrong", ("Buzz Aldrin", ["edwin aldrin"]), ("Pete Conrad", ["charles conrad"]), "Alan Bean", "Alan Shepard", "Edgar Mitchell", ("David Scott", ["dave scott"]),
    "James Irwin", "John Young", ("Charles Duke", ["charlie duke"]), ("Gene Cernan", ["eugene cernan"]), ("Harrison Schmitt", ["jack schmitt"])]),
    enrich_titles=True, fam="mix", people=True, counts=(2, 2, 4), plankton=["Neil Armstrong", "Buzz Aldrin"],
    gem={"Alan Shepard": "Hit two golf balls on the Moon in 1971."})
add("h-signer", "Name a signer of the US Declaration of Independence", lambda: items("wd:Q127912 wdt:P1891 ?item .", tag="signers"), fam="mix", **PEOPLE,
    plankton=["Thomas Jefferson", "John Hancock", "Benjamin Franklin", "John Adams"],
    gem={"Button Gwinnett": "His signature is among the rarest autographs in America; he died in a duel a year later."})
add("h-chess", "Name a chess opening", lambda: items("{ ?item wdt:P31/wdt:P279* wd:Q103632 } UNION { ?item wdt:P279+ wd:Q103632 }", min_sl=4, tag="chessopen"), fam="mix",
    plankton=["Sicilian Defence", "Queen's Gambit", "Ruy Lopez", "Italian Game", "French Defence"], alias={"Sicilian": "Sicilian Defence", "Sicilian Defense": "Sicilian Defence", "French Defense": "French Defence", "Spanish Opening": "Ruy Lopez", "London": "London System"},
    gem={"Bongcloud Attack": "Moving your king on move two: a joke opening that grandmasters have actually played."}, add=[("Bongcloud Attack", ["bongcloud"]), "London System"])
add("h-teamsport", "Name a team sport", lambda: items("?item wdt:P31/wdt:P279* wd:Q216048 .", min_sl=10, tag="teamsport"), fam="mix",
    add=["Football", "Basketball", "Baseball", "American football", "Ice hockey", "Volleyball", "Rugby union", "Cricket", "Water polo", "Lacrosse", "Handball", "Field hockey", "Softball", "Ultimate", "Netball", "Hurling", "Gaelic football", "Australian rules football", "Polo", "Korfball", "Quidditch", "Kabaddi", "Sepak takraw", "Bandy", "Dodgeball", "Kickball", "Rowing", "Curling", "Roller derby", "Bossaball", "Underwater hockey", "Floorball", "Beach volleyball", "Rugby league"],
    added_rank=0.5, plankton=["Football", "Basketball", "Baseball", "American football", "Volleyball"], alias={"Soccer": "Football", "Hockey": "Ice hockey", "Rugby": "Rugby union", "Ultimate frisbee": "Ultimate", "Footy": "Australian rules football"},
    clever=["Quidditch"], gem={"Sepak takraw": "Volleyball played with the feet, head and knees over a net, using a rattan ball."})
add("h-nobellit", "Name a Nobel Prize in Literature winner", lambda: items("?item wdt:P166 wd:Q37922 ; wdt:P31 wd:Q5 .", tag="nobellit"), fam="mix", **PEOPLE,
    plankton=["Ernest Hemingway", "Bob Dylan", "Toni Morrison", "Gabriel García Márquez"],
    gem={"Rudyard Kipling": "Still the youngest Literature laureate, at 41 in 1907."})
add("h-chesschamp", "Name a world chess champion", lambda: hand([
    ("Wilhelm Steinitz", []), ("Emanuel Lasker", []), ("José Raúl Capablanca", ["capablanca"]), ("Alexander Alekhine", ["alekhine"]), ("Max Euwe", ["euwe"]), ("Mikhail Botvinnik", ["botvinnik"]),
    ("Vasily Smyslov", ["smyslov"]), ("Mikhail Tal", ["tal"]), ("Tigran Petrosian", ["petrosian"]), ("Boris Spassky", ["spassky"]), ("Bobby Fischer", ["fischer"]), ("Anatoly Karpov", ["karpov"]),
    ("Garry Kasparov", ["kasparov"]), ("Vladimir Kramnik", ["kramnik"]), ("Viswanathan Anand", ["anand", "vishy anand"]), ("Magnus Carlsen", ["carlsen", "magnus"]), ("Ding Liren", []),
    ("Gukesh Dommaraju", ["gukesh", "d gukesh"]), ("Veselin Topalov", ["topalov"]), ("Alexander Khalifman", ["khalifman"]), ("Ruslan Ponomariov", ["ponomariov"]), ("Rustam Kasimdzhanov", ["kasimdzhanov"]),
    ("Hou Yifan", []), ("Ju Wenjun", []), ("Maia Chiburdanidze", []), ("Nona Gaprindashvili", []), ("Vera Menchik", [])]),
    enrich_titles=True, fam="mix", people=True, plankton=["Magnus Carlsen", "Bobby Fischer", "Garry Kasparov"],
    gem={"Mikhail Tal": "'The Magician from Riga', famous for wild sacrifices."})


# =====================================================================  THE 25 DIVES
from core import patch as _patch  # noqa: E402  (the manual pass)

_patch(P, items)

# ---- long tails from the franchises' own wikis: every named character, not just the encyclopedia's main cast
from fandom import fandom  # noqa: E402

TAILS = {
    "p-hp": lambda: fandom("harrypotter", ["Males", "Females"], min_len=3000),
    "p-simpsons": lambda: fandom("simpsons", ["Characters"], min_len=2500),
    "p-spongebob": lambda: fandom("spongebob", ["Characters"], min_len=2500),
    "p-starwars": lambda: fandom("starwars", ["Humans", "Individual droids", "Individual creatures"], min_len=30000, drop=r"/"),
}
for _pid, _tail in TAILS.items():
    P[_pid]["src"] = (lambda base, tail: lambda: base() + tail())(P[_pid]["src"], _tail)
    P[_pid]["chars"] = True
    P[_pid]["drop_re"] = "|".join(x for x in [P[_pid].get("drop_re"), r"^Incidental\b|\s\d+$"] if x)

CATS = [
    ["g-africa", "g-landlocked", "g-capital", "g-usstate", "g-island", "g-europe", "g-uscap", "g-volcano", "g-ia", "g-spanish", "g-parks", "g-asia", "g-desert",
     "g-china", "g-greekisle", "g-uscity", "g-sea", "g-four", "g-french", "g-rivers", "g-americas", "g-lake", "g-euro", "g-olympics", "g-ranges"],
    ["n-dog", "n-dino", "n-shark", "n-cat", "n-whale", "n-bird", "n-owl", "n-horse", "n-wildcat", "n-snake", "n-primate", "n-gem", "n-marsupial",
     "n-parrot", "n-rodent", "n-raptor", "n-myth", "n-penguin", "n-frog", "n-deer", "n-chicken", "n-butterfly", "n-cattle", "n-duck", "n-rock"],
    ["w-ology", "w-palindrome", "w-qnou", "w-aeiou", "w-novowel", "w-x", "w-zz", "w-cat", "w-doubles", "w-japanese", "w-reverse", "w-alpha", "w-oo",
     "w-fire", "w-phobia", "w-silentk", "w-graphy", "w-moon", "w-hindi", "w-ghf", "w-xy", "w-catin", "w-spanish", "w-ium", "w-ough"],
    ["p-pixar", "p-pokemon", "p-tswift", "p-hp", "p-minecraft", "p-disney", "p-simpsons", "p-mario", "p-mcu", "p-bestpic", "p-starwars", "p-beatles", "p-console",
     "p-spongebob", "p-ghibli", "p-board", "p-shakespeare", "p-cards", "p-dahl", "p-mj", "p-musical", "p-sitcom", "p-avengers", "p-anime", "p-bond"],
    ["f-cheese", "f-pasta", "f-fruit", "f-cereal", "f-bread", "f-fastfood", "f-veg", "f-dessert", "f-spice", "f-dumpling", "f-soda", "f-apple", "f-sandwich",
     "f-choc", "f-soup", "f-coffee", "f-sauce", "f-noodle", "f-cake", "f-cookie", "f-rice", "f-potato", "f-citrus", "f-nut", "f-sausage"],
    ["s-element", "s-constellation", "s-moon", "s-bone", "s-proglang", "s-font", "s-car", "s-social", "s-element1", "s-length", "s-currency", "s-language", "s-browser",
     "s-polygon", "s-probe", "s-mineral", "s-cloud", "s-os", "s-crypto", "s-instrument", "s-dance", "s-physics", "s-muscle", "s-sinunit", "s-3letter"],
    ["h-president", "h-greek", "h-nba", "h-roman", "h-nfl", "h-peace", "h-norse", "h-monarch", "h-mlb", "h-egypt", "h-olysport", "h-chess", "h-pm",
     "h-epl", "h-f1", "h-martial", "h-renaissance", "h-firstlady", "h-ballondor", "h-nbamvp", "h-moon", "h-signer", "h-teamsport", "h-nobellit", "h-chesschamp"],
]


def days():
    import random

    out = []
    for d in range(25):
        ids = [cat[d] for cat in CATS]
        random.Random(1000 + d).shuffle(ids)
        out.append(ids)
    return out
