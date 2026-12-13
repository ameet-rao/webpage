"""The manual pass: hand-ordered "core" answers (most familiar first) and fixes, layered onto prompts.py.

Encyclopedic sources are complete in the long tail but patchy at the top: a famous item often sits
under an unexpected class in Wikidata (Toy Story is an "animated feature film", Linux a "family of
operating systems"). Every core list below is a closed, checked set of the answers most people
would give; the merged sources still supply the long tail. `closed` prompts use the core list only.
"""

C = {}


def core(pid, names, closed=False, **kw):
    C[pid] = dict(core=names, closed=closed, **kw)


# ----------------------------------------------------------------------------- POP CULTURE
core("p-pixar", [
    "Toy Story", "Finding Nemo", "Cars", "The Incredibles", "Up", ("Monsters, Inc.", ["Monsters Inc"]), "Inside Out", "Coco",
    "Ratatouille", ("WALL-E", ["Walle"]), "Toy Story 2", "Toy Story 3", "Toy Story 4", "Finding Dory", "Incredibles 2",
    "A Bug's Life", "Brave", "Cars 2", "Cars 3", "Inside Out 2", "Monsters University", "Soul", "Luca", "Turning Red",
    "Lightyear", "Elemental", "The Good Dinosaur", "Onward", "Elio", "Toy Story 5", "Hoppers",
], closed=True, alias={"The Incredibles 2": "Incredibles 2", "Incredibles": "The Incredibles"})

core("p-disney", [
    "Frozen", "The Lion King", "Moana", "Aladdin", "Beauty and the Beast", "The Little Mermaid",
    ("Snow White and the Seven Dwarfs", ["Snow White"]), "Cinderella", "Tangled", "Zootopia", "Encanto", "Mulan",
    "Lilo & Stitch", "Pinocchio", "Bambi", "Dumbo", "Peter Pan", "Sleeping Beauty", "Alice in Wonderland",
    "The Jungle Book", "Frozen II", "Big Hero 6", "Wreck-It Ralph", "Hercules", "Tarzan", "Pocahontas", "Moana 2",
    ("One Hundred and One Dalmatians", ["101 Dalmatians"]), "Lady and the Tramp", "The Princess and the Frog", "Fantasia",
    "Robin Hood", "The Hunchback of Notre Dame", "The Emperor's New Groove", "Ralph Breaks the Internet", "Bolt", "Wish",
    "Raya and the Last Dragon", "Zootopia 2", "Chicken Little", "Brother Bear", "The Aristocats", "The Fox and the Hound",
    "The Sword in the Stone", "Atlantis: The Lost Empire", "Treasure Planet", "Meet the Robinsons", "The Rescuers",
    "The Many Adventures of Winnie the Pooh", "Oliver & Company", "The Great Mouse Detective", "Home on the Range",
    "Strange World", "Dinosaur", "Fantasia 2000", "The Black Cauldron", "The Rescuers Down Under", "Winnie the Pooh",
    "The Three Caballeros", "Saludos Amigos", "Make Mine Music", "Fun and Fancy Free", "Melody Time",
    "The Adventures of Ichabod and Mr. Toad",
], closed=True, alias={"Frozen 2": "Frozen II", "Atlantis": "Atlantis: The Lost Empire", "Zootopia II": "Zootopia 2", "Zootropolis": "Zootopia"})

core("p-mcu", [
    "Iron Man", ("The Avengers", ["Avengers", "Marvel's The Avengers", "Avengers Assemble"]), ("Avengers: Endgame", ["Endgame"]),
    "Black Panther", ("Avengers: Infinity War", ["Infinity War"]), ("Captain America: Civil War", ["Civil War"]),
    "Guardians of the Galaxy", "Thor", ("Spider-Man: No Way Home", ["No Way Home"]),
    ("Captain America: The Winter Soldier", ["The Winter Soldier", "Winter Soldier"]), "Captain Marvel", "Iron Man 2", "Iron Man 3",
    ("Captain America: The First Avenger", ["The First Avenger", "Captain America"]), ("Thor: Ragnarok", ["Ragnarok"]),
    "Doctor Strange", ("Spider-Man: Homecoming", ["Homecoming"]), "Ant-Man", ("Avengers: Age of Ultron", ["Age of Ultron"]),
    ("Guardians of the Galaxy Vol. 2", ["Guardians of the Galaxy 2"]), ("Spider-Man: Far From Home", ["Far From Home"]),
    ("Deadpool & Wolverine", ["Deadpool and Wolverine", "Deadpool 3"]), "Black Widow", ("Thor: The Dark World", ["The Dark World"]),
    "The Incredible Hulk", "Ant-Man and the Wasp", ("Thor: Love and Thunder", ["Love and Thunder"]),
    ("Doctor Strange in the Multiverse of Madness", ["Doctor Strange 2", "Multiverse of Madness"]),
    ("Black Panther: Wakanda Forever", ["Wakanda Forever", "Black Panther 2"]), ("Guardians of the Galaxy Vol. 3", ["Guardians of the Galaxy 3"]),
    ("Shang-Chi and the Legend of the Ten Rings", ["Shang-Chi"]), "Eternals", "The Marvels",
    ("Ant-Man and the Wasp: Quantumania", ["Quantumania", "Ant-Man 3"]), ("Captain America: Brave New World", ["Brave New World", "Captain America 4"]),
    ("Thunderbolts*", ["Thunderbolts"]), ("The Fantastic Four: First Steps", ["Fantastic Four", "The Fantastic Four", "First Steps"]),
    ("Spider-Man: Brand New Day", ["Brand New Day", "Spider-Man 4"]),
], closed=True)

core("p-shakespeare", [
    "Romeo and Juliet", "Hamlet", "Macbeth", "A Midsummer Night's Dream", "Othello", "King Lear", "The Tempest", "Julius Caesar",
    "Much Ado About Nothing", "The Merchant of Venice", "Twelfth Night", "The Taming of the Shrew", "As You Like It", "Richard III",
    "Antony and Cleopatra", "Henry V", "The Comedy of Errors", "The Winter's Tale", ("Henry IV, Part 1", ["Henry IV"]),
    "Henry IV, Part 2", "Richard II", "Coriolanus", "Titus Andronicus", "The Merry Wives of Windsor", "Measure for Measure",
    "All's Well That Ends Well", "Troilus and Cressida", "Cymbeline", "The Two Gentlemen of Verona", "Love's Labour's Lost",
    "Timon of Athens", ("Pericles, Prince of Tyre", ["Pericles"]), "King John", ("Henry VI, Part 1", ["Henry VI"]), "Henry VI, Part 2",
    "Henry VI, Part 3", ("Henry VIII", ["All Is True"]), "The Two Noble Kinsmen", "Edward III",
], closed=True, alias={"Henry IV": "Henry IV, Part 1", "Henry VI": "Henry VI, Part 1", "Romeo & Juliet": "Romeo and Juliet"})

core("p-mario", [
    "Mario", "Luigi", ("Princess Peach", ["Peach"]), "Bowser", "Yoshi", "Toad", "Wario", "Waluigi", "Donkey Kong",
    ("Princess Daisy", ["Daisy"]), "Rosalina", "Bowser Jr.", "Diddy Kong", "Koopa Troopa", "Goomba", "Boo", "Toadette", "Shy Guy",
    "King Boo", "Birdo", "Lakitu", "Dry Bones", "Piranha Plant", "Bob-omb", "Kamek", "Chain Chomp", "Bullet Bill", "Blooper",
    "Cheep Cheep", "Hammer Bro", "Thwomp", "Wiggler", "Pauline", "Petey Piranha", "Toadsworth", "Captain Toad", "Nabbit",
    "Cappy", "Professor E. Gadd", "Magikoopa", "Spiny", "Buzzy Beetle", "Monty Mole", "Pokey", "Baby Mario", "Baby Luigi",
    "Baby Peach", "Dry Bowser", "Metal Mario", "Funky Kong", "Cranky Kong", "Dixie Kong", "King K. Rool", "Larry Koopa",
    "Morton Koopa Jr.", "Wendy O. Koopa", "Iggy Koopa", "Roy Koopa", "Lemmy Koopa", "Ludwig von Koopa", "Boom Boom", "Pom Pom",
    "Lubba", "Luma", "Pianta", "Noki", "Fawful", "Geno", "Mallow", "Smithy", "Cackletta", "Count Bleck", "Dimentio", "Wart",
    "Tatanga", "King Bob-omb", "Whomp", "Foreman Spike", "Fuzzy", "Snifit", "Ninji", "Bandit", "Fly Guy", "Swoop", "Dry Guy",
    "Ptooie", "Mouser", "Fryguy", "Clawgrip", "Tryclyde", "Poochy", "Kamella", "Bowletta", "Princess Shokora", "Lumalee",
    "Sprixie Princesses", "Hariet", "Kylie Koopa", "Kersti", "Vivian", "Goombella", "Kooper", "Paper Mario", "Prince Florian",
    "Elephant Mario", "Talking Flower",
], closed=True, alias={"Peach": "Princess Peach", "Daisy": "Princess Daisy", "Bowser Junior": "Bowser Jr.", "DK": "Donkey Kong", "Koopa": "Koopa Troopa", "E. Gadd": "Professor E. Gadd"})

core("p-console", [
    ("PlayStation", ["PS1", "PSX", "PlayStation 1"]), ("Xbox", ["Original Xbox"]), ("Nintendo Switch", ["Switch"]), "Wii",
    ("PlayStation 2", ["PS2"]), ("PlayStation 4", ["PS4"]), ("PlayStation 5", ["PS5"]), ("Xbox 360", ["360"]),
    ("Nintendo Entertainment System", ["NES"]), ("Super Nintendo Entertainment System", ["SNES", "Super Nintendo"]),
    ("Nintendo 64", ["N64"]), "Game Boy", ("PlayStation 3", ["PS3"]), "Xbox One", ("Nintendo DS", ["DS"]), ("Sega Genesis", ["Mega Drive", "Sega Mega Drive", "Genesis"]),
    ("GameCube", ["Nintendo GameCube"]), "Atari 2600", ("Wii U", []), ("Nintendo 3DS", ["3DS"]), ("Xbox Series X", ["Xbox Series X/S"]),
    ("Nintendo Switch 2", ["Switch 2"]), "Game Boy Advance", "Game Boy Color", "Sega Dreamcast", ("PlayStation Portable", ["PSP"]),
    ("PlayStation Vita", ["PS Vita", "Vita"]), "Sega Saturn", "Steam Deck", "Xbox Series S", "Sega Master System", "Sega Game Gear",
    ("Nintendo DSi", ["DSi"]), ("New Nintendo 3DS", []), ("Nintendo 2DS", ["2DS"]), "Nintendo Switch Lite", "Nintendo Switch OLED",
    "Virtual Boy", "Atari Jaguar", "Atari Lynx", "Atari 7800", "Atari 5200", "Neo Geo", "TurboGrafx-16", ("3DO Interactive Multiplayer", ["3DO"]),
    "Sega CD", "Sega 32X", "Magnavox Odyssey", "Intellivision", "ColecoVision", "Vectrex", "Philips CD-i", "Nokia N-Gage",
    "Game & Watch", "Ouya", "Nvidia Shield TV", "Google Stadia", "Amazon Luna", "Evercade", "Analogue Pocket", "PlayStation Portal",
    "Meta Quest", "Oculus Quest", "PlayStation VR", "Neo Geo Pocket", "WonderSwan", "Pippin", "Fairchild Channel F", "Nintendo 64DD",
    "Famicom Disk System", "Sega Pico", "Amiga CD32", "PC Engine", "Game.com", "Tapwave Zodiac", "Playdate", "Atari VCS", "Atari Flashback",
    "SNES Classic", "NES Classic Edition", "PlayStation Classic", "Sega Nomad", "Game Boy Micro", "Game Boy Pocket", "Pokémon Mini",
    "Tiger Game.com", "Microvision", "Casio Loopy", "Apple Bandai Pippin",
], closed=True, alias={"PS": "PlayStation", "Mega Drive": "Sega Genesis", "Xbox Series X|S": "Xbox Series X"})

core("p-board", [
    "Monopoly", "Chess", "Scrabble", ("Checkers", ["Draughts"]), ("Clue", ["Cluedo"]), "Candy Land", "Risk", "The Game of Life",
    "Sorry!", "Trouble", "Battleship", "Connect Four", "Chutes and Ladders", "Snakes and Ladders", "Backgammon", "Catan",
    "Ticket to Ride", "Operation", "Guess Who?", "Mouse Trap", "Trivial Pursuit", "Pictionary", "Stratego", "Othello",
    "Go", "Mancala", "Parcheesi", "Ludo", "Chinese checkers", "Yahtzee", "Jenga", "Pandemic", "Carcassonne", "Twister",
    "Hungry Hungry Hippos", "Mastermind", "Boggle", "Taboo", "Codenames", "Splendor", "Azul", "Dominion", "Diplomacy",
    "Axis & Allies", "Cranium", "Balderdash", "Scattergories", "Mahjong", "Shogi", "Xiangqi", "Agricola", "Terraforming Mars",
    "Gloomhaven", "Wingspan", "Dixit", "Small World", "Puerto Rico", "Power Grid", "7 Wonders", "Root", "Scythe",
    "Twilight Imperium", "Arkham Horror", "Betrayal at House on the Hill", "Kingdomino", "Patchwork", "Blokus", "Rummikub",
    "Hive", "Pente", "Nine men's morris", "Senet", "The Royal Game of Ur", "Hnefatafl", "Ouija", "Hotels", "Careers",
    "Mousetrap", "Payday", "Masterpiece", "Monopoly Junior", "Don't Break the Ice", "Perfection", "Kerplunk", "Sequence",
    "Qwirkle", "Clue Junior", "Cards Against Humanity",
], rel={"Cluedo": "Clue"}, alias={"Settlers of Catan": "Catan", "Game of Life": "The Game of Life", "Life": "The Game of Life", "Sorry": "Sorry!", "Guess Who": "Guess Who?"},
   plankton=["Monopoly", "Chess", "Scrabble", "Checkers", "Clue"])

core("p-cards", [
    "Poker", "Uno", "Solitaire", "Go Fish", "Blackjack", "Crazy Eights", "War", "Old Maid", "Rummy", "Hearts", "Spades",
    "Gin rummy", "Bridge", "Euchre", "Spit", "Slapjack", "Snap", "Cribbage", "Canasta", "Speed", "Spoons", "Egyptian Ratscrew",
    "President", "Texas hold 'em", "Baccarat", "Pinochle", "Whist", "Klondike", "FreeCell", "Spider Solitaire", "Pyramid",
    "Cheat", "Concentration", "Kings in the Corner", "Phase 10", "Skip-Bo", "Exploding Kittens", "Pig",
    "Rook", "Skat", "Durak", "Briscola", "Scopa", "Tarot", "Belote", "Mau-Mau", "Hanafuda", "Oh Hell", "Pitch", "Bezique",
    "Piquet", "Écarté", "Faro", "Mus", "Truco", "Sheepshead", "Schafkopf", "Jass", "Klaverjas", "Tichu", "Big Two", "Dou dizhu",
    "Golf", "Nertz", "Rummy 500", "Contract bridge", "Seven-card stud", "Omaha hold 'em", "Mao", "Bastra", "Tonk", "Bourré",
], alias={"Texas Holdem": "Texas hold 'em", "Twenty-one": "Blackjack", "21": "Blackjack", "I Doubt It": "Cheat", "Memory": "Concentration"})

core("p-musical", [
    "Hamilton", "The Phantom of the Opera", ("Les Misérables", ["Les Mis", "Les Miserables"]), "Wicked", "The Lion King", "Cats",
    "Grease", "Chicago", "Mamma Mia!", "The Sound of Music", "West Side Story", "Rent", "Hairspray", "Annie", "Cabaret",
    "Mary Poppins", "Dear Evan Hansen", "The Book of Mormon", "Fiddler on the Roof", "Into the Woods", "Oklahoma!",
    "Jesus Christ Superstar", "Joseph and the Amazing Technicolor Dreamcoat", "Hadestown", "Six", "Matilda the Musical",
    "Beauty and the Beast", "Aladdin", "Frozen", "Mean Girls", "Heathers", "Waitress", "Legally Blonde", "Evita",
    "Miss Saigon", "My Fair Lady", "Sweeney Todd", "Little Shop of Horrors", "The Rocky Horror Show", "Guys and Dolls",
    "South Pacific", "The King and I", "Carousel", "Hello, Dolly!", "A Chorus Line", "Spring Awakening", "Avenue Q",
    "Next to Normal", "In the Heights", "Kinky Boots", "Billy Elliot the Musical", "Moulin Rouge!",
    "Anastasia", "Newsies", "Hair", "Godspell", "Pippin", "Company", "Follies", "Sunday in the Park with George",
    "Starlight Express", "Chess", "Blood Brothers", "Oliver!", "The Producers", "Spamalot", "Shrek the Musical", "Beetlejuice",
    "Come From Away", "Be More Chill", "Waitress", "Once", "The Music Man", "Kiss Me, Kate", "Show Boat", "Gypsy",
    "Funny Girl", "Les Mis", "Dreamgirls", "The Wiz", "Bye Bye Birdie", "Damn Yankees", "Man of La Mancha", "Sunset Boulevard",
    "Aspects of Love", "Phantom", "Into the Woods", "Assassins", "Urinetown", "The Color Purple", "Jersey Boys", "School of Rock",
    "Charlie and the Chocolate Factory", "Back to the Future", "The Great Gatsby", "MJ the Musical", "& Juliet", "Tina",
    "Beautiful: The Carole King Musical", "Bat Out of Hell", "We Will Rock You", "American Idiot", "Fun Home", "The Prom",
    "Hedwig and the Angry Inch", "Natasha, Pierre & The Great Comet of 1812", "Merrily We Roll Along", "A Little Night Music",
    "Brigadoon", "Camelot", "The Pirates of Penzance", "The Mikado", "Kimberly Akimbo", "Suffs", "The Outsiders", "Maybe Happy Ending",
    "SpongeBob SquarePants: The Broadway Musical", "Something Rotten!", "The Last Five Years", "Bring It On", "Lysistrata Jones",
    "Ride the Cyclone", "Groundhog Day", "Calendar Girls", "Everybody's Talking About Jamie", "Six the Musical",
], alias={"Phantom of the Opera": "The Phantom of the Opera", "Mamma Mia": "Mamma Mia!", "Oklahoma": "Oklahoma!", "Matilda": "Matilda the Musical",
          "Joseph": "Joseph and the Amazing Technicolor Dreamcoat", "Book of Mormon": "The Book of Mormon", "Billy Elliot": "Billy Elliot the Musical",
          "Moulin Rouge": "Moulin Rouge!", "Hello Dolly": "Hello, Dolly!", "Rocky Horror": "The Rocky Horror Show", "Something Rotten": "Something Rotten!"},
   drop_core=["Les Mis", "Six the Musical", "Starkid", "Phantom"])

core("p-anime", [
    "Naruto", "One Piece", "Dragon Ball Z", "Pokémon", "Attack on Titan", "Death Note", "Demon Slayer: Kimetsu no Yaiba", "My Hero Academia",
    "Jujutsu Kaisen", "Sailor Moon", "Dragon Ball", "Fullmetal Alchemist: Brotherhood", "Hunter × Hunter", "Bleach", "One-Punch Man",
    "Cowboy Bebop", "Neon Genesis Evangelion", "Spy × Family", "Tokyo Ghoul", "Chainsaw Man", "Fullmetal Alchemist", "Naruto Shippuden",
    "Dragon Ball Super", "Sword Art Online", "Haikyu!!", "Yu-Gi-Oh!", "Digimon Adventure", "JoJo's Bizarre Adventure", "Fairy Tail",
    "Black Clover", "Code Geass", "Steins;Gate", "Mob Psycho 100", "Gintama", "Your Lie in April", "Toradora!", "Clannad",
    "Fruits Basket", "Ouran High School Host Club", "Cardcaptor Sakura", "Inuyasha", "Ghost in the Shell: Stand Alone Complex",
    "Akame ga Kill!", "Blue Lock", "Frieren: Beyond Journey's End", "The Promised Neverland", "Vinland Saga", "Made in Abyss",
    "Re:Zero − Starting Life in Another World", "Konosuba", "Mushoku Tensei", "That Time I Got Reincarnated as a Slime", "Dr. Stone",
    "Fire Force", "Soul Eater", "Hellsing", "Trigun", "Samurai Champloo", "Berserk", "Parasyte", "Erased", "Assassination Classroom",
    "The Seven Deadly Sins", "Kaguya-sama: Love Is War", "Oshi no Ko", "Bocchi the Rock!", "K-On!", "Lucky Star",
    "The Melancholy of Haruhi Suzumiya", "Azumanga Daioh", "Slam Dunk", "Captain Tsubasa", "Kuroko's Basketball", "Hajime no Ippo",
    "Yu Yu Hakusho", "Rurouni Kenshin", "Fist of the North Star", "Astro Boy", "Speed Racer", "Lupin the Third", "Doraemon",
    "Crayon Shin-chan", "Detective Conan", "Chibi Maruko-chan", "Sazae-san", "Anpanman", "Beyblade", "Bakugan", "Hamtaro",
    "Shaman King", "Kill la Kill", "Gurren Lagann", "FLCL", "Serial Experiments Lain", "Paranoia Agent", "Monster", "Mononoke",
    "Mushishi", "Natsume's Book of Friends", "March Comes In like a Lion", "Violet Evergarden", "Kakegurui", "Another",
    "Elfen Lied", "Higurashi When They Cry", "Psycho-Pass", "Darling in the Franxx", "Kaiju No. 8", "Solo Leveling", "Dandadan",
    "Hell's Paradise", "Mashle", "Zom 100", "Cyberpunk: Edgerunners", "Dorohedoro", "Tokyo Revengers", "Horimiya",
    "Komi Can't Communicate", "Nichijou", "Gakuen Babysitters", "Wolf's Rain", "Princess Tutu", "Revolutionary Girl Utena",
    "Mobile Suit Gundam", "Macross", "Ghost Stories", "Great Teacher Onizuka", "Initial D", "Golden Kamuy", "Dungeon Meshi",
    "Pluto", "Odd Taxi", "Ping Pong the Animation", "Kino's Journey", "Haibane Renmei", "Ergo Proxy",
], alias={"Shingeki no Kyojin": "Attack on Titan", "AOT": "Attack on Titan", "DBZ": "Dragon Ball Z", "JJK": "Jujutsu Kaisen", "MHA": "My Hero Academia",
          "Demon Slayer": "Demon Slayer: Kimetsu no Yaiba", "Kimetsu no Yaiba": "Demon Slayer: Kimetsu no Yaiba", "FMAB": "Fullmetal Alchemist: Brotherhood",
          "Hunter x Hunter": "Hunter × Hunter", "HxH": "Hunter × Hunter", "Spy x Family": "Spy × Family", "Evangelion": "Neon Genesis Evangelion",
          "SAO": "Sword Art Online", "Haikyuu": "Haikyu!!", "Yugioh": "Yu-Gi-Oh!", "Digimon": "Digimon Adventure", "JoJo": "JoJo's Bizarre Adventure",
          "Frieren": "Frieren: Beyond Journey's End", "Re:Zero": "Re:Zero − Starting Life in Another World", "Haruhi": "The Melancholy of Haruhi Suzumiya",
          "Case Closed": "Detective Conan", "Shin Chan": "Crayon Shin-chan", "Gundam": "Mobile Suit Gundam", "Delicious in Dungeon": "Dungeon Meshi",
          "Pokemon": "Pokémon", "Oshi no Ko": "Oshi no Ko", "Bocchi": "Bocchi the Rock!", "Kaguya-sama": "Kaguya-sama: Love Is War"})

core("p-bestpic", [
    "Titanic", "The Godfather", "Forrest Gump", "Casablanca", "Gladiator", "The Silence of the Lambs", "Schindler's List",
    "The Lord of the Rings: The Return of the King", "Gone with the Wind", "Oppenheimer", "Parasite", "Braveheart", "Rocky",
    "The Sound of Music", "One Flew Over the Cuckoo's Nest", "Ben-Hur", "The Godfather Part II", "Slumdog Millionaire",
    "The Departed", "No Country for Old Men", "Everything Everywhere All at Once", "American Beauty", "Chicago", "Rain Man",
    "Dances with Wolves", "Unforgiven", "A Beautiful Mind", "Million Dollar Baby", "The King's Speech", "12 Years a Slave",
    "Birdman", "Spotlight", "Moonlight", "The Shape of Water", "Green Book", "Nomadland", "CODA", "Anora", "Argo", "The Artist",
    "The Hurt Locker", "Crash", "Shakespeare in Love", "The English Patient", "Lawrence of Arabia", "West Side Story",
    "My Fair Lady", "The Apartment", "On the Waterfront", "All About Eve", "It Happened One Night", "The Sting", "Annie Hall",
    "Kramer vs. Kramer", "Ordinary People", "Chariots of Fire", "Gandhi", "Terms of Endearment", "Amadeus", "Out of Africa",
    "Platoon", "The Last Emperor", "Driving Miss Daisy", "The Deer Hunter", "Midnight Cowboy", "Patton", "The French Connection",
    "Oliver!", "In the Heat of the Night", "A Man for All Seasons", "Tom Jones", "The Bridge on the River Kwai", "Marty",
    "From Here to Eternity", "An American in Paris", "Hamlet", "Gentleman's Agreement", "The Best Years of Our Lives",
    "The Lost Weekend", "Going My Way", "Mrs. Miniver", "How Green Was My Valley", "Rebecca", "You Can't Take It with You",
    "The Life of Emile Zola", "The Great Ziegfeld", "Mutiny on the Bounty", "Cavalcade", "Grand Hotel", "Cimarron",
    "All Quiet on the Western Front", "The Broadway Melody", "Wings", "Around the World in 80 Days", "Gigi", "The Greatest Show on Earth",
    "All the King's Men", "Sunrise",
], drop_core=["Sunrise"], src_query="?item wdt:P166 wd:Q102427 . ?item wdt:P31 wd:Q11424 .",
   alias={"Return of the King": "The Lord of the Rings: The Return of the King", "Godfather Part II": "The Godfather Part II", "Godfather 2": "The Godfather Part II"})

core("p-dahl", [
    "Charlie and the Chocolate Factory", "Matilda", "The BFG", "James and the Giant Peach", "The Witches", "Fantastic Mr Fox",
    "The Twits", "George's Marvellous Medicine", "Charlie and the Great Glass Elevator", "Danny, the Champion of the World", "Esio Trot",
    "Boy", "Going Solo", "The Enormous Crocodile", "The Giraffe and the Pelly and Me", "The Magic Finger", "Revolting Rhymes",
    "Dirty Beasts", "Tales of the Unexpected", "Kiss Kiss", "Someone Like You", "The Gremlins", "The Minpins",
    "The Vicar of Nibbleswicke", "My Uncle Oswald", "The Wonderful Story of Henry Sugar", "Rhyme Stew", "Over to You",
    "Switch Bitch", "Sometime Never", "The Great Automatic Grammatizator", "Lamb to the Slaughter",
], closed=True, alias={"Fantastic Mr. Fox": "Fantastic Mr Fox", "BFG": "The BFG", "George's Marvelous Medicine": "George's Marvellous Medicine", "Danny the Champion of the World": "Danny, the Champion of the World"})

# ----------------------------------------------------------------------------- GEOGRAPHY
core("g-lake", [
    "Lake Superior", "Lake Michigan", "Lake Victoria", "Lake Tahoe", "Lake Huron", "Lake Erie", "Lake Ontario", "Loch Ness",
    "Lake Baikal", "Lake Titicaca", "Great Salt Lake", "Lake Geneva", "Lake Como", "Caspian Sea", "Lake Tanganyika", "Lake Malawi",
    "Crater Lake", "Lake Mead", "Lake Powell", "Lake Placid", "Lake Louise", "Lake Okeechobee", "Lake Champlain", "Lake Winnipeg",
    "Great Bear Lake", "Great Slave Lake", "Lake Garda", "Lake Lucerne", "Lake Constance", "Lake Bled", "Lake Chad", "Lake Nasser",
    "Lake Ladoga", "Lake Balaton", "Lake Maggiore", "Loch Lomond", "Windermere", "Lough Neagh", "Lake Toba", "Lake Biwa", "Lake Eyre",
    "Lake Taupō", "Lake Nicaragua", "Lake Maracaibo", "Lake Kivu", "Lake Turkana", "Lake Volta", "Lake Ohrid", "Lake Van",
    "Issyk-Kul", "Lake Inle", "Tonlé Sap", "Lake Hillier", "Lake Natron", "Lake Retba", "Lake Pontchartrain", "Lake George",
    "Lake Winnipesaukee", "Mono Lake", "Yellowstone Lake", "Lake Saint Clair", "Lake Simcoe", "Lake Athabasca", "Lake of the Woods",
    "Lake Vostok", "Lake Tekapo", "Lake Pukaki", "Lake Wakatipu", "Lake Atitlán", "Mälaren", "Vänern", "Vättern", "Saimaa",
    "Lake Peipus", "Lake Prespa", "Lake Skadar", "Lake Neusiedl", "Hallstätter See", "Königssee", "Lake Annecy", "Lake Iseo",
    "Lake Trasimeno", "Lake Albert", "Lake Edward", "Lake Kyoga", "Qinghai Lake", "Poyang Lake", "West Lake", "Lake Balkhash",
    "Aral Sea", "Lake Urmia", "Lake Sevan", "Sea of Galilee", "Lake Onega", "Lake Lanier", "Lake of the Ozarks", "Flathead Lake",
    "Lake Chelan", "Lake Washington", "Lake Minnetonka", "Lake Itasca", "Lake Manitoba", "Reindeer Lake", "Lake Nipissing",
], alias={"Lake Tahoe": "Lake Tahoe", "Tahoe": "Lake Tahoe", "Lac Léman": "Lake Geneva", "Lake Leman": "Lake Geneva", "Bodensee": "Lake Constance",
          "Lake Taupo": "Lake Taupō", "Lake Atitlan": "Lake Atitlán", "Lake Kinneret": "Sea of Galilee", "Lake Issyk-Kul": "Issyk-Kul",
          "Lake Malaren": "Mälaren", "Lake Vanern": "Vänern", "Lake Saimaa": "Saimaa", "Lake Hallstatt": "Hallstätter See", "Lake Nyasa": "Lake Malawi"})

# ----------------------------------------------------------------------------- FOOD
core("f-cheese", [
    ("Cheddar", ["Cheddar cheese"]), "Mozzarella", "Brie", ("Parmesan", ["Parmigiano-Reggiano", "Parmigiano"]), "Swiss cheese", "Gouda", "Feta",
    "Camembert", "Gruyère", "Provolone", "Ricotta", "Blue cheese", "American cheese", "Monterey Jack", "Colby", "Pepper Jack",
    "Cream cheese", "Cottage cheese", "Goat cheese", "Halloumi", "Mascarpone", "Stilton", "Roquefort", "Gorgonzola", "Emmental",
    "Manchego", "Havarti", "Muenster", "Edam", "Pecorino Romano", "Paneer", "Burrata", "Asiago", "Fontina", "Jarlsberg", "Wensleydale",
    "Red Leicester", "Double Gloucester", "Raclette", "Taleggio", "Comté", "Port Salut", "Limburger", "Queso fresco", "Cotija",
    "Oaxaca cheese", "String cheese", "Velveeta", "Colby-Jack", "Boursin", "Babybel", "Brunost", "Caerphilly", "Lancashire cheese",
    "Cheshire cheese", "Reblochon", "Époisses", "Pont-l'Évêque", "Mimolette", "Leerdammer", "Danish Blue", "Cambozola",
    "Grana Padano", "Scamorza", "Stracchino", "Robiola", "Labneh", "Quark", "Tilsit", "Casu marzu", "Kashkaval", "Sirene",
    "Bryndza", "Oscypek", "Queso blanco", "Chhena", "Sakura cheese", "Vacherin", "Morbier", "Saint Agur", "Shropshire Blue",
    "Cornish Yarg", "Stinking Bishop", "Pule cheese",
], alias={"Parmigiano Reggiano": "Parmesan", "Swiss": "Swiss cheese", "Jack": "Monterey Jack", "Muenster": "Muenster", "Munster": "Muenster"})

core("f-pasta", [
    "Spaghetti", "Penne", "Macaroni", ("Fettuccine", ["Fettucine", "Fettuccini"]), ("Lasagna", ["Lasagne"]), "Rigatoni", "Linguine",
    ("Farfalle", ["Bow tie pasta", "Bowtie"]), "Fusilli", "Ravioli", "Tortellini", "Rotini", "Ziti", "Orzo", "Angel hair",
    "Tagliatelle", "Pappardelle", "Gnocchi", "Orecchiette", "Conchiglie", "Shells", "Cavatappi", "Bucatini", "Vermicelli",
    "Capellini", "Ditalini", "Manicotti", "Cannelloni", "Rotelle", "Gemelli", "Campanelle", "Radiatori", "Cavatelli",
    "Paccheri", "Tortelloni", "Agnolotti", "Cappelletti", "Mafaldine", "Fregola", "Stelline", "Acini di pepe", "Anelli",
    "Strozzapreti", "Trofie", "Casarecce", "Garganelli", "Lumache", "Mezze maniche", "Pici", "Bigoli", "Tagliolini",
    "Spaghettini", "Bavette", "Malloreddus", "Corzetti", "Sorprese", "Calamarata", "Elbow macaroni", "Alphabet pasta",
    "Ditali", "Tubetti", "Penne rigate", "Ruote", "Lasagnette", "Fideo", "Mostaccioli", "Perciatelli", "Scialatielli",
], alias={"Bow ties": "Farfalle", "Angel hair pasta": "Angel hair", "Wagon wheels": "Rotelle", "Conchiglioni": "Conchiglie"})

core("f-bread", [
    "Baguette", ("Sourdough", ["Sourdough bread"]), "Bagel", "Croissant", ("Pita", ["Pita bread", "Pitta"]), "Naan", "Ciabatta",
    "Focaccia", "Rye bread", "Brioche", "Tortilla", "Cornbread", "Pumpernickel", "Challah", "Whole wheat bread", "White bread",
    "Banana bread", "Garlic bread", "Soda bread", "Flatbread", "English muffin", "Pretzel", "Bun", "Roll", "Biscuit",
    "Multigrain bread", "Brown bread", "Rice bread", "Matzo", "Lavash", "Chapati", "Roti", "Paratha", "Injera", "Arepa",
    "Pandesal", "Pan de muerto", "Bolillo", "Brötchen", "Stollen", "Panettone", "Pandoro", "Babka", "Bialy", "Zopf",
    "Fougasse", "Pain de mie", "Milk bread", "Melonpan", "Anpan", "Baozi", "Mantou", "Scallion pancake", "Simit", "Pide",
    "Lepinja", "Khachapuri", "Damper", "Bannock", "Crumpet", "Hot cross bun", "Teacake", "Barmbrack", "Cottage loaf",
    "Bloomer", "Farl", "Pan de coco", "Pão de queijo", "Bammy", "Johnnycake", "Hushpuppy", "Monkey bread", "Zucchini bread",
    "Spelt bread", "Gluten-free bread", "Sprouted bread", "Ezekiel bread", "Potato bread", "Malt loaf", "Grissini", "Breadstick",
    "Pan dulce", "Concha", "Kaiser roll", "Hoagie roll", "Hamburger bun", "Hot dog bun", "Puri", "Bhatura", "Kulcha", "Appam",
], alias={"French bread": "Baguette", "Wholemeal bread": "Whole wheat bread", "Matzah": "Matzo", "Pretzels": "Pretzel"})

core("f-dumpling", [
    "Gyoza", "Wonton", "Ravioli", "Pierogi", "Potsticker", "Xiaolongbao", ("Jiaozi", ["Chinese dumpling"]), "Mandu", "Momo",
    "Pelmeni", "Gnocchi", "Tortellini", "Empanada", "Samosa", "Har gow", ("Siu mai", ["Shumai", "Siomai"]), "Baozi", "Matzah ball",
    "Knödel", "Spätzle", "Khinkali", "Manti", "Vareniki", "Gnudi", "Kreplach", "Dumpling soup", "Chicken and dumplings",
    "Bánh bột lọc", "Modak", "Kozhukatta", "Pitha", "Takoyaki", "Dango", "Tangyuan", "Zongzi", "Wonton soup", "Pastizzi",
    "Kroppkaka", "Pyzy", "Halušky", "Bryndzové halušky", "Germknödel", "Kartoffelklöße", "Maultaschen", "Klepe", "Chuchvara",
    "Buuz", "Khuushuur", "Shishbarak", "Kibbeh", "Coxinha", "Fufu", "Banku", "Kenkey", "Apple dumpling", "Gulab jamun",
    "Shengjian mantou", "Crystal dumpling", "Soup dumpling", "Ham sui gok", "Cha siu bao", "Momos", "Gyoza", "Rissole",
], alias={"Pierogies": "Pierogi", "Perogies": "Pierogi", "Pot sticker": "Potsticker", "Dim sum dumpling": "Har gow", "Bao": "Baozi", "Matzo ball": "Matzah ball"},
   plankton=["Gyoza", "Wonton", "Ravioli", "Pierogi", "Potsticker"])

core("f-apple", [
    "Granny Smith", "Honeycrisp", "Gala", "Fuji", "Red Delicious", "Golden Delicious", "Pink Lady", "McIntosh", "Braeburn",
    "Jazz", "Envy", "Ambrosia", "Cosmic Crisp", "Jonagold", "Jonathan", "Empire", "Cortland", "Rome", "Macoun", "SweeTango",
    "Opal", "Cox's Orange Pippin", "Bramley", "Pink Pearl", "Crispin", "Mutsu", "Northern Spy", "Winesap", "Stayman",
    "Gravenstein", "Pippin", "Newtown Pippin", "Baldwin", "Rhode Island Greening", "Arkansas Black", "Snow Sweet",
    "Zestar!", "Paula Red", "Ginger Gold", "Lady Alice", "Kanzi", "Rubens", "Cripps Pink", "Royal Gala", "Discovery",
    "Egremont Russet", "Russet", "Worcester Pearmain", "Spartan", "Ida Red", "Elstar", "Boskoop", "Golden Russet",
    "Esopus Spitzenburg", "Roxbury Russet", "Calville Blanc d'Hiver", "Lady apple", "Snapdragon", "Rave", "Evercrisp",
    "Autumn Glory", "Kiku", "Sekai Ichi", "Orin", "Jonagored", "Topaz", "Pinova", "Ariane", "Smitten", "Koru", "Wild Twist",
], alias={"Honey Crisp": "Honeycrisp", "Mac": "McIntosh", "Cox": "Cox's Orange Pippin", "Bramley's Seedling": "Bramley"})

core("f-coffee", [
    "Latte", "Cappuccino", "Espresso", ("Americano", ["Caffè Americano"]), ("Mocha", ["Caffè mocha", "Mochaccino"]), "Flat white",
    "Macchiato", ("Iced coffee", []), "Cold brew", "Frappuccino", "Cortado", "Affogato", "Irish coffee", "Turkish coffee",
    "Black coffee", "Drip coffee", "Café au lait", "Red eye", "Ristretto", "Lungo", "Doppio", "Latte macchiato", "Caramel macchiato",
    "Pumpkin spice latte", "Vienna coffee", "Dalgona coffee", "Vietnamese iced coffee", "Café de olla", "Café bombón",
    "Espresso Romano", "Long black", "Piccolo", "Cafecito", "Café con leche", "Frappé", "Nitro cold brew", "Iced latte",
    "Breve", "Bulletproof coffee", "Galão", "Carajillo", "Mazagran", "Eiskaffee", "Kopi tubruk", "Kopi luwak",
    "Yuenyeung", "Egg coffee", "Greek frappé", "Shakerato", "Marocchino", "Bicerin", "Espresso con panna", "Cafe Cubano",
    "Pour-over coffee", "French press coffee", "Instant coffee", "Decaf", "Chai latte", "Dirty chai",
], closed=True, alias={"Cafe latte": "Latte", "Caffe latte": "Latte", "Cuban coffee": "Cafe Cubano", "Café Cubano": "Cafe Cubano", "Pumpkin spice": "Pumpkin spice latte", "PSL": "Pumpkin spice latte", "Espresso macchiato": "Macchiato"},
   drop_core=["Chai latte"])

core("f-noodle", [
    "Ramen", "Udon", "Soba", "Lo mein", ("Rice noodles", ["Rice noodle"]), "Egg noodles", "Chow mein", "Pad thai", "Glass noodles",
    "Vermicelli", "Instant noodles", "Somen", "Pho", "Rice vermicelli", "Hokkien mee", "Dan dan noodles", "Biangbiang noodles",
    "Lamian", "Knife-cut noodles", "Shirataki", "Japchae", "Naengmyeon", "Jjajangmyeon", "Laksa", "Mee goreng", "Char kway teow",
    "Pad see ew", "Bún", "Cellophane noodles", "Mung bean noodles", "Hor fun", "Ho fun", "Chow fun", "Yaki soba", "Yakisoba",
    "Hiyashi chuka", "Kishimen", "Champon", "Mi fen", "Mixian", "Kalguksu", "Ramyeon", "Spätzle", "Kluski", "Haluski",
    "Lokshen", "Fideo", "Sevai", "Idiyappam", "Shahe fen", "Wonton noodles", "Zha jiang mian", "Cold noodles", "Ants climbing a tree",
    "Lanzhou beef noodle soup", "Khao soi", "Mohinga", "Pancit", "Pancit canton", "Bihon", "Misua", "Ban mian", "Mee pok",
], alias={"Chow mien": "Chow mein", "Somen noodles": "Somen", "Sōmen": "Somen", "Pad Thai noodles": "Pad thai", "Cup noodles": "Instant noodles", "Cup Noodles": "Instant noodles"})

core("f-sausage", [
    ("Hot dog", ["Frankfurter", "Wiener"]), "Bratwurst", "Pepperoni", "Chorizo", "Salami", "Kielbasa", "Bologna", "Italian sausage",
    "Andouille", "Blood sausage", "Black pudding", "Cumberland sausage", "Lincolnshire sausage", "Bangers", "Knackwurst",
    "Weisswurst", "Liverwurst", "Mortadella", "Summer sausage", "Boudin", "Linguiça", "Merguez", "Saucisson", "Toulouse sausage",
    "Chipolata", "Cocktail sausage", "Vienna sausage", "Breakfast sausage", "Polish sausage", "Kabanos", "Landjäger",
    "Cervelat", "Currywurst", "Thüringer", "Nürnberger Rostbratwurst", "Bockwurst", "Mettwurst", "Teewurst", "Sujuk",
    "Lukanka", "Longaniza", "Botifarra", "Morcilla", "Sobrassada", "'Nduja", "Cotechino", "Soppressata", "Lap cheong",
    "Sai ua", "Sundae", "Boerewors", "Droëwors", "Kishka", "Krakowska", "Haggis", "White pudding", "Faggot", "Saveloy",
    "Lorne sausage", "Snags", "Loukaniko", "Klobása", "Kranjska klobasa", "Ćevapi", "Kolbász", "Lebanon bologna", "Goetta",
    "Scrapple", "Boudin blanc", "Andouillette", "Morteau sausage", "Diot", "Chinese sausage", "Longganisa",
], alias={"Hotdog": "Hot dog", "Brat": "Bratwurst", "Nduja": "'Nduja", "Black sausage": "Black pudding", "Polish kielbasa": "Kielbasa", "Banger": "Bangers"},
   drop_core=["Haggis", "Faggot", "Snags", "Sundae"], gem_replace={"Haggis": "'Nduja"},
   quips={"'Nduja": "A fiery Calabrian pork sausage so soft you spread it on toast."})


# ----------------------------------------------------------------------------- SCIENCE / TECH
core("s-font", [
    "Arial", "Times New Roman", ("Comic Sans MS", ["Comic Sans"]), "Helvetica", "Calibri", "Verdana", "Georgia", "Courier New",
    "Garamond", "Futura", "Cambria", "Tahoma", "Impact", "Papyrus", "Wingdings", "Gill Sans", "Baskerville", "Palatino",
    "Century Gothic", "Trebuchet MS", "Roboto", "Open Sans", "Lato", "Montserrat", "Segoe UI", "Franklin Gothic", "Bodoni",
    "Rockwell", "Didot", "Avenir", "Frutiger", "Univers", "Myriad", "Minion", "Book Antiqua", "Lucida Console", "Lucida Grande",
    "Consolas", "Menlo", "Monaco", "Courier", "Optima", "Akzidenz-Grotesk", "Clarendon", "Caslon", "Bembo", "Gotham",
    "Proxima Nova", "Inter", "Source Sans Pro", "Noto Sans", "Ubuntu", "San Francisco", "Comic Neue", "Brush Script",
    "Copperplate Gothic", "Trajan", "Johnston", "Transport", "Clearview", "Highway Gothic", "DIN", "Fraktur", "Old English Text MT",
    "Lobster", "Pacifico", "Bebas Neue", "Raleway", "Poppins", "Playfair Display", "Merriweather", "Fira Sans", "Arial Black",
    "Symbol", "Webdings", "Zapfino", "Zapf Dingbats", "Hobo", "Cooper Black", "Bauhaus", "Peignot", "Eurostile", "OCR-A",
    "Benguiat", "ITC Avant Garde", "Gill Sans Nova", "Aptos", "Segoe Script", "Chalkboard", "Marker Felt", "Jokerman", "Curlz MT",
], alias={"Comic Sans": "Comic Sans MS", "Times": "Times New Roman", "TNR": "Times New Roman", "Trebuchet": "Trebuchet MS", "SF Pro": "San Francisco"})

core("s-car", [
    "Toyota", "Ford", "Honda", "BMW", "Tesla", ("Chevrolet", ["Chevy"]), ("Mercedes-Benz", ["Mercedes", "Merc"]), ("Volkswagen", ["VW"]),
    "Audi", "Nissan", "Hyundai", "Kia", "Jeep", "Subaru", "Mazda", "Lexus", "Porsche", "Ferrari", "Lamborghini", "Dodge",
    "Volvo", "Cadillac", "GMC", "Ram", "Buick", "Lincoln", "Chrysler", "Acura", "Infiniti", "Jaguar", "Land Rover", "Mini",
    "Fiat", "Alfa Romeo", "Maserati", "Bentley", "Rolls-Royce", "Aston Martin", "McLaren", "Bugatti", "Peugeot", "Renault",
    "Citroën", "Škoda", "SEAT", "Opel", "Vauxhall", "Mitsubishi", "Suzuki", "Genesis", "Polestar", "Rivian", "Lucid",
    "Pontiac", "Saturn", "Oldsmobile", "Plymouth", "Hummer", "Saab", "Lotus", "Koenigsegg", "Pagani", "BYD", "Geely",
    "Tata", "Mahindra", "Maruti Suzuki", "Dacia", "Lada", "Holden", "Smart", "Cupra", "DS", "Lancia", "Abarth", "MG",
    "Rover", "Triumph", "Austin", "Morris", "Daewoo", "SsangYong", "Proton", "Perodua", "Chery", "Great Wall", "NIO", "XPeng",
    "Li Auto", "Zeekr", "Hongqi", "Datsun", "Scion", "Mercury", "DeLorean", "AMC", "Studebaker", "Packard", "Hudson", "Tucker",
    "Edsel", "Isuzu", "Daihatsu", "Fisker", "Spyker", "Rimac", "Bristol", "Morgan", "TVR", "Noble", "Caterham", "Ariel", "Hispano-Suiza",
    "Maybach", "Trabant", "Wartburg", "Zastava", "Yugo", "Moskvitch", "GAZ", "UAZ", "Tofaş", "Togg", "VinFast", "Pininfarina",
], alias={"Benz": "Mercedes-Benz", "Rolls Royce": "Rolls-Royce", "Citroen": "Citroën", "Skoda": "Škoda"})

core("s-mineral", [
    "Quartz", "Diamond", "Gold", "Talc", "Gypsum", "Feldspar", "Mica", "Calcite", "Graphite", "Halite", "Pyrite", "Magnetite",
    "Hematite", "Galena", "Fluorite", "Olivine", "Garnet", "Topaz", "Corundum", "Beryl", "Malachite", "Azurite", "Turquoise",
    "Silver", "Copper", "Sulfur", "Apatite", "Orthoclase", "Biotite", "Muscovite", "Hornblende", "Augite", "Tourmaline",
    "Dolomite", "Bauxite", "Cinnabar", "Chalcopyrite", "Sphalerite", "Cassiterite", "Rutile", "Zircon", "Spinel", "Kaolinite",
    "Serpentine", "Asbestos", "Barite", "Celestine", "Aragonite", "Rhodochrosite", "Chrysocolla", "Lapis lazuli", "Opal",
    "Jadeite", "Nephrite", "Kyanite", "Staurolite", "Epidote", "Labradorite", "Plagioclase", "Pyroxene", "Amphibole",
    "Chlorite", "Vermiculite", "Borax", "Trona", "Ilmenite", "Chromite", "Wolframite", "Scheelite", "Molybdenite", "Uraninite",
    "Platinum", "Bismuth", "Stibnite", "Realgar", "Orpiment", "Vanadinite", "Wulfenite", "Benitoite", "Painite", "Jadarite",
], alias={"Fool's gold": "Pyrite", "Rock salt": "Halite", "Sulphur": "Sulfur"})

core("s-probe", [
    "Voyager 1", "Voyager 2", ("Cassini–Huygens", ["Cassini", "Cassini-Huygens", "Cassini Huygens"]), "New Horizons", "Juno",
    "Pioneer 10", "Pioneer 11", "Galileo", "Rosetta", "Parker Solar Probe", "Mariner 4", "Mariner 10", "Viking 1", "Viking 2",
    "Magellan", "Messenger", "Dawn", "Stardust", "Deep Impact", "Hayabusa", "Hayabusa2", "OSIRIS-REx", "Luna 2", "Luna 9",
    "Venera 7", "Venera 13", "Mars Reconnaissance Orbiter", "Mars Global Surveyor", "Mars Odyssey", "MAVEN", "Mars Express",
    "Venus Express", "Ulysses", "SOHO", "Giotto", "Vega 1", "Vega 2", "Lunar Prospector", "LCROSS", "Lunar Reconnaissance Orbiter",
    "Chandrayaan-1", "Chandrayaan-2", "Chandrayaan-3", "Mangalyaan", "Tianwen-1", "Chang'e 4", "Chang'e 5", "Chang'e 6",
    "JUICE", "Europa Clipper", "Psyche", "Lucy", "DART", "BepiColombo", "Solar Orbiter", "InSight", "Phoenix", "Huygens",
    "Philae", "Akatsuki", "Hope", "Mars Pathfinder", "Mars Climate Orbiter", "Beagle 2",
    "Surveyor 1", "Ranger 7", "Pioneer Venus", "NEAR Shoemaker", "Deep Space 1", "Genesis",
], alias={"Cassini": "Cassini–Huygens", "Voyager": "Voyager 1", "Pioneer": "Pioneer 10", "Viking": "Viking 1", "MRO": "Mars Reconnaissance Orbiter"},
   rel={"Cassini": "Cassini–Huygens"})

core("s-os", [
    ("Microsoft Windows", ["Windows"]), ("macOS", ["Mac OS", "OS X", "Mac OS X"]), "Linux", "Android", "iOS", "Ubuntu", "Chrome OS",
    "iPadOS", "Unix", "MS-DOS", "Windows 10", "Windows 11", "Windows XP", "Windows 7", "Windows 95", "Windows Vista", "Windows 98",
    "Windows 8", "Debian", "Fedora", "Red Hat Enterprise Linux", "Linux Mint", "Arch Linux", "CentOS", "openSUSE", "Gentoo",
    "Kali Linux", "Manjaro", "elementary OS", "Pop!_OS", "Slackware", "FreeBSD", "OpenBSD", "NetBSD", "Solaris", "AIX", "HP-UX",
    "BlackBerry OS", "Symbian", "Windows Phone", "webOS", "Tizen", "HarmonyOS", "KaiOS", "Palm OS", "Sailfish OS", "Firefox OS",
    "watchOS", "tvOS", "visionOS", "Wear OS", "Fire OS", "BeOS", "Haiku", "OS/2", "AmigaOS", "RISC OS", "Classic Mac OS",
    "NeXTSTEP", "Plan 9", "Minix", "TempleOS", "ReactOS", "QNX", "VxWorks", "FreeRTOS", "Zephyr", "z/OS", "OpenVMS", "CP/M",
    "Multics", "Fuchsia", "SteamOS", "Raspberry Pi OS", "Xubuntu", "Kubuntu", "Lubuntu", "Zorin OS", "Tails", "Qubes OS", "Alpine Linux",
], alias={"Windows": "Microsoft Windows", "Mac": "macOS", "MacOS": "macOS", "ChromeOS": "Chrome OS", "DOS": "MS-DOS", "RHEL": "Red Hat Enterprise Linux", "Mac OS 9": "Classic Mac OS"})

core("s-social", [
    "Instagram", "TikTok", "Facebook", "Snapchat", "YouTube", ("X", ["Twitter"]), "Reddit", "Pinterest", "LinkedIn", "Discord",
    "WhatsApp", "Tumblr", "Threads", "Bluesky", "Twitch", "BeReal", "Telegram", "WeChat", "Weibo", "Douyin", "Myspace", "Vine",
    "Google+", "Mastodon", "Quora", "Clubhouse", "Periscope", "Friendster", "Bebo", "Orkut", "Xanga", "LiveJournal", "Hi5",
    "Flickr", "Vimeo", "Truth Social", "Parler", "Gab", "Nextdoor", "Yik Yak", "Kik", "Line", "Viber", "KakaoTalk", "VK",
    "Odnoklassniki", "Xiaohongshu", "Bilibili", "Kuaishou", "Lemon8", "Letterboxd", "Goodreads", "Strava", "Untappd",
    "DeviantArt", "Behance", "Dribbble", "Medium", "Substack", "Patreon", "OnlyFans", "Rumble", "Kick", "Steam", "Roblox",
    "Habbo", "Club Penguin", "Neopets", "Second Life", "Path", "Ello", "Peach", "Diaspora", "Minds", "MeWe", "Poparazzi",
    "Dispo", "Cara", "Vero", "Hive Social", "Post.news", "Spill", "Fediverse",
], alias={"Twitter": "X", "Insta": "Instagram", "IG": "Instagram", "FB": "Facebook", "Snap": "Snapchat", "Google Plus": "Google+", "RedNote": "Xiaohongshu", "Little Red Book": "Xiaohongshu"},
   drop_core=["Fediverse", "Steam", "Roblox"])

core("s-physics", [
    "Albert Einstein", "Marie Curie", "Niels Bohr", "Richard Feynman", "Max Planck", "Werner Heisenberg", "Erwin Schrödinger",
    "Paul Dirac", "Enrico Fermi", "Wilhelm Röntgen", "Peter Higgs", "Pierre Curie", "Ernest Rutherford", "J. J. Thomson",
    "Guglielmo Marconi", "Max Born", "Wolfgang Pauli", "Louis de Broglie", "James Chadwick", "Arthur Compton", "Steven Weinberg",
    "Murray Gell-Mann", "Subrahmanyan Chandrasekhar", "C. V. Raman", "Kip Thorne", "Roger Penrose", "Andrea Ghez", "Donna Strickland",
    "Maria Goeppert Mayer", "Anne L'Huillier", "John Bardeen", "William Shockley", "Lise Meitner", "Hendrik Lorentz",
    "Pieter Zeeman", "Henri Becquerel", "Albert A. Michelson", "Robert Millikan", "Ernest Lawrence", "Hideki Yukawa",
    "Sheldon Glashow", "Abdus Salam", "Frank Wilczek", "David Gross", "David Politzer", "Gerard 't Hooft", "François Englert",
    "Saul Perlmutter", "Brian Schmidt", "Adam Riess", "Rainer Weiss", "Barry Barish", "Arthur Ashkin", "Gérard Mourou",
    "James Peebles", "Michel Mayor", "Didier Queloz", "Reinhard Genzel", "Syukuro Manabe", "Klaus Hasselmann", "Giorgio Parisi",
    "Alain Aspect", "John Clauser", "Anton Zeilinger", "Pierre Agostini", "Ferenc Krausz", "John Hopfield", "Geoffrey Hinton",
    "Charles H. Townes", "Arno Penzias", "Robert Woodrow Wilson", "Eugene Wigner", "Hans Bethe", "Lev Landau", "Pyotr Kapitsa",
    "Igor Tamm", "Pavel Cherenkov", "Owen Chamberlain", "Emilio Segrè", "Luis Walter Alvarez", "Felix Bloch", "Edward Purcell",
    "Willis Lamb", "Polykarp Kusch", "Leon Cooper", "John Robert Schrieffer", "Brian Josephson", "Leo Esaki", "Ivar Giaever",
    "Dennis Gabor", "Nicolaas Bloembergen", "Arthur Schawlow", "Kai Siegbahn", "Carlo Rubbia", "Simon van der Meer",
    "Klaus von Klitzing", "Ernst Ruska", "Gerd Binnig", "Heinrich Rohrer", "Andre Geim", "Konstantin Novoselov",
    "Shuji Nakamura", "Isamu Akasaki", "Hiroshi Amano", "Takaaki Kajita", "Arthur B. McDonald", "Masatoshi Koshiba",
    "Raymond Davis Jr.", "Riccardo Giacconi", "Wolfgang Ketterle", "Eric Cornell", "Carl Wieman", "Steven Chu",
    "Claude Cohen-Tannoudji", "William Daniel Phillips", "Daniel C. Tsui", "Horst Ludwig Störmer", "Robert B. Laughlin",
    "Russell Hulse", "Joseph Hooton Taylor Jr.", "Martin Lewis Perl", "Frederick Reines", "Clifford Shull", "Bertram Brockhouse",
])


# ----------------------------------------------------------------------------- PEOPLE
EXTRA = {  # single answers the sources miss (all checked as real members of the set)
    "h-egypt": ["Horus", "Bastet"], "h-nobellit": ["Rudyard Kipling"], "h-pm": ["Liz Truss", "Rishi Sunak", "Keir Starmer"],
    "h-renaissance": ["Donatello", "Sandro Botticelli", "Hieronymus Bosch"], "h-signer": ["John Adams"],
}
core("h-monarch", [
    ("Elizabeth II", ["Queen Elizabeth II", "Queen Elizabeth"]), "Henry VIII", ("Queen Victoria", ["Victoria"]), ("Charles III", ["King Charles", "King Charles III"]),
    "Elizabeth I", ("William the Conqueror", ["William I"]), "Richard III", "George III", "Henry V", ("Richard I", ["Richard the Lionheart", "Richard the Lionhearted"]),
    ("John", ["King John"]), ("Mary I", ["Bloody Mary"]), "James I", "Charles I", "George VI", "Edward VIII", "Edward I", ("Anne", ["Queen Anne"]),
    "George V", "Edward VII", "Charles II", "Henry VII", "Edward VI", "Lady Jane Grey", "Henry II", ("William III", ["William of Orange"]), "Mary II",
    "James II", "George IV", "William IV", "George I", "George II", "Edward III", "Henry IV", "Henry VI", "Edward IV", "Richard II", "Henry III",
    "Edward II", "Edward V", ("Stephen", ["King Stephen"]), "Henry I", ("William II", ["William Rufus"]), ("Empress Matilda", ["Matilda"]),
], closed=True, alias={"Queen Elizabeth": "Elizabeth II", "Victoria": "Queen Victoria", "King Charles": "Charles III", "Elizabeth": "Elizabeth II"})

core("h-f1", [
    "Lewis Hamilton", "Michael Schumacher", "Ayrton Senna", "Max Verstappen", "Sebastian Vettel", "Fernando Alonso", "Niki Lauda",
    "Alain Prost", "Kimi Räikkönen", "Lando Norris", "Nigel Mansell", "Jenson Button", "Nico Rosberg", "James Hunt", "Juan Manuel Fangio",
    "Jackie Stewart", "Mika Häkkinen", "Damon Hill", "Mario Andretti", "Graham Hill", "Jim Clark", "Jacques Villeneuve", "Nelson Piquet",
    "Emerson Fittipaldi", "Jack Brabham", "Alberto Ascari", "Jochen Rindt", "Keke Rosberg", "John Surtees", "Jody Scheckter", "Alan Jones",
    "Phil Hill", "Denny Hulme", "Mike Hawthorn", "Nino Farina",
], alias={"Giuseppe Farina": "Nino Farina", "Kimi Raikkonen": "Kimi Räikkönen", "Mika Hakkinen": "Mika Häkkinen", "Schumacher": "Michael Schumacher"})

core("h-nbamvp", [
    "Michael Jordan", "LeBron James", "Stephen Curry", "Kobe Bryant", "Magic Johnson", "Larry Bird", "Shaquille O'Neal", "Kareem Abdul-Jabbar",
    "Tim Duncan", "Kevin Durant", "Giannis Antetokounmpo", "Nikola Jokić", "Wilt Chamberlain", "Bill Russell", "Allen Iverson", "Steve Nash",
    "Dirk Nowitzki", "James Harden", "Russell Westbrook", "Derrick Rose", "Joel Embiid", "Shai Gilgeous-Alexander", "Hakeem Olajuwon",
    "Kevin Garnett", "Charles Barkley", "Karl Malone", "David Robinson", "Moses Malone", "Julius Erving", "Oscar Robertson", "Bill Walton",
    "Bob McAdoo", "Dave Cowens", "Willis Reed", "Wes Unseld", "Bob Cousy", "Bob Pettit",
], alias={"Nikola Jokic": "Nikola Jokić", "SGA": "Shai Gilgeous-Alexander", "Dr. J": "Julius Erving", "Kareem": "Kareem Abdul-Jabbar", "Hakeem": "Hakeem Olajuwon"})


# ============================================================================= SECOND PASS
# Prompts whose encyclopedic top end was noisy (homonyms such as 'Don' or 'Pan' scoring as
# common English words, sub-classes and organisations leaking into a class query).

# ---- geography
core("g-africa", [], rare=["Central African Republic"])
core("g-landlocked", [], rare=["Central African Republic"])
core("g-euro", [], drop=["Zimbabwe"])
core("g-china", [
    "Russia", "India", "Mongolia", "North Korea", "Pakistan", "Vietnam", "Nepal", "Afghanistan", "Kazakhstan", "Laos",
    ("Myanmar", ["Burma"]), "Bhutan", "Kyrgyzstan", "Tajikistan",
], closed=True, clever=["Bhutan"])
core("g-desert", [
    "Sahara", "Gobi Desert", "Mojave Desert", "Kalahari Desert", "Atacama Desert", "Sonoran Desert", "Arabian Desert",
    ("Antarctic Desert", ["Antarctica", "Antarctic", "Antarctic polar desert"]), "Namib", "Thar Desert", "Death Valley",
    "Great Victoria Desert", "Chihuahuan Desert", "Taklamakan", "Great Basin Desert", "Negev", "Syrian Desert",
    ("Rub' al Khali", ["Empty Quarter"]), "Karakum Desert", "Kyzyl Kum", "Great Sandy Desert", "Simpson Desert", "Painted Desert",
    "Libyan Desert", "Nubian Desert", "Colorado Desert", "Black Rock Desert", "Patagonian Desert", "Dasht-e Lut", "Dasht-e Kavir",
], clever=["Antarctic Desert"])
core("g-ranges", [
    "Himalayas", "Alps", "Andes", "Rocky Mountains", "Appalachian Mountains", "Pyrenees", "Ural Mountains", "Sierra Nevada",
    "Atlas Mountains", "Carpathians", "Caucasus Mountains", "Cascade Range", "Dolomites", "Apennines", "Hindu Kush", "Karakoram",
    "Great Dividing Range", ("Southern Alps", ["Ka Tiritiri o te Moana"]), "Adirondack Mountains", "Blue Ridge Mountains",
    ("Tianshan Mountains", ["Tian Shan"]), "Altai Mountains", "Pamir Mountains", "Zagros Mountains", "Drakensberg", "Brooks Range",
    "Alaska Range", "Transantarctic Mountains", "Pennines", "Scandinavian Mountains", "Balkan Mountains", "Tatra Mountains",
    "Kunlun Mountains", "Black Forest", "Ardennes", "Vosges Mountains",
], drop=["Tibet", "Altiplano"], rel={"Southern Alps / Kā Tiritiri o te Moana": "Southern Alps"},
   alias={"Rockies": "Rocky Mountains", "Appalachians": "Appalachian Mountains", "Himalaya": "Himalayas", "Urals": "Ural Mountains"})
core("g-volcano", [
    "Mount Vesuvius", "Mount Etna", "Mount Fuji", "Mount St. Helens", "Mount Kilimanjaro", "Krakatoa", "Mauna Loa", "Kīlauea",
    "Mount Pinatubo", "Mauna Kea", "Mount Rainier", "Eyjafjallajökull", "Popocatépetl", "Mount Tambora", "Stromboli", "Mount Pelée",
    "Mount Erebus", "Mount Ararat", "Teide", "Cotopaxi", "Hekla", "Nevado del Ruiz", "Mount Hood", "Mount Shasta", "Sakurajima",
    "Mount Merapi", "Taal Volcano", "Mount Nyiragongo", "Parícutin", "Mayon", "Chimborazo", "Mount Agung", "Laki", "Mount Ruapehu",
    "Erta Ale", "Mount Damavand",
], drop=["Ball's Pyramid"], add=["Olympus Mons"],
   alias={"Kilimanjaro": "Mount Kilimanjaro", "Vesuvius": "Mount Vesuvius", "Etna": "Mount Etna", "Fuji": "Mount Fuji", "Krakatau": "Krakatoa", "Kilauea": "Kīlauea", "Mount Saint Helens": "Mount St. Helens", "Pinatubo": "Mount Pinatubo"})
core("g-sea", [
    "Mediterranean Sea", "Caribbean Sea", "Red Sea", "Black Sea", "Dead Sea", "Caspian Sea", "North Sea", "Baltic Sea",
    "South China Sea", "Arabian Sea", "Aegean Sea", "Adriatic Sea", "Sea of Japan", "Bering Sea", "Irish Sea", "Coral Sea",
    "Sargasso Sea", "Yellow Sea", "Tasman Sea", "Ionian Sea", "Tyrrhenian Sea", "Norwegian Sea", "Barents Sea", "East China Sea",
    "Sea of Marmara", "Sea of Azov", "Andaman Sea", "Java Sea", "Ross Sea", "Weddell Sea", "Celtic Sea", "Labrador Sea",
    "Beaufort Sea", "Greenland Sea", "Philippine Sea", "Sea of Okhotsk", "Kara Sea", "Laptev Sea", "White Sea",
], drop=["Indian Ocean", "Pacific Ocean", "Atlantic Ocean", "Arctic Ocean", "Southern Ocean", "World Ocean"],
   add=["Sea of Galilee", "Aral Sea", "Salton Sea"], alias={"Med": "Mediterranean Sea", "Mediterranean": "Mediterranean Sea", "Caribbean": "Caribbean Sea"})
core("g-rivers", [
    "Nile", "Amazon", "Mississippi", "Yangtze", "Danube", "Missouri", "Rhine", "Volga", "Mekong", "Ganges", "Congo", "Rio Grande",
    "Colorado", "Yellow River", "Indus", "Niger", "Zambezi", "Euphrates", "Tigris", "Columbia", "Yukon", "Ohio", "Mackenzie",
    "Saint Lawrence", "Murray", "Orinoco", "Paraná", "Arkansas", "Snake", "Brahmaputra", "Dnieper", "Elbe", "Loire", "Ural", "Amur",
    "Lena", "Yenisey", "Ob", "Irtysh", "Limpopo", "Orange", "Don", "Vistula", "Tagus", "Red River", "Irrawaddy River", "Oder", "Platte",
], alias={"Red": "Red River", "Ganga": "Ganges", "Yangtze River": "Yangtze", "St. Lawrence": "Saint Lawrence", "Yenisei": "Yenisey", "Parana": "Paraná"})
core("g-parks", [
    "Yellowstone", "Grand Canyon", "Yosemite", "Zion", "Grand Teton", "Glacier", "Rocky Mountain", "Great Smoky Mountains", "Acadia",
    "Arches", "Everglades", "Joshua Tree", "Bryce Canyon", "Death Valley", "Olympic", "Sequoia", "Denali", "Mount Rainier",
    "Shenandoah", "Badlands", "Big Bend", "Canyonlands", "Crater Lake", ("Hawaii Volcanoes", ["Hawaiʻi Volcanoes"]), "Redwood",
    "Mammoth Cave", "Carlsbad Caverns", "Capitol Reef", "Kings Canyon", "Glacier Bay", ("Haleakala", ["Haleakalā"]), "Hot Springs",
    "Saguaro", "Petrified Forest", "Mesa Verde", "Theodore Roosevelt", "Voyageurs", "Wind Cave", "White Sands", "Gateway Arch",
    "New River Gorge", "Indiana Dunes", "Cuyahoga Valley", "Congaree", "Biscayne", "Dry Tortugas", "Isle Royale", "Channel Islands",
    "Lassen Volcanic", "Pinnacles", "Great Sand Dunes", "Black Canyon of the Gunnison", "Great Basin", "Guadalupe Mountains",
    "North Cascades", "Kenai Fjords", "Katmai", "Kobuk Valley", "Lake Clark", ("Wrangell–St. Elias", ["Wrangell St Elias", "Wrangell-Saint Elias"]),
    "Gates of the Arctic", "American Samoa", "Virgin Islands",
], closed=True, plankton=["Yellowstone", "Grand Canyon", "Yosemite", "Zion"],
   alias={"Smoky Mountains": "Great Smoky Mountains", "Smokies": "Great Smoky Mountains", "Rocky Mountains": "Rocky Mountain", "Sequoia and Kings Canyon": "Sequoia"})

# ---- nature
core("n-bird", [
    "Eagle", "Owl", "Parrot", "Penguin", "Robin", "Crow", "Pigeon", "Flamingo", "Ostrich", "Hawk", "Bald eagle", "Hummingbird",
    ("Peacock", ["Peafowl", "Peahen", "Indian peafowl"]), "Blue jay", ("Cardinal", ["Northern cardinal"]), "Swan", "Duck",
    ("Seagull", ["Gull"]), "Sparrow", "Woodpecker", "Toucan", "Pelican", "Falcon", "Vulture", "Parakeet", ("Turkey", ["Wild turkey"]),
    "Emu", "Kiwi", "Raven", "Goose", "Stork", "Heron", "Kingfisher", "Magpie", "Canary", "Dove", "Starling", "Finch", "Swallow",
    "Puffin", "Albatross", "Cockatoo", "Macaw", "Condor", "Roadrunner", "Bluebird", "Mockingbird", "Wren", "Nightingale",
    "Peregrine falcon", ("Chicken", ["Hen", "Rooster"]), "Kookaburra", "Lyrebird", "Cassowary", "Hornbill", "Crane", "Ibis",
])
core("n-butterfly", [
    "Monarch butterfly", "Painted lady", "Swallowtail", "Red admiral", ("Peacock butterfly", ["Peacock"]), "Blue morpho",
    ("Cabbage white", ["Small white"]), "Viceroy", "Common brimstone", "Eastern tiger swallowtail", "Mourning cloak",
    "Queen Alexandra's birdwing", "Small tortoiseshell", "Comma", "Orange tip", "Glasswing butterfly", "Owl butterfly", "Common blue",
    "Holly blue", "Purple emperor", "Speckled wood", "Meadow brown", "Gatekeeper", "Zebra longwing", "Gulf fritillary",
    "Common buckeye", "Question mark", "Apollo", "Large white", "Small copper",
], alias={"Monarch": "Monarch butterfly", "Morpho": "Blue morpho", "Birdwing": "Queen Alexandra's birdwing", "Tiger swallowtail": "Eastern tiger swallowtail", "Brimstone": "Common brimstone", "Camberwell beauty": "Mourning cloak", "Buckeye": "Common buckeye"})
core("n-cat", [
    "Persian cat", "Siamese", "Maine coon", "Sphynx", "Bengal cat", "Ragdoll", "British Shorthair", "Scottish Fold", "Russian Blue",
    "Abyssinian", "Norwegian Forest Cat", "Siberian", "Birman cat", "Burmese", "American Shorthair", "Exotic Shorthair", "Devon Rex",
    "Cornish Rex", "Himalayan", "Savannah", "Manx", "Tonkinese", "Oriental Shorthair", "Bombay", "Egyptian Mau", "Turkish Angora",
    "Munchkin", "Ocicat", "Somali", "Balinese", "Chartreux", "Japanese Bobtail", "Selkirk Rex", "American Curl", "Toyger",
], alias={"Persian": "Persian cat", "Bengal": "Bengal cat", "Birman": "Birman cat", "Maine Coon cat": "Maine coon", "Sphinx": "Sphynx"})
core("n-cattle", [
    ("Holstein", ["Holstein Friesian", "Friesian"]), "Aberdeen Angus", "Hereford", "Jersey cattle", "Texas Longhorn", "Highland cattle",
    "Brahman cattle", "Charolais", "Limousin", "Simmental cattle", "Guernsey cattle", "Brown Swiss", "Belgian Blue", "Wagyu",
    "Ayrshire cattle", "Shorthorn", "Galloway cattle", "Belted Galloway", "Dexter cattle", "Zebu", "Ankole-Watusi", "Red Poll",
    "Chianina", "Gelbvieh", "Piedmontese", "Santa Gertrudis", "Brangus", "Beefmaster", "Normande",
], drop=["Beef cattle", "Dairy cattle", "Cattle"], alias={"Angus": "Aberdeen Angus", "Longhorn": "Texas Longhorn", "Watusi": "Ankole-Watusi", "Kobe": "Wagyu", "Highland cow": "Highland cattle", "Jersey": "Jersey cattle", "Guernsey": "Guernsey cattle", "Brahman": "Brahman cattle"})
core("n-chicken", [
    "Rhode Island Red", "Silkie", "Leghorn", "Plymouth Rock", "Orpington", "Wyandotte", "Australorp", "Brahma chicken", "Sussex",
    "Cochin", "Jersey Giant", "Polish", "Marans", "Araucana", "Ameraucana", "Easter Egger", "Cornish", "Hamburg", "Faverolles",
    "Barnevelder", "Welsummer", "Minorca", "Andalusian", "New Hampshire Red", "Naked neck", "Frizzle", "Sebright", "Dorking",
    "Langshan", "Malay", "Sultan", "Phoenix", "Onagadori", "Serama",
], alias={"Brahma": "Brahma chicken", "Buff Orpington": "Orpington", "Barred Rock": "Plymouth Rock", "Turken": "Naked neck"})
core("n-deer", [
    ("Reindeer", ["Caribou"]), "Moose", "Elk", "White-tailed deer", "Red deer", "Mule deer", "Roe deer", "European fallow deer",
    "Muntjac", "Sika deer", "Water deer", "Chital", "Pudú", "Père David's deer", "Sambar deer", "Irish elk", "Barasingha",
    "Marsh deer", "Tufted deer", "Hog deer",
], alias={"Fallow deer": "European fallow deer", "Axis deer": "Chital", "Spotted deer": "Chital", "Whitetail": "White-tailed deer", "Wapiti": "Elk", "Pudu": "Pudú", "Sambar": "Sambar deer"})
core("n-dog", [
    "Golden Retriever", "Labrador Retriever", "German Shepherd", "Poodle", "Bulldog", "Beagle", "Chihuahua", "Pug", "Dachshund",
    "Siberian Husky", "Rottweiler", "Boxer", "Great Dane", "Yorkshire Terrier", "French Bulldog", "Shih Tzu", "Border Collie",
    "Pomeranian", "Pembroke Welsh Corgi", "Dobermann", "Dalmatian", "Australian Shepherd", "Cocker Spaniel", "Maltese",
    "American Pit Bull Terrier", "St. Bernard", "Greyhound", "Bernese Mountain Dog", "Shiba Inu", "Akita", "Basset Hound",
    "Bloodhound", "Jack Russell Terrier", "Newfoundland dog", "Chow Chow", "Samoyed", "Rough Collie", "Bichon Frise",
    "Cavalier King Charles Spaniel", "Whippet", "Afghan Hound", "Miniature Schnauzer", "Boston Terrier", "Weimaraner",
    "English Mastiff", "Irish Wolfhound", "Alaskan Malamute", "Papillon",
], alias={"Lab": "Labrador Retriever", "Labrador": "Labrador Retriever", "Husky": "Siberian Husky", "Corgi": "Pembroke Welsh Corgi", "Doberman": "Dobermann", "Doberman Pinscher": "Dobermann", "Pit bull": "American Pit Bull Terrier", "Pitbull": "American Pit Bull Terrier", "Saint Bernard": "St. Bernard", "Yorkie": "Yorkshire Terrier", "Collie": "Rough Collie", "Schnauzer": "Miniature Schnauzer", "Mastiff": "English Mastiff", "Newfoundland": "Newfoundland dog", "Sausage dog": "Dachshund", "Frenchie": "French Bulldog"})
core("n-duck", [
    "Duck", "Goose", "Swan", "Mallard", "Canada Goose", "Mute Swan", "Black Swan", "Wood duck", "Mandarin Duck", "Muscovy duck",
    "Trumpeter swan", "Snow goose", "Common Eider", "Northern Pintail", "Northern shoveler", "Bufflehead", "Canvasback",
    "Egyptian Goose", "Greylag goose", "Barnacle goose", "Whooper swan", "Tundra swan", "Nene", "Ruddy Duck", "Harlequin duck",
    "Long-tailed Duck", "Smew", "Common goldeneye", "Eurasian teal", "Eurasian wigeon",
], alias={"Eider": "Common Eider", "Pintail": "Northern Pintail", "Shoveler": "Northern shoveler", "Goldeneye": "Common goldeneye", "Teal": "Eurasian teal", "Wigeon": "Eurasian wigeon", "Hawaiian goose": "Nene"})
core("n-frog", [
    "American bullfrog", "Poison dart frog", "Tree frog", "Cane toad", "Common frog", "Red-eyed tree frog", "Northern leopard frog",
    "Goliath frog", "Glass frog", "Common toad", "African clawed frog", "Golden poison frog", "Wood frog", "Spring peeper",
    "Natterjack toad", "Horned frog", "Surinam toad", "Tomato frog", "Darwin's frog", "Hairy frog", "Purple Frog", "Golden toad",
    "Common coquí", "Wallace's flying frog", "Green frog", "Fire-bellied toad", "Budgett's frog", "American toad",
], alias={"Bullfrog": "American bullfrog", "Leopard frog": "Northern leopard frog", "Poison arrow frog": "Poison dart frog", "Coqui": "Common coquí", "Pacman frog": "Horned frog", "Toad": "Common toad", "Frog": "Common frog"})
core("n-horse", [
    "Arabian horse", "Thoroughbred", "Mustang", "Clydesdale horse", "Shetland pony", "American Quarter Horse", "Appaloosa",
    "Friesian horse", "Shire horse", "Morgan horse", "Andalusian horse", "Percheron", "American Paint Horse",
    "Tennessee Walking Horse", "Lipizzan", "Icelandic horse", "Akhal-Teke", "Belgian horse", "Hanoverian horse", "Standardbred",
    "Welsh pony", "Connemara pony", "Haflinger", "Falabella", "Lusitano", "Paso Fino", "Trakehner", "Missouri Fox Trotter",
    "Fjord horse", "Exmoor pony", "Marwari horse", "Brumby",
], alias={"Arabian": "Arabian horse", "Clydesdale": "Clydesdale horse", "Quarter horse": "American Quarter Horse", "Friesian": "Friesian horse", "Shire": "Shire horse", "Andalusian": "Andalusian horse", "Paint horse": "American Paint Horse", "Lipizzaner": "Lipizzan", "Shetland": "Shetland pony", "Morgan": "Morgan horse"})
core("n-marsupial", [
    "Kangaroo", "Koala", "Wombat", "Opossum", "Tasmanian devil", "Wallaby", "Quokka", "Sugar glider", "Bandicoot", "Numbat",
    "Greater bilby", "Thylacine", "Quoll", "Common brushtail possum", "Tree-kangaroo", "Wallaroo", "Red kangaroo",
    "Eastern grey kangaroo", "Virginia opossum", "Pademelon", "Bettong", "Potoroo", "Cuscus", "Antechinus", "Honey possum",
    "Monito del monte",
], alias={"Bilby": "Greater bilby", "Tasmanian tiger": "Thylacine", "Possum": "Common brushtail possum", "Roo": "Kangaroo"})
core("n-owl", [
    "Western Barn Owl", "Snowy Owl", "Great Horned Owl", "Burrowing Owl", "Tawny owl", "Barred Owl", "Eurasian eagle-owl",
    "Eastern screech owl", "Elf Owl", "Spotted Owl", "Long-eared owl", "Short-eared owl", "Little Owl", "Great Grey Owl",
    "Northern saw-whet owl", "Pygmy owl", "Boreal Owl", "Blakiston's fish owl", "Spectacled owl", "Hawk Owl",
], alias={"Barn owl": "Western Barn Owl", "Eagle owl": "Eurasian eagle-owl", "Screech owl": "Eastern screech owl", "Saw-whet owl": "Northern saw-whet owl", "Great gray owl": "Great Grey Owl"})
core("n-parrot", [
    "Macaw", "Cockatoo", "Parakeet", "Budgerigar", "Grey Parrot", "Cockatiel", "Lovebird", "Kakapo", "Kea", "Amazon parrot",
    "Conure", "Rainbow lorikeet", "Scarlet macaw", "Blue-and-yellow macaw", "Hyacinth macaw", "Eclectus parrot", "Rosella", "Galah",
    "Monk Parakeet", "Carolina Parakeet", "Sulphur-crested cockatoo", "Lory", "Kākā", "Night parrot", "Spix's macaw",
], alias={"Budgie": "Budgerigar", "African grey": "Grey Parrot", "African grey parrot": "Grey Parrot", "Lorikeet": "Rainbow lorikeet", "Quaker parrot": "Monk Parakeet", "Kaka": "Kākā", "Kākāpō": "Kakapo"})
core("n-penguin", [
    "Emperor Penguin", "King Penguin", "Adelie penguin", "Gentoo Penguin", "Chinstrap Penguin", "Macaroni Penguin", "African Penguin",
    "Little Penguin", "Southern rockhopper penguin", "Humboldt Penguin", "Galápagos Penguin", "Magellanic Penguin",
    "Yellow-eyed Penguin", "Royal Penguin", "Fiordland penguin", "Snares penguin", "Erect-crested penguin",
], alias={"Rockhopper penguin": "Southern rockhopper penguin", "Rockhopper": "Southern rockhopper penguin", "Fairy penguin": "Little Penguin", "Blue penguin": "Little Penguin", "Adélie penguin": "Adelie penguin", "Jackass penguin": "African Penguin"})
core("n-raptor", [
    "Eagle", "Hawk", "Falcon", "Bald eagle", "Golden Eagle", "Peregrine falcon", "Vulture", "Osprey", "Common kestrel",
    "Red-tailed hawk", "Andean condor", "California condor", "Harpy eagle", "Kite", "Common buzzard", "Harrier", "Secretarybird",
    "Turkey vulture", "Eurasian sparrowhawk", "Northern goshawk", "Philippine Eagle", "Merlin", "Gyrfalcon", "Red Kite",
    "White-tailed Eagle", "Harris's hawk", "Cooper's hawk", "Bearded vulture", "Caracara", "Steller's sea eagle", "African Fish Eagle",
], alias={"Kestrel": "Common kestrel", "Condor": "Andean condor", "Buzzard": "Common buzzard", "Sparrowhawk": "Eurasian sparrowhawk", "Goshawk": "Northern goshawk", "Lammergeier": "Bearded vulture"})
core("n-rodent", [
    "Mouse", "Rat", "Squirrel", "Hamster", "Beaver", "Guinea pig", "Gerbil", "Chipmunk", "Porcupine", "Capybara", "Chinchilla",
    "Prairie dog", "Groundhog", "Gopher", "Vole", "Lemming", "Muskrat", "Naked mole-rat", "Dormouse", "Jerboa", "Marmot", "Degu",
    "Agouti", "Coypu", "Flying squirrel", "Red squirrel", "Eastern gray squirrel", "Brown rat", "House mouse",
    "Black rat", "Kangaroo rat", "Mara", "Springhare",
], alias={"Woodchuck": "Groundhog", "Grey squirrel": "Eastern gray squirrel", "Gray squirrel": "Eastern gray squirrel"})
core("n-shark", [
    "Great white shark", "Hammerhead shark", "Tiger shark", "Bull shark", "Whale shark", "Shortfin mako shark", "Nurse shark",
    "Megalodon", "Goblin shark", "Lemon shark", "Blue shark", "Basking shark", "Thresher shark", "Greenland shark",
    "Blacktip reef shark", "Sand tiger shark", "Wobbegong", "Leopard shark", "Angel shark", "Cookiecutter shark", "Frilled shark",
    "Megamouth shark", "Oceanic whitetip shark", "Great hammerhead", "Spiny dogfish", "Zebra shark", "Bonnethead", "Porbeagle",
    "Port Jackson shark", "Bluntnose sixgill shark", "Silky shark", "Epaulette shark",
], alias={"Great white": "Great white shark", "Mako shark": "Shortfin mako shark", "Mako": "Shortfin mako shark", "Hammerhead": "Hammerhead shark", "Dogfish": "Spiny dogfish", "Thresher": "Thresher shark", "Sixgill shark": "Bluntnose sixgill shark"})
core("n-snake", [
    "Cobra", "Python", "Rattlesnake", "Anaconda", "King cobra", "Black mamba", "Boa constrictor", "Garter snake", "Corn snake",
    "Viper", "Copperhead", ("Cottonmouth", ["Water moccasin"]), "Inland taipan", "Coral snake", "King snake", "Milk snake",
    "Grass snake", "Adder", "Mamba", "Taipan", "Sea snake", "Burmese python", "Ball python", "Reticulated python",
    "Green mamba", "Boomslang", "Gaboon viper", "Puff adder", "Sidewinder", "Bushmaster", "Fer-de-lance", "Eastern brown snake",
    "Tiger snake", "Hognose snake", "Rat snake", "Krait",
], alias={"Common European adder": "Adder", "Viper berus": "Adder", "Kingsnake": "King snake", "Boa": "Boa constrictor", "Green anaconda": "Anaconda", "Royal python": "Ball python"})
core("n-whale", [
    "Blue whale", ("Orca", ["Killer whale"]), "Humpback whale", "Bottlenose dolphin", "Sperm whale", ("Beluga whale", ["Beluga"]),
    "Narwhal", "Gray whale", "Minke whale", "Fin whale", "Right whale", "Bowhead whale", "Pilot whale", "Harbour porpoise", "Vaquita",
    "Amazon river dolphin", "Short-beaked Common Dolphin", "Spinner dolphin", "Risso's dolphin", "Dusky dolphin", "Hector's dolphin",
    "Irrawaddy dolphin", "False killer whale", "Cuvier's Beaked Whale", "Sei whale", "Bryde's whale", "Baiji", "Dall's porpoise",
], alias={"Humpback": "Humpback whale", "Common dolphin": "Short-beaked Common Dolphin", "Pink dolphin": "Amazon river dolphin", "Porpoise": "Harbour porpoise", "Harbor porpoise": "Harbour porpoise", "Grey whale": "Gray whale", "Dolphin": "Bottlenose dolphin"})
core("n-myth", [
    "Dragon", "Unicorn", "Phoenix", "Mermaid", "Vampire", "Werewolf", "Griffin", "Centaur", "Pegasus", ("Bigfoot", ["Sasquatch"]),
    ("Yeti", ["Abominable Snowman"]), "Kraken", ("Loch Ness Monster", ["Nessie"]), "Fairy", "Minotaur", "Cyclops", "Hydra", "Medusa",
    "Troll", "Goblin", "Sphinx", "Leprechaun", "Basilisk", "Chimera", "Cerberus", "Gargoyle", "Banshee", "Chupacabra", "Elf",
    "Dwarf", "Ogre", "Gnome", "Siren", "Harpy", "Satyr", "Faun", "Nymph", "Zombie", ("Genie", ["Jinn", "Djinn"]), "Golem",
    "Manticore", "Wendigo", "Kitsune", "Kelpie", "Selkie", "Thunderbird", "Mothman", "Jersey Devil", "Hippogriff", "Wyvern",
    "Cockatrice", "Roc", "Kappa", "Tengu", "Oni", "Naga", "Garuda", "Qilin", "Bunyip", "Jackalope", "Sea serpent", "Leviathan",
    "Behemoth", "Fenrir", "Sleipnir", "Jörmungandr", "Valkyrie", "Draugr", "Pixie", "Brownie", "Hobgoblin", "Imp", "Succubus",
    "Ghoul", "Wraith", "Lamia", "Gorgon", "Scylla", "Charybdis", "Typhon", "Nemean lion", "Yowie", "Baku", "Rusalka", "Domovoi",
    "Firebird", "Simurgh", "Bennu", "Ammit", "Mokele-mbembe", "Ogopogo",
], closed=True, alias={"Merman": "Mermaid", "Mermaids": "Mermaid", "Gryphon": "Griffin", "Griffon": "Griffin", "Faerie": "Fairy", "Pegasi": "Pegasus", "Jormungandr": "Jörmungandr", "Midgard Serpent": "Jörmungandr", "Fenris": "Fenrir", "Windigo": "Wendigo"})
core("n-gem", [
    "Diamond", "Ruby", "Emerald", "Sapphire", "Amethyst", "Pearl", "Opal", "Topaz", "Jade", "Garnet", "Turquoise", "Aquamarine",
    "Peridot", "Onyx", "Citrine", "Moonstone", "Tourmaline", "Lapis lazuli", "Tanzanite", "Quartz", "Rose quartz", "Amber",
    "Obsidian", "Agate", "Jasper", "Alexandrite", "Malachite", ("Tiger's eye", ["Tigers eye", "Tiger eye"]), "Coral", "Spinel",
    "Zircon", "Morganite", "Bloodstone", "Carnelian", "Smoky quartz", "Labradorite", "Jet", "Chrysoberyl", "Beryl", "Kunzite",
    "Sunstone", "Iolite", "Fluorite", "Rhodonite", "Sodalite", "Chalcedony", "Andalusite", "Benitoite", "Taaffeite", "Painite",
    "Red beryl", "Jadeite", "Nephrite", "Larimar", "Moldavite", "Ammolite", "Heliodor", "Demantoid", "Tsavorite", "Chrysoprase",
    "Rhodolite", "Hiddenite", ("Titanite", ["Sphene"]), "Kyanite", "Apatite", "Amazonite", "Aventurine", "Ametrine", "Prasiolite",
    "Musgravite", "Grandidierite", "Jeremejevite", "Poudretteite", "Hessonite", "Spessartine", "Pyrope", "Almandine", "Padparadscha",
    "Moissanite", "Charoite", "Sugilite", "Variscite", "Azurite", "Rhodochrosite", "Danburite", "Euclase", "Chrysocolla",
], closed=True, alias={"Lapis": "Lapis lazuli", "Diamonds": "Diamond"})
core("n-rock", [
    "Granite", "Marble", "Limestone", "Sandstone", "Basalt", "Obsidian", "Slate", "Pumice", "Shale", "Quartzite", "Chalk", "Coal",
    "Flint", "Gneiss", "Schist", "Conglomerate", "Breccia", "Gabbro", "Diorite", "Andesite", "Rhyolite", "Tuff",
    ("Dolomite", ["Dolostone"]), "Mudstone", "Siltstone", "Claystone", "Chert", "Travertine", "Tufa", "Soapstone", "Serpentinite",
    "Peridotite", "Kimberlite", "Pegmatite", "Porphyry", "Scoria", "Komatiite", "Anthracite", "Lignite", "Oil shale", "Phyllite",
    "Hornfels", "Amphibolite", "Eclogite", "Migmatite", "Mylonite", "Greywacke", "Arkose", "Coquina", "Oolite", "Rock salt",
    "Ironstone", "Banded iron formation", "Dunite", "Syenite", "Trachyte", "Dacite", "Phonolite", "Greenstone", "Larvikite",
    "Anorthosite", "Granodiorite", "Tonalite", ("Diabase", ["Dolerite"]), "Ignimbrite", "Perlite", "Marl", "Laterite", "Bauxite",
], closed=True, gem={"Coquina": "A rock made almost entirely of broken seashells. Florida's oldest fort, the Castillo de San Marcos, is built from it."},
   alias={"Graywacke": "Greywacke", "Halite": "Rock salt", "Lava rock": "Basalt"})
core("n-primate", [
    "Gorilla", "Chimpanzee", "Orangutan", "Baboon", "Lemur", "Gibbon", "Bonobo", "Mandrill", "Capuchin monkey", "Spider monkey",
    "Howler monkey", "Macaque", "Marmoset", "Tamarin", "Proboscis monkey", "Aye-aye", "Ring-tailed lemur", "Rhesus macaque",
    "Japanese macaque", "Squirrel monkey", "Golden lion tamarin", "Tarsier", "Slow loris", "Colobus", "Langur", "Gelada",
    "Vervet monkey", "Galago", "Siamang", "Uakari", "Golden snub-nosed monkey", "Mountain gorilla", "Sifaka", "Indri",
    "Pygmy marmoset", "Emperor tamarin", "Barbary macaque", "Night monkey", "Drill",
], text="Name a primate (other than us)",
   alias={"Chimp": "Chimpanzee", "Orangutang": "Orangutan", "Snow monkey": "Japanese macaque", "Capuchin": "Capuchin monkey", "Bush baby": "Galago", "Bushbaby": "Galago", "Owl monkey": "Night monkey", "Loris": "Slow loris", "Rhesus monkey": "Rhesus macaque"})
core("n-dino", [
    "Tyrannosaurus", "Triceratops", "Velociraptor", "Stegosaurus", "Brachiosaurus", "Spinosaurus", "Diplodocus", "Brontosaurus",
    "Ankylosaurus", "Allosaurus", "Parasaurolophus", "Iguanodon", "Pachycephalosaurus", "Apatosaurus", "Dilophosaurus",
    "Carnotaurus", "Giganotosaurus", "Argentinosaurus", "Gallimimus", "Compsognathus", "Deinonychus", "Utahraptor",
    "Therizinosaurus", "Oviraptor", "Protoceratops", "Styracosaurus", "Maiasaura", "Edmontosaurus", "Baryonyx", "Microraptor",
    "Archaeopteryx", "Megalosaurus", "Coelophysis", "Plateosaurus", "Mamenchisaurus", "Troodon",
], drop=["Smilodon"])

# ---- words
core("w-hindi", [], drop=["external links", "see also", "top", "multan", "references", "notes"])
core("w-spanish", [], rare=["key"], drop=["top", "california", "colorado", "caribbean", "florida", "montana", "nevada", "philippines", "sierra nevada",
                            "angeleno", "apache", "choctaw", "inca", "wop", "mulatto", "quadroon", "mustee", "latino", "hispano"])
core("w-phobia", [
    "Arachnophobia", "Claustrophobia", "Acrophobia", "Agoraphobia", "Trypophobia", "Coulrophobia", "Nyctophobia", "Glossophobia",
    "Aquaphobia", "Ophidiophobia", "Triskaidekaphobia", "Emetophobia", "Mysophobia", "Cynophobia", "Thalassophobia", "Technophobia",
    "Necrophobia", "Astraphobia", ("Hemophobia", ["Haemophobia", "Hematophobia"]), ("Aerophobia", ["Aviophobia"]), "Entomophobia",
    "Ornithophobia", "Atychiphobia", "Autophobia", "Phobophobia", "Nomophobia",
], keep_re=r"^\S+phobia$", drop=["gayphobia", "hijabophobia", "afrophobia", "endophobia"],
   alias={"Fear of spiders": "Arachnophobia", "Fear of heights": "Acrophobia", "Fear of clowns": "Coulrophobia", "Fear of the dark": "Nyctophobia", "Fear of flying": "Aerophobia", "Germophobia": "Mysophobia", "Fear of public speaking": "Glossophobia"})

# ---- pop culture
core("p-avengers", [
    "Iron Man", "Captain America", "Thor", "Hulk", "Black Widow", ("Hawkeye", ["Clint Barton"]), "Spider-Man", "Black Panther",
    "Scarlet Witch", "Vision", "Ant-Man", "Wasp", "Captain Marvel", "Falcon", "War Machine", "Doctor Strange", "Wolverine",
    "Quicksilver", "She-Hulk", "Ms. Marvel", "Winter Soldier", "Luke Cage", "Beast", "Shang-Chi", "Moon Knight", "Squirrel Girl",
], drop=["Doctor Doom", "Doctor Octopus", "Sandman", "Thunderbolt Ross"], fam="sl",
   alias={"Natasha Romanoff": "Black Widow", "Tony Stark": "Iron Man", "Steve Rogers": "Captain America", "Bruce Banner": "Hulk", "Wanda Maximoff": "Scarlet Witch", "Wanda": "Scarlet Witch", "Sam Wilson": "Falcon", "Rhodey": "War Machine", "T'Challa": "Black Panther", "Carol Danvers": "Captain Marvel", "Peter Parker": "Spider-Man", "Spiderman": "Spider-Man"})
core("p-beatles", [
    "Hey Jude", "Let It Be", "Yesterday", "Here Comes the Sun", "Come Together", "Yellow Submarine", ("Help!", ["Help"]),
    "All You Need Is Love", ("I Want to Hold Your Hand", ["I Want To Hold Your Hand"]), "Twist and Shout", "Eleanor Rigby",
    "A Hard Day's Night", "Something", "Penny Lane", "Strawberry Fields Forever", "Love Me Do", "Can't Buy Me Love",
    "She Loves You", "Lucy in the Sky with Diamonds", "Blackbird", "In My Life", "Get Back", "A Day in the Life", "Ob-La-Di, Ob-La-Da",
    "Octopus's Garden", "Paperback Writer", "Ticket to Ride", "With a Little Help from My Friends", "Revolution", "Helter Skelter",
    "Now and Then",
], alias={"Lucy in the Sky": "Lucy in the Sky with Diamonds", "Strawberry Fields": "Strawberry Fields Forever", "Obladi Oblada": "Ob-La-Di, Ob-La-Da", "Octopus Garden": "Octopus's Garden"})
core("p-bond", [
    "Goldfinger", "Casino Royale", "Skyfall", "Dr. No", "GoldenEye", "From Russia with Love", "Thunderball", "Live and Let Die",
    "The Spy Who Loved Me", "Moonraker", "Spectre", "Quantum of Solace", "No Time to Die", "You Only Live Twice", "Die Another Day",
    "The Man with the Golden Gun", "Tomorrow Never Dies", "The World Is Not Enough", "Octopussy", "A View to a Kill",
    "For Your Eyes Only", "Licence to Kill", "Diamonds Are Forever", "On Her Majesty's Secret Service", "The Living Daylights",
    "Never Say Never Again",
], alias={"Dr No": "Dr. No", "Doctor No": "Dr. No", "Golden Eye": "GoldenEye", "License to Kill": "Licence to Kill", "Quantum": "Quantum of Solace", "OHMSS": "On Her Majesty's Secret Service"})
core("p-hp", [
    "Harry Potter", "Hermione Granger", "Ron Weasley", "Albus Dumbledore", "Lord Voldemort", "Severus Snape", "Rubeus Hagrid",
    "Draco Malfoy", "Sirius Black", "Neville Longbottom", "Luna Lovegood", "Ginny Weasley", "Dobby", "Minerva McGonagall",
    "Fred Weasley", "George Weasley", "Bellatrix Lestrange", "Remus Lupin", "Dolores Umbridge", "Cedric Diggory", "Lucius Malfoy",
    "Hedwig", "Molly Weasley", "Arthur Weasley", "Peter Pettigrew", "Cho Chang", "Lily Potter", "James Potter", "Dudley Dursley",
    "Vernon Dursley", "Petunia Dursley", "Nearly Headless Nick", "Gilderoy Lockhart", "Argus Filch", "Mad-Eye Moody", "Kreacher",
    "Nymphadora Tonks", "Percy Weasley", "Bill Weasley", "Charlie Weasley", "Moaning Myrtle", "Fleur Delacour", "Viktor Krum",
    "Quirinus Quirrell", "Horace Slughorn", "Sybill Trelawney", "Peeves",
], alias={"Voldemort": "Lord Voldemort", "Dumbledore": "Albus Dumbledore", "Snape": "Severus Snape", "Hagrid": "Rubeus Hagrid", "Hermione": "Hermione Granger", "Ron": "Ron Weasley", "McGonagall": "Minerva McGonagall", "Mad Eye Moody": "Mad-Eye Moody", "Alastor Moody": "Mad-Eye Moody", "Tonks": "Nymphadora Tonks", "Wormtail": "Peter Pettigrew", "Quirrell": "Quirinus Quirrell", "Professor Quirrell": "Quirinus Quirrell", "Trelawney": "Sybill Trelawney"})
core("p-mj", [
    "Thriller", "Billie Jean", "Beat It", "Smooth Criminal", "Bad", "Black or White", "Man in the Mirror", "Don't Stop 'Til You Get Enough",
    "Rock with You", "The Way You Make Me Feel", "Remember the Time", "Heal the World", "They Don't Care About Us", "Earth Song",
    "Wanna Be Startin' Somethin'", "Dirty Diana", "Human Nature", "P.Y.T. (Pretty Young Thing)", "You Are Not Alone",
    "Scream", "Leave Me Alone", "Off the Wall", "Ben", "Liberian Girl", "Say Say Say", "The Girl Is Mine",
    "Will You Be There", "You Rock My World", "Jam", "In the Closet", "Speed Demon", "Another Part of Me", "Dangerous",
], alias={"PYT": "P.Y.T. (Pretty Young Thing)", "Pretty Young Thing": "P.Y.T. (Pretty Young Thing)", "Don't Stop Til You Get Enough": "Don't Stop 'Til You Get Enough", "Wanna Be Starting Something": "Wanna Be Startin' Somethin'"})
core("p-simpsons", [
    "Homer Simpson", "Bart Simpson", "Marge Simpson", "Lisa Simpson", "Maggie Simpson", "Mr. Burns", "Ned Flanders",
    "Milhouse Van Houten", "Apu Nahasapeemapetilon", "Moe Szyslak", "Krusty the Clown", "Principal Skinner", "Barney Gumble",
    "Chief Wiggum", "Ralph Wiggum", "Waylon Smithers", "Sideshow Bob", "Nelson Muntz", "Grampa Simpson", "Patty Bouvier",
    "Selma Bouvier", "Comic Book Guy", "Dr. Hibbert", "Edna Krabappel", "Groundskeeper Willie", "Otto Mann", "Santa's Little Helper",
    "Snowball II", "Lenny Leonard", "Carl Carlson", "Martin Prince", "Kent Brockman", "Mayor Quimby", "Dr. Nick", "Fat Tony",
    "Troy McClure", "Lionel Hutz", "Professor Frink", "Itchy", "Scratchy", "Hans Moleman", "Disco Stu", "Cletus Spuckler",
    "Sideshow Mel", "Superintendent Chalmers", "Jimbo Jones", "Rod Flanders", "Todd Flanders", "Mona Simpson", "Frank Grimes",
], alias={"Homer": "Homer Simpson", "Bart": "Bart Simpson", "Marge": "Marge Simpson", "Lisa": "Lisa Simpson", "Maggie": "Maggie Simpson", "Flanders": "Ned Flanders", "Milhouse": "Milhouse Van Houten", "Apu": "Apu Nahasapeemapetilon", "Moe": "Moe Szyslak", "Krusty": "Krusty the Clown", "Smithers": "Waylon Smithers", "Abe Simpson": "Grampa Simpson", "Grandpa Simpson": "Grampa Simpson", "Willie": "Groundskeeper Willie", "Mrs. Krabappel": "Edna Krabappel", "Frink": "Professor Frink", "Skinner": "Principal Skinner", "Wiggum": "Chief Wiggum", "Nelson": "Nelson Muntz", "Barney": "Barney Gumble", "Montgomery Burns": "Mr. Burns", "Mr Burns": "Mr. Burns"})
core("p-sitcom", [
    "Friends", "The Office", "Seinfeld", "The Big Bang Theory", "How I Met Your Mother", "Parks and Recreation", "Modern Family",
    "Brooklyn Nine-Nine", "Cheers", "Frasier", "Full House", "The Fresh Prince of Bel-Air", "Everybody Loves Raymond",
    "Two and a Half Men", "I Love Lucy", "Arrested Development", "Curb Your Enthusiasm", "It's Always Sunny in Philadelphia",
    "The Golden Girls", "Malcolm in the Middle", "That '70s Show", "Scrubs", "New Girl", "Community", "30 Rock",
    "Abbott Elementary", "Ted Lasso", "Will & Grace", "Married... with Children", "Family Matters", "Happy Days", "M*A*S*H",
    "The Brady Bunch", "Home Improvement", "Sex and the City", "Silicon Valley", "Veep", "The King of Queens", "Superstore",
    "Young Sheldon", "The Good Place",
], alias={"Fresh Prince": "The Fresh Prince of Bel-Air", "Always Sunny": "It's Always Sunny in Philadelphia", "MASH": "M*A*S*H", "That 70s Show": "That '70s Show", "Parks and Rec": "Parks and Recreation", "B99": "Brooklyn Nine-Nine", "HIMYM": "How I Met Your Mother", "Big Bang Theory": "The Big Bang Theory"})
core("p-spongebob", [
    "SpongeBob SquarePants", "Patrick Star", "Squidward Tentacles", "Mr. Krabs", "Sandy Cheeks", "Plankton", "Gary the Snail",
    "Mrs. Puff", "Pearl Krabs", "Karen", "Larry the Lobster", "Mermaid Man", "Barnacle Boy", "The Flying Dutchman", "King Neptune",
    "Squilliam Fancyson", "Bubble Bass", "Man Ray", "DoodleBob", "Patchy the Pirate", "Potty the Parrot", "Old Man Jenkins",
    "Dirty Bubble", "Fred", "Kevin C. Cucumber", "Painty the Pirate", "Mystery", "Mama Krabs",
], alias={"SpongeBob": "SpongeBob SquarePants", "Spongebob": "SpongeBob SquarePants", "Patrick": "Patrick Star", "Squidward": "Squidward Tentacles", "Mr Krabs": "Mr. Krabs", "Eugene Krabs": "Mr. Krabs", "Sandy": "Sandy Cheeks", "Gary": "Gary the Snail", "Pearl": "Pearl Krabs", "Squilliam": "Squilliam Fancyson", "Flying Dutchman": "The Flying Dutchman"})
core("p-starwars", [
    "Luke Skywalker", "Darth Vader", "Han Solo", "Princess Leia", "Yoda", "Chewbacca", "Obi-Wan Kenobi", "R2-D2", "C-3PO",
    "Anakin Skywalker", "Palpatine", "Kylo Ren", "Rey", "Boba Fett", "Jabba the Hutt", "Darth Maul", "Padmé Amidala", "Lando Calrissian",
    "Finn", "BB-8", "Grogu", "The Mandalorian", "Mace Windu", "Count Dooku", "Qui-Gon Jinn", "Ahsoka Tano", "Jar Jar Binks",
    "Poe Dameron", "General Grievous", "Admiral Ackbar", "Wedge Antilles", "Jango Fett", "Greedo", "Captain Rex", "Cassian Andor",
    "Ewok", "Wicket W. Warrick", "Grand Moff Tarkin",
], alias={"Leia": "Princess Leia", "Leia Organa": "Princess Leia", "Emperor Palpatine": "Palpatine", "Darth Sidious": "Palpatine", "The Emperor": "Palpatine", "Chewie": "Chewbacca", "Obi Wan": "Obi-Wan Kenobi", "Baby Yoda": "Grogu", "Mando": "The Mandalorian", "Din Djarin": "The Mandalorian", "Padme": "Padmé Amidala", "Ben Solo": "Kylo Ren", "Lando": "Lando Calrissian", "Jabba": "Jabba the Hutt", "Tarkin": "Grand Moff Tarkin", "R2D2": "R2-D2", "C3PO": "C-3PO", "BB8": "BB-8", "Ackbar": "Admiral Ackbar", "Wicket": "Wicket W. Warrick"})
core("p-tswift", [
    "Shake It Off", "Love Story", "Blank Space", "You Belong with Me", "Anti-Hero", "Cruel Summer", "We Are Never Ever Getting Back Together",
    "All Too Well", "Bad Blood", "Style", "Wildest Dreams", "Look What You Made Me Do", "22", "Delicate", "Cardigan", "Lover",
    "Willow", "Our Song", "Teardrops on My Guitar", "Fifteen", "Mine", "Red", "I Knew You Were Trouble", "Enchanted", "Fearless",
    "Back to December", "Mean", "Getaway Car", "Karma", "Fortnight", "The Fate of Ophelia", "Bejeweled", "August", "Exile",
    "Me!", "The Man", "Paper Rings", "End Game", "...Ready for It?", "Champagne Problems", "Midnight Rain", "Lavender Haze",
], alias={"I Knew You Were Trouble.": "I Knew You Were Trouble", "Ready for It": "...Ready for It?", "Anti Hero": "Anti-Hero", "We Are Never Getting Back Together": "We Are Never Ever Getting Back Together"})
core("p-minecraft", [
    "Creeper", "Zombie", "Skeleton", "Enderman", "Spider", "Ender Dragon", "Pig", "Cow", "Sheep", "Chicken", "Villager", "Wither",
    "Ghast", "Wolf", "Slime", "Witch", "Blaze", "Iron Golem", "Cat", "Horse", "Pillager", "Piglin", "Warden", "Axolotl", "Bee", "Fox",
    "Squid", "Wither Skeleton", "Zombified Piglin", "Phantom", "Drowned", "Magma Cube", "Silverfish", "Cave Spider", "Guardian",
    "Elder Guardian", "Shulker", "Endermite", "Evoker", "Vindicator", "Ravager", "Vex", "Husk", "Stray", "Llama", "Wandering Trader",
    "Trader Llama", "Parrot", "Panda", "Polar Bear", "Turtle", "Dolphin", "Rabbit", "Ocelot", "Mooshroom", "Goat", "Frog", "Tadpole",
    "Allay", "Camel", "Sniffer", "Armadillo", "Breeze", "Bogged", "Hoglin", "Zoglin", "Strider", "Piglin Brute", "Glow Squid", "Bat",
    "Cod", "Salmon", "Pufferfish", "Tropical Fish", "Donkey", "Mule", "Skeleton Horse", "Zombie Horse", "Snow Golem",
    "Zombie Villager", "Chicken Jockey", "Spider Jockey", "Illusioner", "Giant", "Creaking", "Happy Ghast", "Copper Golem",
], closed=True, alias={"Zombie Pigman": "Zombified Piglin", "Pigman": "Zombified Piglin", "Snowman": "Snow Golem", "Dragon": "Ender Dragon", "Golem": "Iron Golem", "Mushroom cow": "Mooshroom"})

# ---- food
core("f-soda", [
    "Coca-Cola", "Pepsi", "Sprite", "Dr Pepper", "Fanta", "Mountain Dew", "7 Up", "Root beer", "Ginger ale", "Diet Coke",
    ("Coke Zero", ["Coca-Cola Zero Sugar", "Coke Zero Sugar"]), "Canada Dry", "A&W Root Beer", "Crush", "Sunkist", "Mug Root Beer",
    "Barq's", "Squirt", "Fresca", "Cream soda", "Irn-Bru", "Tango", "Big Red", "Faygo", "Jarritos", "Inca Kola", "Vimto",
    "Dr. Brown's", "RC Cola", "Shasta", "Sierra Mist", "Starry", "Surge", "Tab", "Moxie", "Sun Drop", "Cheerwine", "Mello Yello",
    "Orangina", "Schweppes", "Lilt", "Ramune", "Mirinda", "Pepsi Max", "Diet Pepsi", "Cherry Coke", "Vanilla Coke", "Tonic water",
    "Club soda", "Cola", "Lemonade", "Olipop", "Poppi", "Jones Soda", "Stewart's", "IBC Root Beer", "Bundaberg", "Ting", "Kola Champagne",
    "Guaraná Antarctica", "Mezzo Mix", "Afri-Cola", "Club-Mate", "Almdudler", "Appletiser", "Kinnie", "Thums Up", "Limca", "Mountain Dew Code Red",
], closed=True, alias={"Coke": "Coca-Cola", "Mtn Dew": "Mountain Dew", "7UP": "7 Up", "Seven Up": "7 Up", "Dr. Pepper": "Dr Pepper", "Irn Bru": "Irn-Bru", "Barqs": "Barq's", "Royal Crown Cola": "RC Cola", "Soda water": "Club soda", "Guarana": "Guaraná Antarctica"})
core("f-nut", [
    "Peanut", "Almond", "Walnut", "Cashew", "Pecan", "Pistachio", "Hazelnut", "Macadamia", "Brazil nut", "Pine nut", "Chestnut",
    "Coconut", "Acorn", "Kola nut", "Candlenut", ("Areca nut", ["Betel nut"]), "Ginkgo nut", "Beech", "Butternut", "Hickory nut", "Tiger nut",
    "Pili nut", "Monkey-puzzle nut", "Bunya nut", "Kukui nut", "Mongongo", "Marula", "Shea nut", "Water chestnut",
], drop=["Jack nuts", "Chinese olive", "Cold-tolerant", "Soybean", "Stone pine", "Korean pine", "Peanut tree", "European beech", "European hazelnut", "Apricot"],
   alias={"Almonds": "Almond", "Walnuts": "Walnut", "Cashews": "Cashew", "Pecans": "Pecan", "Hazelnuts": "Hazelnut", "Pine nuts": "Pine nut", "Peanuts": "Peanut", "Filbert": "Hazelnut", "Macadamia nut": "Macadamia"})
core("f-citrus", [
    "Orange", "Lemon", "Lime", "Grapefruit", "Tangerine", "Clementine", "Mandarin orange", "Kumquat", "Yuzu", "Pomelo", "Blood orange",
    "Key lime", "Satsuma", "Citron", "Meyer lemon", "Bergamot orange", "Ugli fruit", "Finger lime", "Calamansi", "Buddha's hand",
    "Kaffir lime", "Navel orange", "Tangelo", "Sudachi", "Dekopon", "Bitter orange", "Persian lime", "Sweet lime",
], drop=["Persian lime tree"], drop_re=r"×|^Citrus\b|^Citrinos",
   alias={"Mandarin": "Mandarin orange", "Kaffir": "Kaffir lime", "Makrut lime": "Kaffir lime", "Seville orange": "Bitter orange", "Bergamot": "Bergamot orange", "Cumquat": "Kumquat", "Calamondin": "Calamansi", "Shaddock": "Pomelo"})
core("f-fruit", [
    "Apple", "Banana", "Orange", "Strawberry", "Grape", "Watermelon", "Pineapple", "Mango", "Blueberry", "Peach", "Pear", "Cherry",
    "Kiwi", "Lemon", "Raspberry", "Plum", "Coconut", "Papaya", "Pomegranate", "Lime", "Cantaloupe", "Blackberry", "Apricot",
    "Grapefruit", "Avocado", "Fig", "Tomato", "Cranberry", "Nectarine", "Honeydew", "Dragon fruit", "Durian", "Lychee",
    "Passion fruit", "Guava", "Star fruit", "Persimmon", "Tangerine", "Jackfruit", "Date", "Gooseberry", "Rambutan", "Mangosteen",
], alias={"Kiwifruit": "Kiwi", "Kiwi fruit": "Kiwi", "Carambola": "Star fruit", "Pitaya": "Dragon fruit", "Litchi": "Lychee", "Rockmelon": "Cantaloupe"})
core("f-spice", [
    "Black pepper", "Cinnamon", "Basil", "Oregano", "Paprika", "Cumin", "Turmeric", "Ginger", "Garlic", "Nutmeg", "Rosemary",
    "Thyme", "Parsley", "Mint", "Saffron", "Vanilla", "Chili pepper", "Cayenne pepper", "Clove", "Dill", "Sage", "Coriander",
    "Cardamom", "Bay leaf", "Chives", "Tarragon", "Fennel", "Allspice", "Star anise", "Anise", "Marjoram", "Mustard", "Fenugreek",
    "Lemongrass", "Sumac", "Caraway", "Juniper berry", "Wasabi", "Horseradish", "Lavender",
], drop=["China", "Jasmine", "Salt", "Water-pepper", "Mallow", "Allium"],
   alias={"Pepper": "Black pepper", "Cloves": "Clove", "Cilantro": "Coriander", "Bay leaves": "Bay leaf", "Chilli": "Chili pepper", "Cayenne": "Cayenne pepper"})
core("f-veg", [
    "Carrot", "Broccoli", "Potato", "Lettuce", "Spinach", "Onion", "Tomato", "Cucumber", "Bell pepper", "Celery", "Corn", "Pea",
    "Cabbage", "Cauliflower", "Zucchini", "Eggplant", "Kale", "Asparagus", "Brussels sprout", "Green bean", "Sweet potato",
    "Radish", "Beetroot", "Turnip", "Squash", "Pumpkin", "Garlic", "Leek", "Artichoke", "Okra", "Parsnip", "Kohlrabi",
    "Bok choy", "Swiss chard", "Arugula", "Romanesco", "Rutabaga", "Fennel", "Watercress", "Endive",
], drop=["Peanut", "Grape", "Good King Henry", "Ground elder", "Velvet bean"],
   alias={"Peas": "Pea", "Courgette": "Zucchini", "Aubergine": "Eggplant", "Brinjal": "Eggplant", "Beet": "Beetroot", "Beets": "Beetroot", "Rocket": "Arugula", "Swede": "Rutabaga", "Brussels sprouts": "Brussels sprout", "Maize": "Corn", "Capsicum": "Bell pepper", "Pak choi": "Bok choy", "String bean": "Green bean"})
core("f-sauce", [
    "Ketchup", "Mayonnaise", "Barbecue sauce", "Soy sauce", "Mustard", "Hot sauce", "Ranch dressing", "Salsa", "Gravy",
    "Tomato sauce", "Pesto", "Alfredo sauce", "Hollandaise sauce", "Béchamel", "Sriracha", "Tabasco sauce", "Worcestershire sauce",
    "Teriyaki sauce", "Tartar sauce", "Marinara sauce", "Buffalo sauce", "Sweet chili sauce", "Hoisin sauce", "Fish sauce",
    "Oyster sauce", "Tzatziki", "Chimichurri", "Aioli", "Guacamole", "Cranberry sauce", "Apple sauce", "Bolognese sauce",
    "Thousand Island dressing", "Cocktail sauce", "Béarnaise sauce", "Mint sauce", "Brown sauce", "Peri-peri", "Tahini", "Mole",
], drop=["Dip", "Clarified butter", "Acıka", "Green sauce"],
   alias={"BBQ sauce": "Barbecue sauce", "Catsup": "Ketchup", "Mayo": "Mayonnaise", "Ranch": "Ranch dressing", "Bechamel": "Béchamel", "White sauce": "Béchamel", "Tabasco": "Tabasco sauce", "Teriyaki": "Teriyaki sauce", "Marinara": "Marinara sauce", "Hoisin": "Hoisin sauce", "Applesauce": "Apple sauce", "Piri piri": "Peri-peri", "Bearnaise": "Béarnaise sauce"})
core("f-sandwich", [
    "BLT", "Club sandwich", "Grilled cheese", "Peanut butter and jelly sandwich", "Submarine sandwich", "Reuben sandwich",
    "Philly cheesesteak", "Cuban sandwich", "Panini", "Ham sandwich", "Egg sandwich", "Tuna sandwich", "Po' boy", "Croque monsieur",
    "Monte Cristo sandwich", "Sloppy joe", "French dip", "Banh mi", "Muffuletta", "Gyro", "Patty melt", "Pulled pork sandwich",
    "Chicken sandwich", "Cucumber sandwich", "Egg salad sandwich", "Meatball sandwich", "Italian beef", "Lobster roll", "Bacon sandwich",
    "Chip butty", "Fluffernutter", "Hot Brown", "Breakfast sandwich", "Open sandwich", "Tea sandwich", "Hamburger", "Hot dog",
], plankton=["BLT", "Club sandwich", "Grilled cheese", "Peanut butter and jelly sandwich", "Submarine sandwich"], drop=["Big Mac", "Big King", "Big N' Tasty", "Whopper", "Filet-O-Fish", "Taco", "Wrap", "Corn dog", "Eggs Benedict", "Buffalo burger", "Luther Burger"],
   alias={"PB&J": "Peanut butter and jelly sandwich", "PBJ": "Peanut butter and jelly sandwich", "Sub": "Submarine sandwich", "Hoagie": "Submarine sandwich", "Hero": "Submarine sandwich", "Reuben": "Reuben sandwich", "Cheesesteak": "Philly cheesesteak", "Cubano": "Cuban sandwich", "Bánh mì": "Banh mi", "Grilled cheese sandwich": "Grilled cheese", "Po boy": "Po' boy", "Croque madame": "Croque monsieur", "Bacon butty": "Bacon sandwich"})
core("f-fastfood", [
    "McDonald's", "Burger King", "KFC", "Wendy's", "Taco Bell", "Subway", "Chick-fil-A", "Pizza Hut", "Domino's", "Popeyes",
    "Five Guys", "In-N-Out Burger", "Chipotle", "Arby's", "Sonic Drive-In", "Jack in the Box", "Dairy Queen", "Panda Express",
    "Shake Shack", "Whataburger", "Carl's Jr.", "Hardee's", "White Castle", "Little Caesars", "Papa John's", "Dunkin'", "Starbucks",
    "Tim Hortons", "Culver's", "Wingstop", "Raising Cane's", "Nando's", "Greggs", "Del Taco", "Long John Silver's", "A&W",
    "Jollibee", "Zaxby's", "Bojangles", "Church's Texas Chicken", "Checkers", "Krystal", "El Pollo Loco", "Steak 'n Shake",
    "Freddy's", "Hungry Jack's",
], drop=["Planet Hollywood", "A&W Restaurants"],
   alias={"McDonalds": "McDonald's", "Mickey D's": "McDonald's", "Maccas": "McDonald's", "Kentucky Fried Chicken": "KFC", "Wendys": "Wendy's", "Chick fil A": "Chick-fil-A", "In N Out": "In-N-Out Burger", "In-N-Out": "In-N-Out Burger", "Sonic": "Sonic Drive-In", "Dunkin Donuts": "Dunkin'", "Dunkin": "Dunkin'", "Dominos": "Domino's", "Popeyes Louisiana Kitchen": "Popeyes", "Arbys": "Arby's", "Carls Jr": "Carl's Jr."})
core("f-dessert", [
    "Ice cream", "Cake", "Brownie", "Cheesecake", "Apple pie", "Cookie", "Pudding", "Tiramisu", "Crème brûlée", "Chocolate cake",
    "Cupcake", "Doughnut", "Pie", "Sundae", "Banana split", "Pumpkin pie", "Key lime pie", "Pecan pie", "Mousse", "Panna cotta",
    "Flan", "Churro", "Baklava", "Cobbler", "Trifle", "Macaron", "Éclair", "Crêpe", "Gelato", "Sorbet", "Frozen yogurt",
    "Rice pudding", "Bread pudding", "Pavlova", "Strawberry shortcake", "Fudge", "Profiterole", "Cannoli", "Baked Alaska",
], drop=["Head cheese", "Aspic", "French toast", "Ice pop"],
   alias={"Creme brulee": "Crème brûlée", "Donut": "Doughnut", "Eclair": "Éclair", "Crepe": "Crêpe", "Fro-yo": "Frozen yogurt", "Profiteroles": "Profiterole", "Churros": "Churro"})
core("f-cookie", [
    "Chocolate chip cookie", "Oatmeal raisin cookie", "Snickerdoodle", "Sugar cookie", "Oreo", "Peanut butter cookie", "Gingerbread",
    "Shortbread", "Macaron", "Fortune cookie", "Biscotti", "Ginger snap", "Fig Newton", "Thin Mints", "Digestive biscuit",
    "Butter cookie", "Chips Ahoy!", "Animal cracker", "Graham cracker", "Wafer", "Madeleine", "Macaroon", "Black and white cookie",
    "Linzer torte", "Anzac biscuit", "Custard cream", "Jammie Dodgers", "Hobnob", "Bourbon biscuit", "Jaffa Cakes", "Speculaas",
    "Rugelach", "Pizzelle", "Amaretti", "Florentine", "Russian tea cake", "Thumbprint cookie", "Whoopie pie", "Lebkuchen",
], drop=["Cracker", "Filipinos", "Hardtack", "Stuffed cookie", "Goldfish", "Ritz Crackers"],
   alias={"Choc chip cookie": "Chocolate chip cookie", "Chocolate chip": "Chocolate chip cookie", "Oatmeal cookie": "Oatmeal raisin cookie", "Gingersnap": "Ginger snap", "Digestive": "Digestive biscuit", "Chips Ahoy": "Chips Ahoy!", "Snowball cookie": "Russian tea cake", "Mexican wedding cookie": "Russian tea cake", "Hobnobs": "Hobnob"})
core("f-choc", [
    "Snickers", "Kit Kat", "Twix", "Milky Way", "Hershey bar", "Mars", "Toblerone", "Butterfinger", "3 Musketeers", "Reese's",
    "Baby Ruth", "Crunch", "Kinder Bueno", "Aero", "Wispa", "Twirl", "Dairy Milk", "Galaxy", "Bounty", "Lion", "Yorkie", "PayDay",
    "Almond Joy", "Mounds", "100 Grand", "Heath", "Caramello", "Mr. Goodbar", "Oh Henry!", "Crunchie", "Double Decker", "Boost",
    "Picnic", "Topic", "Fry's Turkish Delight", "Ritter Sport", "Milka", "Flake", "Kinder Chocolate", "Coffee Crisp", "Dove",
    "Fry's Chocolate Cream", "Wonka bar", "Feastables",
], drop=["Nuts", "Milo"],
   alias={"Kitkat": "Kit Kat", "Hershey's": "Hershey bar", "Hersheys": "Hershey bar", "Mars bar": "Mars", "Three Musketeers": "3 Musketeers", "Reese's Peanut Butter Cups": "Reese's", "Cadbury Dairy Milk": "Dairy Milk", "Nestle Crunch": "Crunch", "Lion bar": "Lion"})
core("f-cake", [
    "Chocolate cake", "Cheesecake", "Carrot cake", "Red velvet cake", "Sponge cake", "Pound cake", "Angel food cake", "Black Forest cake",
    "Birthday cake", "Wedding cake", "Cupcake", "Fruitcake", "Coffee cake", "Lemon drizzle cake", "Victoria sponge", "Tres leches cake",
    "Upside-down cake", "Bundt cake", "Ice cream cake", "Funnel cake", "Swiss roll", "Banana bread", "Sachertorte", "Battenberg cake",
    "German chocolate cake", "Marble cake", "Chiffon cake", "Opera cake", "Tiramisu", "Lava cake", "Christmas cake", "Yule log",
    "Baumkuchen", "Madeira cake", "Devil's food cake", "Layer cake", "Castella", "Mille-feuille", "Rum baba", "Dobos torte",
], drop=["Dried fruit bread", "Mochi ice cream", "Rice cake", "Cake pop"],
   alias={"Red velvet": "Red velvet cake", "Angel cake": "Angel food cake", "Victoria sandwich": "Victoria sponge", "Pineapple upside-down cake": "Upside-down cake", "Molten chocolate cake": "Lava cake", "Bûche de Noël": "Yule log", "Battenberg": "Battenberg cake", "Sacher torte": "Sachertorte"})
core("f-cereal", [
    "Cheerios", "Frosted Flakes", "Lucky Charms", "Froot Loops", "Corn Flakes", "Cinnamon Toast Crunch", "Cap'n Crunch", "Rice Krispies",
    "Honey Nut Cheerios", "Cocoa Puffs", "Special K", "Raisin Bran", "Frosted Mini-Wheats", "Apple Jacks", "Trix", "Fruity Pebbles",
    "Cocoa Pebbles", "Golden Grahams", "Honey Bunches of Oats", "Wheaties", "Kix", "Chex", "Reese's Puffs", "Count Chocula",
    "Grape-Nuts", "Shredded Wheat", "Weetabix", "Coco Pops", "Crunchy Nut", "Life", "Corn Pops", "Golden Crisp", "Honey Smacks",
    "Cookie Crisp", "Franken Berry", "Boo Berry", "Granola", "Muesli", "Oatmeal", "Porridge", "All-Bran", "Weet-Bix", "Crispix",
], closed=True, alias={"Cornflakes": "Corn Flakes", "Corn flakes": "Corn Flakes", "Captain Crunch": "Cap'n Crunch", "Cinnamon Toast": "Cinnamon Toast Crunch", "CTC": "Cinnamon Toast Crunch", "Fruit Loops": "Froot Loops", "Frosties": "Frosted Flakes", "Mini Wheats": "Frosted Mini-Wheats", "Grapenuts": "Grape-Nuts", "Pebbles": "Fruity Pebbles", "Sugar Smacks": "Honey Smacks", "Coco Puffs": "Cocoa Puffs", "Rice Bubbles": "Rice Krispies", "Weetbix": "Weet-Bix"})
core("f-rice", [
    "Fried rice", "Risotto", "Paella", "Sushi", "Biryani", "Rice pudding", "Jambalaya", "Pilaf", "Jollof rice", "Congee", "Bibimbap",
    "Arancini", "Onigiri", "Dolma", "Gumbo", "Nasi goreng", "Rice and beans", "Arroz con pollo", "Kedgeree", "Mochi", "Spanish rice",
    "Dirty rice", "Coconut rice", "Sticky rice", "Mango sticky rice", "Khichdi", "Pulao", "Gallo Pinto", "Kimbap", "Omurice",
    "Donburi", "Chicken rice", "Nasi lemak", "Tahdig", "Plov", "Hoppin' John", "Red beans and rice", "Stuffed peppers", "Rice cake",
], drop=["Cooked rice", "California roll", "Philadelphia roll", "Rice burger"],
   alias={"Pilau": "Pilaf", "Pulao rice": "Pulao", "Hainanese chicken rice": "Chicken rice", "Gimbap": "Kimbap", "Rice porridge": "Congee", "Jook": "Congee"})
core("f-potato", [
    "French fries", "Mashed potatoes", "Baked potato", "Hash browns", "Potato chips", "Tater tots", "Potato salad", "Scalloped potatoes",
    "Gnocchi", "Latkes", "Poutine", "Rösti", "Shepherd's pie", "Potato wedges", "Curly fries", "Twice-baked potato", "Home fries",
    "Bubble and squeak", "Colcannon", "Pierogi", "Aloo gobi", "Patatas bravas", "Gratin dauphinois", "Duchess potatoes",
    "Hasselback potatoes", "Boxty", "Knish", "Samosa", "Vichyssoise", "Spanish omelette", "Potato soup", "Fish and chips",
    "Roast potatoes", "Potato pancake", "Pommes Anna", "Aligot", "Champ", "Kugel", "Cottage pie",
], drop=["Potato bread", "Baby potato"],
   alias={"Fries": "French fries", "Chips": "French fries", "Mash": "Mashed potatoes", "Mashed potato": "Mashed potatoes", "Crisps": "Potato chips", "Potato chip": "Potato chips", "Tater tot": "Tater tots", "Hash brown": "Hash browns", "Latke": "Latkes", "Rosti": "Rösti", "Potatoes au gratin": "Gratin dauphinois", "Tortilla española": "Spanish omelette", "Jacket potato": "Baked potato"})
core("f-soup", [
    "Chicken noodle soup", "Tomato soup", "Minestrone", "Clam chowder", "French onion soup", "Chicken soup", "Miso soup", "Ramen",
    "Pho", "Gazpacho", "Borscht", "Lentil soup", "Split pea soup", "Mushroom soup", "Potato soup", "Butternut squash soup",
    "Vegetable soup", "Beef stew", "Gumbo", "Chili", "Tom yum", "Hot and sour soup", "Egg drop soup", "Wonton soup", "Bisque",
    "Lobster bisque", "Matzo ball soup", "Mulligatawny", "Bouillabaisse", "Goulash", "Pozole", "Laksa", "Cock-a-leekie", "Leek and potato soup",
    "Avgolemono", "Tortilla soup", "Menudo", "Callaloo", "Caldo verde", "Cream of mushroom soup", "Bird's nest soup",
], drop=["Bouillon cube", "Black soup"],
   alias={"Chicken noodle": "Chicken noodle soup", "Onion soup": "French onion soup", "Miso": "Miso soup", "Borsch": "Borscht", "Pea soup": "Split pea soup", "Chowder": "Clam chowder", "Matzah ball soup": "Matzo ball soup"})

# ---- science & tech
core("s-bone", [
    "Femur", "Skull", "Rib", "Tibia", "Fibula", "Humerus", "Radius", "Ulna", "Patella", "Clavicle", "Pelvis", "Scapula", "Sternum",
    "Mandible", "Vertebra", "Stapes", "Coccyx", "Sacrum", "Hyoid bone", "Maxilla", "Incus", "Malleus", "Talus", "Calcaneus",
    "Metacarpal", "Metatarsal", "Phalanx", "Cranium", "Atlas", "Axis", "Ilium", "Ischium", "Pubis", "Scaphoid", "Cuboid",
    "Frontal bone", "Parietal bone", "Temporal bone", "Occipital bone", "Sphenoid bone", "Ethmoid bone", "Zygomatic bone",
    "Nasal bone", "Lacrimal bone", "Vomer", "Hip bone", "Trapezium", "Lunate", "Pisiform", "Hamate", "Capitate", "Navicular",
], drop=["Hand", "Foot", "Middle ear", "Shoulder girdle"],
   alias={"Thigh bone": "Femur", "Shin bone": "Tibia", "Shinbone": "Tibia", "Kneecap": "Patella", "Collarbone": "Clavicle", "Collar bone": "Clavicle", "Shoulder blade": "Scapula", "Breastbone": "Sternum", "Jaw": "Mandible", "Jawbone": "Mandible", "Tailbone": "Coccyx", "Stirrup": "Stapes", "Anvil": "Incus", "Hammer": "Malleus", "Heel bone": "Calcaneus", "Ribs": "Rib", "Spine": "Vertebra", "Funny bone": "Humerus", "Cheekbone": "Zygomatic bone"})
core("s-cloud", [
    "Cumulus", "Cirrus", "Stratus", "Cumulonimbus", "Nimbostratus", "Altocumulus", "Altostratus", "Cirrostratus", "Cirrocumulus",
    "Stratocumulus", "Nimbus cloud", "Mammatus cloud", "Altocumulus lenticularis", "Noctilucent cloud", "Contrail", "Fog",
    "Mushroom cloud", "Funnel cloud", "Wall cloud", "Shelf cloud", "Arcus cloud", "Cumulonimbus incus", "Pileus", "Asperitas",
    "Morning Glory cloud", "Fallstreak hole", "Polar stratospheric cloud", "Pyrocumulonimbus cloud", "Kelvin–Helmholtz cloud",
    "Cumulus congestus",
], drop=["Pyroclastic flow", "Blowing snow", "Gas torus", "Ice nucleus", "Lee wave", "Whiteout", "Sea of clouds", "Opacus", "Translucidus", "Perlucidus", "Velum", "Vertebratus", "Pannus", "Fractus", "Castellanus"],
   alias={"Lenticular cloud": "Altocumulus lenticularis", "Lenticular": "Altocumulus lenticularis", "Anvil cloud": "Cumulonimbus incus", "Thunderhead": "Cumulonimbus", "Mammatus": "Mammatus cloud", "Nimbus": "Nimbus cloud", "Noctilucent": "Noctilucent cloud", "Chemtrail": "Contrail", "Pyrocumulus": "Pyrocumulonimbus cloud", "Fluctus": "Kelvin–Helmholtz cloud"})
core("s-crypto", [
    "Bitcoin", "Ethereum", "Dogecoin", "Litecoin", "Solana", "Cardano", "Tether", "Shiba Inu", "Monero", "Ripple", "Bitcoin Cash",
    "USD Coin", "Polkadot", "Binance Coin", "Tron", "Avalanche", "Chainlink", "Polygon", "Stellar", "Dash", "Zcash",
    "Ethereum Classic", "Tezos", "Algorand", "Cosmos", "Uniswap", "Filecoin", "Dai", "Worldcoin", "$Trump", "Pepe", "Namecoin",
    "Peercoin", "Toncoin", "Sui", "Aave", "IOTA", "Nano", "Bitcoin Gold", "Chia",
], drop=["Binance", "Coinbase", "Kraken", "FTX", "Crypto.com", "Bitstamp", "Bitfinex", "Mt. Gox", "Huobi", "BitMEX", "OKX", "Bitget",
         "Blockchain.com", "Decentralized finance", "Voiceverse NFT plagiarism scandal", "CryptoPunks", "Bitconnect"],
   alias={"BTC": "Bitcoin", "ETH": "Ethereum", "Doge": "Dogecoin", "SOL": "Solana", "ADA": "Cardano", "USDT": "Tether", "XRP": "Ripple", "SHIB": "Shiba Inu", "BNB": "Binance Coin", "USDC": "USD Coin", "XMR": "Monero", "LTC": "Litecoin", "TON": "Toncoin", "Trumpcoin": "$Trump", "Trump coin": "$Trump", "SHIBA INU": "Shiba Inu"})
core("s-instrument", [
    "Piano", "Guitar", "Violin", "Drums", "Flute", "Trumpet", "Saxophone", "Cello", "Clarinet", "Bass guitar", "Harp", "Ukulele",
    "Trombone", "Tuba", "Oboe", "Banjo", "Harmonica", "Accordion", "Viola", "Double bass", "French horn", "Xylophone", "Triangle",
    "Tambourine", "Bagpipes", "Recorder", "Organ", "Keyboard", "Bassoon", "Kazoo", "Theremin", "Sitar", "Mandolin", "Harpsichord",
    "Cymbal", "Glockenspiel", "Marimba", "Bongo drum", "Didgeridoo", "Synthesizer", "Electric guitar", "Piccolo", "Cowbell",
    "Steelpan", "Lute", "Lyre", "Bugle", "Cornet", "Timpani", "Snare drum", "Bass drum", "Djembe", "Castanets", "Maracas",
], drop=["Bass voice", "Soprano", "Pump organ", "Wind machine", "Taxi horn", "Bell", "Whistle"],
   alias={"Drum kit": "Drums", "Drum": "Drums", "Sax": "Saxophone", "Fiddle": "Violin", "Uke": "Ukulele", "Bass": "Bass guitar", "Upright bass": "Double bass", "Contrabass": "Double bass", "Horn": "French horn", "Bagpipe": "Bagpipes", "Pipe organ": "Organ", "Bongos": "Bongo drum", "Steel drum": "Steelpan", "Kettle drum": "Timpani", "Synth": "Synthesizer", "Cymbals": "Cymbal"})
core("s-length", [
    "Metre", "Kilometre", "Centimetre", "Millimetre", "Inch", "Foot", "Yard", "Mile", "Light-year", "Nautical mile", "Micrometre",
    "Nanometre", "Astronomical unit", "Parsec", "Furlong", "Fathom", "League", "Angstrom", "Hand", "Chain", "Rod", "Cubit",
    "Decimetre", "Picometre", "Femtometre", "Smoot", "Point", "Span", "Light-second", "Planck length", "Mil", "Pica", "Verst", "Li",
], alias={"Meter": "Metre", "Kilometer": "Kilometre", "Centimeter": "Centimetre", "Millimeter": "Millimetre", "Micrometer": "Micrometre", "Micron": "Micrometre", "Nanometer": "Nanometre", "Decimeter": "Decimetre", "Picometer": "Picometre", "Femtometer": "Femtometre", "Fermi": "Femtometre", "Feet": "Foot", "Inches": "Inch", "Light year": "Light-year", "AU": "Astronomical unit", "Ångström": "Angstrom", "Km": "Kilometre", "Cm": "Centimetre", "Mm": "Millimetre", "Perch": "Rod", "Pole": "Rod", "Thou": "Mil"})
core("s-moon", [
    "Moon", "Titan", "Europa", "Io", "Ganymede", "Callisto", "Phobos", "Deimos", "Triton", "Enceladus", "Charon", "Mimas", "Miranda",
    "Oberon", "Titania", "Rhea", "Iapetus", "Dione", "Tethys", "Hyperion", "Phoebe", "Ariel", "Umbriel", "Proteus", "Nereid",
    "Amalthea", "Pan", "Atlas", "Prometheus", "Pandora", "Janus", "Epimetheus", "Nix", "Hydra", "Kerberos", "Styx", "Puck",
    "Dysnomia", "Himalia", "Metis", "Thebe", "Adrastea", "Calypso", "Telesto",
], alias={"The Moon": "Moon", "Luna": "Moon", "Earth's moon": "Moon"})
core("s-muscle", [
    "Biceps", "Triceps", "Quadriceps", "Hamstring", "Gluteus maximus", "Deltoid", "Pectoralis major", "Abdominal muscles",
    "Trapezius", "Latissimus dorsi", "Calf muscle", "Diaphragm", "Heart", "Gastrocnemius", "Soleus", "Rectus abdominis",
    "External abdominal oblique", "Tongue", "Masseter", "Sartorius", "Rhomboid major", "Serratus anterior", "Rotator cuff",
    "Hip flexors", "Gluteus medius", "Gluteus minimus", "Iliopsoas", "Tibialis anterior", "Stapedius", "Orbicularis oculi",
    "Sternocleidomastoid", "Brachialis", "Brachioradialis", "Adductor longus", "Pectoralis minor", "Erector spinae", "Infraspinatus",
    "Teres major", "Psoas major", "Temporalis", "Buccinator", "Platysma", "Frontalis",
], drop=["Oblique, superior", "Oblique, inferior"],
   alias={"Bicep": "Biceps", "Biceps brachii": "Biceps", "Tricep": "Triceps", "Triceps brachii": "Triceps", "Quads": "Quadriceps", "Quad": "Quadriceps", "Hamstrings": "Hamstring", "Glutes": "Gluteus maximus", "Glute": "Gluteus maximus", "Delts": "Deltoid", "Pecs": "Pectoralis major", "Pectoral": "Pectoralis major", "Abs": "Abdominal muscles", "Six pack": "Rectus abdominis", "Traps": "Trapezius", "Lats": "Latissimus dorsi", "Calf": "Calf muscle", "Calves": "Calf muscle", "Obliques": "External abdominal oblique", "Psoas": "Psoas major", "Cardiac muscle": "Heart"})
core("s-polygon", [
    "Triangle", "Square", "Rectangle", "Pentagon", "Hexagon", "Octagon", "Rhombus", "Trapezoid", "Parallelogram", "Kite",
    "Quadrilateral", "Heptagon", "Decagon", "Nonagon", "Dodecagon", "Equilateral triangle", "Isosceles triangle", "Right triangle",
    "Scalene triangle", "Hendecagon", "Icosagon", "Pentagram", "Hexagram", "Octagram", "Chiliagon", "Myriagon", "Googolgon",
    "Tridecagon", "Tetradecagon", "Pentadecagon", "Hexadecagon", "Heptadecagon", "Octadecagon", "Enneadecagon", "Triacontagon",
    "Apeirogon", "Digon", "Monogon", "65537-gon", "257-gon",
], drop=["Star of David", "Bermuda Triangle", "Weierstrass function", "Greek cross", "Unit square", "Golden rectangle", "Kremlin"],
   alias={"Trapezium": "Trapezoid", "Diamond": "Rhombus", "Septagon": "Heptagon", "Enneagon": "Nonagon", "Undecagon": "Hendecagon", "Right-angled triangle": "Right triangle", "Star of David": "Hexagram"})
core("s-proglang", [
    "Python", "JavaScript", "Java", "C", "C++", "C#", "HTML", "SQL", "Ruby", "PHP", "Swift", "Go", "Rust", "Kotlin", "TypeScript",
    "Scratch", "R", "BASIC", "Visual Basic", "Perl", "Lua", "MATLAB", "Assembly language", "COBOL", "Fortran", "Pascal", "Lisp",
    "Haskell", "Scala", "Objective-C", "Dart", "Julia", "Bash", "Elixir", "Erlang", "Clojure", "F#", "Prolog", "Ada", "Smalltalk",
    "Logo", "Delphi", "Groovy", "OCaml", "Zig", "Brainfuck", "Cascading Style Sheets",
], drop=["C--", "XML", "Active Server Pages"],
   alias={"JS": "JavaScript", "TS": "TypeScript", "Golang": "Go", "C sharp": "C#", "C plus plus": "C++", "Cpp": "C++", "Assembly": "Assembly language", "Asm": "Assembly language", "VB": "Visual Basic", "VB.NET": "Visual Basic", "Shell": "Bash", "CSS": "Cascading Style Sheets", "Obj-C": "Objective-C"})
core("s-sinunit", [
    "Newton", "Watt", "Volt", "Kelvin", "Degree Celsius", "Degree Fahrenheit", "Ampere", "Ohm", "Joule", "Hertz", "Pascal", "Tesla",
    "Coulomb", "Farad", "Henry", "Weber", "Siemens", "Becquerel", "Gray", "Sievert", "Gauss", "Mach number", "Decibel", "Curie",
    "Maxwell", "Gilbert", "Stokes", "Poise", "Faraday", "Rankine", "Torr", "Röntgen", "Dalton", "Angstrom", "Oersted", "Debye",
], alias={"Celsius": "Degree Celsius", "Fahrenheit": "Degree Fahrenheit", "Amp": "Ampere", "Mach": "Mach number", "Roentgen": "Röntgen", "Ångström": "Angstrom", "Bel": "Decibel"})
core("s-browser", [
    "Google Chrome", "Safari", "Mozilla Firefox", "Microsoft Edge", "Internet Explorer", "Opera", "Brave", "Netscape Navigator",
    "Vivaldi", "DuckDuckGo", "Tor Browser", "Arc", "Samsung Browser", "Chromium", "Opera GX", "Opera Mini", "UC Browser", "Mosaic",
    "Pale Moon", "Waterfox", "Lynx", "Maxthon", "SeaMonkey", "Konqueror", "Puffin", "Dolphin Browser", "Yandex Browser",
    "Silk", "Epiphany", "Midori", "WorldWideWeb",
], alias={"Chrome": "Google Chrome", "Firefox": "Mozilla Firefox", "Edge": "Microsoft Edge", "IE": "Internet Explorer", "Netscape": "Netscape Navigator", "Tor": "Tor Browser", "Arc Browser": "Arc", "Amazon Silk": "Silk", "GNOME Web": "Epiphany", "NCSA Mosaic": "Mosaic"})
core("s-dance", [
    "Ballet", "Hip hop dance", "Tango", "Salsa", "Waltz", "Tap dance", "Breakdancing", "Ballroom dance", "Jazz dance", "Swing",
    "Foxtrot", "Cha-cha-cha", "Samba", "Flamenco", "Belly dance", "Contemporary dance", "Modern dance", "Line dance", "Square dance",
    "Irish dance", "Polka", "Rumba", "Jive", "Disco", "Twist", "Macarena", "Lindy hop", "Charleston", "Hula", "Can-can", "Quickstep",
    "Bachata", "Merengue", "Zumba", "Moonwalk", "Floss", "Twerking", "Pole dance", "Bharatanatyam", "Kathak", "Haka", "Paso doble",
], alias={"Hip hop": "Hip hop dance", "Hip-hop": "Hip hop dance", "Breaking": "Breakdancing", "Break dance": "Breakdancing", "Tap": "Tap dance", "Ballroom": "Ballroom dance", "Jazz": "Jazz dance", "Cha cha": "Cha-cha-cha", "Can can": "Can-can", "Irish dancing": "Irish dance", "Belly dancing": "Belly dance", "Line dancing": "Line dance"})

# ---- people, history & sport
core("h-chess", [
    "Sicilian Defence", "Queen's Gambit", "Ruy Lopez", "Italian Game", "French Defence", "Caro-Kann Defence", "King's Gambit",
    "London System", "King's Indian Defence", "English Opening", "Scandinavian Defense", "Scotch Game", "Dutch Defence", "Pirc Defence",
    "Nimzo-Indian Defence", "Grünfeld Defence", "Slav Defense", "Alekhine's Defence", "Evans Gambit", "Fried Liver Attack",
    "Bongcloud Attack", "Catalan Opening", "Vienna Game", "Petrov's Defence", "Benoni Defense", "Modern Defense", "Réti Opening",
    "Bird's Opening", "Queen's Indian Defense", "Dragon Variation", "Najdorf Variation", "Stonewall Attack", "Philidor Defence",
    "Two Knights Defense", "Four Knights Game", "Elephant Gambit", "Danish Gambit", "Budapest Gambit", "Grob's Attack",
], alias={"Sicilian": "Sicilian Defence", "Sicilian Defense": "Sicilian Defence", "French Defense": "French Defence", "Caro Kann": "Caro-Kann Defence", "Caro-Kann": "Caro-Kann Defence", "Spanish Opening": "Ruy Lopez", "Spanish Game": "Ruy Lopez", "Giuoco Piano": "Italian Game", "London": "London System", "King's Indian": "King's Indian Defence", "Scandinavian": "Scandinavian Defense", "Center Counter": "Scandinavian Defense", "Petroff Defense": "Petrov's Defence", "Russian Game": "Petrov's Defence", "Fried Liver": "Fried Liver Attack", "Bongcloud": "Bongcloud Attack", "Najdorf": "Najdorf Variation", "Grob": "Grob's Attack"})
core("h-egypt", [
    "Ra", "Osiris", "Isis", "Anubis", "Horus", "Set", "Bastet", "Thoth", "Hathor", "Amun", "Ptah", "Sobek", "Sekhmet", "Nut", "Geb",
    "Maat", "Aten", "Apophis", "Atum", "Nephthys", "Bes", "Khonsu", "Shu", "Tefnut", "Khepri", "Mut", "Taweret", "Hapi", "Neith",
    "Serket", "Wadjet", "Nekhbet", "Min", "Khnum", "Montu", "Seshat", "Heka", "Anuket", "Wepwawet", "Ammit", "Apis",
], alias={"Seth": "Set", "Amun-Ra": "Amun", "Amon": "Amun", "Amun Ra": "Amun", "Apep": "Apophis", "Bast": "Bastet", "Ma'at": "Maat", "Re": "Ra", "Selket": "Serket", "Sobek-Ra": "Sobek", "Hapy": "Hapi"})
core("h-greek", [
    "Zeus", "Poseidon", "Hades", "Athena", "Aphrodite", "Apollo", "Artemis", "Hermes", "Ares", "Hera", "Dionysus", "Demeter",
    "Hephaestus", "Hestia", "Persephone", "Eros", "Nike", "Gaia", "Cronus", "Rhea", "Prometheus", "Atlas", "Pan", "Hecate", "Helios",
    "Selene", "Eos", "Nemesis", "Uranus", "Hypnos", "Thanatos", "Nyx", "Iris", "Hebe", "Tyche", "Morpheus", "Heracles", "Asclepius",
    "Themis", "Leto", "Oceanus", "Tartarus", "Chaos", "Eris", "Mnemosyne", "Aeolus", "Triton", "Amphitrite", "Charon", "Hymen",
], drop=["Perseus", "Io", "Orion", "Adonis", "Andromeda"],
   alias={"Kronos": "Cronus", "Gaea": "Gaia", "Herakles": "Heracles", "Hercules": "Heracles", "Hephaistos": "Hephaestus", "Athene": "Athena", "Dionysos": "Dionysus", "Hekate": "Hecate", "Asklepios": "Asclepius"})
core("h-norse", [
    "Odin", "Thor", "Loki", "Freyja", "Frigg", "Baldur", "Freyr", "Tyr", "Heimdall", "Hel", "Njord", "Bragi", "Idun", "Sif",
    "Skaði", "Víðarr", "Váli", "Ullr", "Forseti", "Höðr", "Ægir", "Rán", "Sól", "Máni", "Mímir", "Hœnir", "Gerðr", "Nanna", "Jörð",
    "Eir", "Fulla", "Sága", "Vár", "Vé", "Vili", "Móði", "Magni",
], alias={"Freya": "Freyja", "Frigga": "Frigg", "Balder": "Baldur", "Baldr": "Baldur", "Frey": "Freyr", "Tiw": "Tyr", "Týr": "Tyr", "Heimdallr": "Heimdall", "Njörðr": "Njord", "Njordr": "Njord", "Iðunn": "Idun", "Idunn": "Idun", "Skadi": "Skaði", "Vidar": "Víðarr", "Vali": "Váli", "Ull": "Ullr", "Hodr": "Höðr", "Hod": "Höðr", "Aegir": "Ægir", "Ran": "Rán", "Sol": "Sól", "Mani": "Máni", "Mimir": "Mímir", "Jord": "Jörð", "Saga": "Sága", "Modi": "Móði"})
core("h-renaissance", [
    "Leonardo da Vinci", "Michelangelo", "Raphael", "Donatello", "Sandro Botticelli", "Titian", "Albrecht Dürer", "Jan van Eyck",
    "Hieronymus Bosch", "Pieter Bruegel the Elder", "El Greco", "Hans Holbein the Younger", "Filippo Brunelleschi", "Giotto",
    "Tintoretto", "Paolo Veronese", "Giovanni Bellini", "Masaccio", "Fra Angelico", "Andrea Mantegna", "Giorgione",
    "Piero della Francesca", "Lorenzo Ghiberti", "Benvenuto Cellini", "Sofonisba Anguissola", "Correggio",
    "Parmigianino", "Bronzino", "Andrea del Verrocchio", "Domenico Ghirlandaio", "Pietro Perugino", "Filippo Lippi", "Paolo Uccello",
    "Giuseppe Arcimboldo", "Lucas Cranach the Elder", "Giorgio Vasari", "Donato Bramante", "Andrea del Sarto",
], drop=["Miguel de Cervantes", "Niccolò Machiavelli", "Torquato Tasso", "Ludovico Ariosto", "Giovanni Pico della Mirandola",
         "Baldassarre Castiglione", "Carlo Gesualdo", "Jacopo Peri"],
   alias={"Leonardo": "Leonardo da Vinci", "Da Vinci": "Leonardo da Vinci", "Botticelli": "Sandro Botticelli", "Durer": "Albrecht Dürer", "Dürer": "Albrecht Dürer", "Van Eyck": "Jan van Eyck", "Bosch": "Hieronymus Bosch", "Bruegel": "Pieter Bruegel the Elder", "Brueghel": "Pieter Bruegel the Elder", "Holbein": "Hans Holbein the Younger", "Brunelleschi": "Filippo Brunelleschi", "Cranach": "Lucas Cranach the Elder", "Jacopo Tintoretto": "Tintoretto", "Antonio da Correggio": "Correggio"})
core("h-signer", [
    "John Hancock", "Thomas Jefferson", "Benjamin Franklin", "John Adams", "Samuel Adams", "Benjamin Rush", "Roger Sherman",
    "Robert Morris", "John Witherspoon", "Richard Henry Lee", "Button Gwinnett", "Charles Carroll of Carrollton", "Elbridge Gerry",
    "Benjamin Harrison V", "Caesar Rodney", "Stephen Hopkins", "Samuel Chase", "James Wilson", "George Wythe", "Francis Hopkinson",
    "John Hart", "Josiah Bartlett", "William Ellery", "Thomas Nelson", "Lyman Hall", "George Read", "Thomas McKean", "Francis Lewis",
    "Lewis Morris", "Philip Livingston", "Richard Stockton", "Robert Treat Paine", "Edward Rutledge", "Arthur Middleton",
    "Thomas Heyward Jr.", "Thomas Lynch Jr.", "George Walton", "William Hooper", "Joseph Hewes", "John Penn", "Carter Braxton",
    "Francis Lightfoot Lee", "Thomas Stone", "William Paca", "Matthew Thornton", "William Whipple", "Oliver Wolcott",
    "William Williams", "Samuel Huntington", "John Morton", "George Clymer", "James Smith", "George Taylor", "George Ross",
    "Abraham Clark", "William Floyd",
], closed=True, alias={"Ben Franklin": "Benjamin Franklin", "Sam Adams": "Samuel Adams", "Charles Carroll": "Charles Carroll of Carrollton", "Benjamin Harrison": "Benjamin Harrison V"})
core("h-roman", [
    "Augustus", "Nero", "Caligula", "Marcus Aurelius", "Constantine the Great", "Hadrian", "Trajan", "Tiberius",
    "Claudius", "Commodus", "Vespasian", "Titus", "Domitian", "Diocletian", "Caracalla", "Septimius Severus", "Antoninus Pius",
    "Nerva", "Galba", "Otho", "Vitellius", "Elagabalus", "Severus Alexander", "Aurelian", "Valerian", "Gallienus", "Julian",
    "Theodosius I", "Romulus Augustulus", "Justinian I", "Constantius II", "Valentinian I", "Valens", "Philip the Arab", "Decius",
    "Maximinus Thrax", "Gordian III", "Probus", "Geta",
], alias={"Octavian": "Augustus", "Caesar Augustus": "Augustus", "Constantine": "Constantine the Great", "Constantine I": "Constantine the Great", "Theodosius": "Theodosius I", "Justinian": "Justinian I", "Julian the Apostate": "Julian", "Romulus Augustus": "Romulus Augustulus", "Septimius": "Septimius Severus"})
core("h-moon", [
    "Neil Armstrong", "Buzz Aldrin", "Alan Shepard", "Pete Conrad", "Alan Bean", "Edgar Mitchell", "David Scott", "James Irwin",
    "John Young", "Charles Duke", "Eugene Cernan", "Harrison Schmitt",
], closed=True, alias={"Edwin Aldrin": "Buzz Aldrin", "Charles Conrad": "Pete Conrad", "Gene Cernan": "Eugene Cernan", "Jim Irwin": "James Irwin", "Charlie Duke": "Charles Duke", "Jack Schmitt": "Harrison Schmitt", "Dave Scott": "David Scott", "Armstrong": "Neil Armstrong", "Aldrin": "Buzz Aldrin"})
core("h-peace", [
    "Martin Luther King Jr.", "Nelson Mandela", "Malala Yousafzai", "Barack Obama", "Mother Teresa", "Jimmy Carter",
    "Desmond Tutu", "Dalai Lama", "Al Gore", "Kofi Annan", "Aung San Suu Kyi", "Mikhail Gorbachev", "Theodore Roosevelt",
    "Woodrow Wilson", "Elie Wiesel", "Lech Wałęsa", "Yasser Arafat", "Shimon Peres", "Yitzhak Rabin", "Henry Kissinger",
    "Albert Schweitzer", "Wangari Maathai", "Muhammad Yunus", "Jane Addams", "Ralph Bunche", "Lester B. Pearson", "Willy Brandt",
    "Anwar Sadat", "Menachem Begin", "F. W. de Klerk", "Rigoberta Menchú", "Shirin Ebadi", "Liu Xiaobo", "Juan Manuel Santos",
    "Abiy Ahmed", "Maria Ressa", "Narges Mohammadi", "Nadia Murad", "Denis Mukwege", "Linus Pauling", "Andrei Sakharov",
    "George Marshall", "Henry Dunant", "Bertha von Suttner", "United Nations", "European Union", "International Committee of the Red Cross",
    "Doctors Without Borders", "Amnesty International", "UNICEF", "World Food Programme", "Intergovernmental Panel on Climate Change",
    "Nihon Hidankyo",
], alias={"MLK": "Martin Luther King Jr.", "Martin Luther King": "Martin Luther King Jr.", "Malala": "Malala Yousafzai", "Red Cross": "International Committee of the Red Cross", "UN": "United Nations", "EU": "European Union", "MSF": "Doctors Without Borders", "Médecins Sans Frontières": "Doctors Without Borders", "Teddy Roosevelt": "Theodore Roosevelt", "Lech Walesa": "Lech Wałęsa", "IPCC": "Intergovernmental Panel on Climate Change", "WFP": "World Food Programme"})
core("h-teamsport", [
    "Football", "Basketball", "Baseball", "American football", "Ice hockey", "Volleyball", "Rugby union", "Cricket", "Water polo",
    "Lacrosse", "Handball", "Field hockey", "Softball", "Ultimate", "Netball", "Rugby league", "Australian rules football",
    "Gaelic football", "Hurling", "Polo", "Korfball", "Quidditch", "Kabaddi", "Sepak takraw", "Bandy", "Dodgeball", "Kickball",
    "Rowing", "Curling", "Roller derby", "Bossaball", "Underwater hockey", "Floorball", "Beach volleyball", "Canadian football",
    "Futsal", "Beach soccer", "Paintball", "Tug of war", "Cycle ball", "Tchoukball", "Kin-Ball", "Hornussen", "Shinty",
    "Camogie", "Rinkball", "Ringette", "Broomball", "Wheelchair basketball", "Goalball", "Sitting volleyball", "Synchronized swimming",
], closed=True, alias={"Soccer": "Football", "Association football": "Football", "Hockey": "Ice hockey", "Rugby": "Rugby union", "Ultimate frisbee": "Ultimate", "Footy": "Australian rules football", "AFL": "Australian rules football", "Aussie rules": "Australian rules football", "Team handball": "Handball", "Quadball": "Quidditch", "Artistic swimming": "Synchronized swimming", "Gridiron": "American football"})
core("h-olysport", [
    "Swimming", "Athletics", "Gymnastics", "Basketball", "Football", "Tennis", "Volleyball", "Boxing", "Cycling", "Diving", "Fencing",
    "Ice hockey", "Figure skating", "Judo", "Rowing", "Sailing", "Shooting", "Archery", "Badminton", "Table tennis", "Weightlifting",
    "Wrestling", "Taekwondo", "Handball", "Hockey", "Golf", "Rugby sevens", "Equestrian", "Alpine skiing", "Snowboarding", "Speed skating",
    "Bobsleigh", "Luge", "Curling", "Skeleton", "Biathlon", "Ski jumping", "Canoeing", "Triathlon", "Modern pentathlon", "Skateboarding",
    "Surfing", "Sport climbing", "Breaking", "Water polo", "Beach volleyball", "Trampoline", "Artistic swimming", "Cross-country skiing",
    "Freestyle skiing", "Short track speed skating", "Nordic combined",
], drop=["Art", "Individual pursuit"], rel={"Association football": "Football"})
core("g-uscap", [], schooler=["Little Rock"])
core("g-uscity", [], schooler=["Little Rock"])
core("h-pm", [], plankton=["Winston Churchill", "Margaret Thatcher", "Tony Blair", "Boris Johnson", "Keir Starmer"])


REL2 = {  # source label -> curated label (merges duplicates the checker found)
    "g-rivers": {"Red (USA)": "Red River", "Red (Canada)": "Red River of the North", "Red (Asia)": "Red River (Asia)"},
    "n-butterfly": {"Parnassius apollo": "Apollo"},
    "n-cat": {"Munchkin cat": "Munchkin", "Balinese cat": "Balinese"},
    "n-cattle": {"Santa Gertrudis cattle": "Santa Gertrudis", "Normande Cattle": "Normande"},
    "n-chicken": {"Blue Andalusian": "Andalusian", "Croad Langshan": "Langshan"},
    "n-deer": {"sambar": "Sambar deer", "Indian hog deer": "Hog deer"},
    "n-horse": {"Lipizzaner": "Lipizzan", "Welsh Pony and Cob": "Welsh pony"},
    "n-owl": {"Blakiston`s Eagle Owl": "Blakiston's fish owl"},
    "n-rodent": {"Common degu": "Degu", "Common agouti": "Agouti", "Nutria": "Coypu", "Eurasian Red Squirrel": "Red squirrel"},
    "n-shark": {"common thresher": "Thresher shark", "spiny dogfish shark": "Spiny dogfish", "Angelshark": "Angel shark"},
    "p-avengers": {"Stephen Strange": "Doctor Strange", "Bucky Barnes": "Winter Soldier", "Natasha Romanoff": "Black Widow",
                   "Scott Lang": "Ant-Man", "Kamala Khan": "Ms. Marvel"},
    "p-hp": {"Alastor Moody": "Mad-Eye Moody"},
    "p-spongebob": {"Sheldon J. Plankton": "Plankton", "Karen Plankton": "Karen", "Betsy Krabs": "Mama Krabs"},
    "p-starwars": {"Din Djarin": "The Mandalorian", "Wilhuff Tarkin": "Grand Moff Tarkin"},
    "f-nut": {"Almonds": "Almond", "Cashews": "Cashew", "Pecans": "Pecan", "Hazelnuts": "Hazelnut", "Pine nuts": "Pine nut",
              "Pili nuts": "Pili nut", "Sweet chestnuts": "Chestnut", "Hickory": "Hickory nut", "Betel": "Areca nut",
              "Ginkgo nuts": "Ginkgo nut", "Walnuts": "Walnut", "Peanuts": "Peanut", "Brazil nuts": "Brazil nut", "Macadamia nut": "Macadamia"},
    "f-citrus": {"cumquat": "Kumquat", "Palestinian sweet lime": "Sweet lime"},
    "f-fruit": {"Chinese gooseberry": "Kiwi", "Passionfruit": "Passion fruit", "Honeydew melon": "Honeydew"},
    "f-spice": {"Mentha": "Mint", "Cymbopogon": "Lemongrass", "Pepper": "Black pepper"},
    "f-veg": {"Maize": "Corn", "Brussels sprouts": "Brussels sprout", "Florence fennel": "Fennel"},
    "f-sauce": {"mustard sauce": "Mustard", "salsa (food)": "Salsa", "sriracha sauce": "Sriracha", "sweet chilli sauce": "Sweet chili sauce"},
    "f-sandwich": {"cheesesteak": "Philly cheesesteak", "tuna fish sandwich": "Tuna sandwich", "French dip sandwich": "French dip", "gyros": "Gyro"},
    "f-fastfood": {"Domino's Pizza": "Domino's", "Raising Cane's Chicken Fingers": "Raising Cane's",
                   "Bojangles' Famous Chicken 'n Biscuits": "Bojangles", "Checkers and Rally's": "Checkers", "A&W Restaurants": "A&W"},
    "f-dessert": {"chocolate brownie": "Brownie", "crème caramel": "Flan"},
    "f-choc": {"Aero chocolate": "Aero", "Lion Bar": "Lion", "Nestlé Crunch": "Crunch", "Cadbury Dairy Milk": "Dairy Milk",
               "Yorkie chocolate bar": "Yorkie", "Cadbury Picnic": "Picnic"},
    "f-cake": {"molten chocolate cake": "Lava cake"},
    "f-rice": {"Hainanese chicken rice": "Chicken rice"},
    "f-potato": {"fries": "French fries", "mashed potato": "Mashed potatoes", "hash brown": "Hash browns", "potato chip": "Potato chips", "latke": "Latkes"},
    "f-soup": {"cock-a-leekie soup": "Cock-a-leekie", "pea soup": "Split pea soup"},
    "s-bone": {"Ribs": "Rib", "Cuboid bone": "Cuboid", "Hip bone (Coxal bone)": "Hip bone", "Pisiform bone": "Pisiform", "Hamate bone": "Hamate",
               "Capitate bone": "Capitate", "Navicular bone": "Navicular", "Metacarpals": "Metacarpal", "Metatarsals": "Metatarsal"},
    "s-instrument": {"Trumpets": "Trumpet", "Saxophones": "Saxophone", "Clarinets": "Clarinet", "Trombones": "Trombone", "Oboes": "Oboe",
                     "Bagpipe": "Bagpipes", "Bongo drums": "Bongo drum", "Drum kit": "Drums", "Maraca": "Maracas", "Guitars": "Guitar"},
    "s-muscle": {"biceps brachii": "Biceps", "triceps brachii": "Triceps", "bucinator": "Buccinator"},
    "s-proglang": {"Classic Visual Basic": "Visual Basic", "Apache Groovy": "Groovy"},
    "s-browser": {"DuckDuckGo Private Browser": "DuckDuckGo", "Puffin Browser": "Puffin", "Amazon Silk": "Silk"},
    "s-dance": {"breakdance": "Breakdancing", "rhumba": "Rumba", "pasodoble": "Paso doble"},
    "h-chess": {"Two Knights Defense, Fried Liver Attack": "Fried Liver Attack", "Sicilian Defence, Najdorf Variation": "Najdorf Variation"},
    "h-egypt": {"Seth": "Set", "Monthu": "Montu"},
    "h-norse": {"Iðunn": "Idun", "Ull": "Ullr"},
    "h-renaissance": {"Jacopo Tintoretto": "Tintoretto", "Antonio da Correggio": "Correggio"},
    "h-peace": {"Tenzin Gyatso": "Dalai Lama", "Wangari Muta Maathai": "Wangari Maathai",
                "Japan Confederation of A- and H-Bomb Sufferers Organizations": "Nihon Hidankyo", "Médecins Sans Frontières": "Doctors Without Borders"},
}


CLEAN = {  # taste pass: answers and typed aliases we would rather not accept
    "f-bread": {"drop": ["Bread dildo"]},
    "f-apple": {"no_alias": ["felch"]},
    "n-bird": {"no_alias": ["grey crowned negro finch"]},
}


def patch(P, items):
    """Apply the manual pass to the prompt registry."""
    for pid, names in EXTRA.items():
        P[pid]["add"] = list(P[pid].get("add", [])) + names
    for pid, c in CLEAN.items():
        for k, v in c.items():
            P[pid][k] = list(P[pid].get(k, [])) + v
    for pid, rel in REL2.items():
        P[pid]["rel"] = {**P[pid].get("rel", {}), **rel}
    for pid, c in C.items():
        spec = P[pid]
        drop = set(c.get("drop_core", []))
        spec["core"] = [x for x in c["core"] if (x if isinstance(x, str) else x[0]) not in drop]
        if c.get("closed"):
            spec["src"] = lambda: []
        if c.get("src_query"):
            spec["src"] = (lambda q, t: lambda: items(q, tag=t))(c["src_query"], pid + "-q")
        for k in ("alias", "rel"):
            if c.get(k):
                spec[k] = {**spec.get(k, {}), **c[k]}
        for k in ("plankton", "schooler", "rare", "deepcut", "clever"):
            if c.get(k):
                spec[k] = c[k]
        for k in ("text", "fam", "keep_re", "drop_re"):
            if c.get(k):
                spec[k] = c[k]
        if c.get("drop"):
            spec["drop"] = list(spec.get("drop", [])) + c["drop"]
        if c.get("gem"):
            spec["gem"] = dict(c["gem"])
        if c.get("add"):
            spec["add"] = list(spec.get("add", [])) + c["add"]
        for old, new in c.get("gem_replace", {}).items():
            gems = spec.get("gem", {})
            gems.pop(old, None)
            gems[new] = c.get("quips", {}).get(new, "")
            spec["gem"] = gems
