/**
 * Redwall Forge — canon beast picker.
 *
 * The Cosplayer node's `character` combo is 158 names in a flat list. This is a
 * searchable browser for it: type a word (a name, a species, a book, an office,
 * something the beast wears), narrow by book, species or sex, and click a card
 * to select that beast on the node.
 *
 * The idea is upstream comfyui-identity-forge's roster picker. This is a small
 * rewrite, not a port: upstream's picker is built around render thumbnails
 * fetched from upstream's own gallery host, human trait facets and its
 * `random_pool` / `costume` widgets, none of which exist here. So there are no
 * thumbnails and no network access; a card is the beast's name, species, book
 * and costume text.
 *
 * It only ever sets the `character` widget, the same as choosing from the combo,
 * so it adds nothing to a saved workflow. It is opened by a button that
 * `identity_forge_cosplayer.js` appends to the node.
 */

// >>> GENERATED DATA — do not edit by hand. Regenerate: python scripts/generate_js_data.py >>>
const ROSTER = [
  {"name": "Abbess Germaine", "book": "Mossflower", "species": "mouse", "gender": "Female", "role": "Abbess", "allegiance": "Redwall Abbey", "desc": "a long habit of undyed homespun with a corded girdle and very wide sleeves"},
  {"name": "Abbot Durral", "book": "Pearls of Lutra", "species": "mouse", "gender": "Male", "role": "Abbot", "allegiance": "Redwall Abbey", "desc": "a well-worn green Abbey habit with a corded girdle and wide sleeves gone soft with washing"},
  {"name": "Abbot Mortimer", "book": "Redwall", "species": "mouse", "gender": "Male", "role": "Abbot", "allegiance": "Redwall Abbey", "desc": "a deep green Abbey habit of fine homespun with wide sleeves and a corded girdle"},
  {"name": "Aluco", "book": "Doomwyte", "species": "owl", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a broad band of plaited grass worn as a shoulder harness, and nothing else"},
  {"name": "Ambrose Spike", "book": "Redwall", "species": "hedgehog", "gender": "Male", "role": "Cellarhog", "allegiance": "Redwall Abbey", "desc": "a stained working apron over a coarse shirt, the sleeves rolled past the elbow"},
  {"name": "Armuk Rinn", "book": "Rakkety Tam", "species": "wolverine", "gender": "Male", "role": "", "allegiance": "a Northlands warband", "desc": "a mantle of matted white fur over bare hide, hung with teeth and knuckle-bones"},
  {"name": "Auma", "book": "Mattimeo", "species": "badger", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a simple undyed working smock cut wide across the shoulders"},
  {"name": "Badrang the Tyrant", "book": "Martin the Warrior", "species": "stoat", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a scavenged corselet of overlapping iron plates over black rags, with a heavy studded war-belt"},
  {"name": "Banya Streamdog", "book": "High Rhulain", "species": "wildcat", "gender": "Female", "role": "horde captain", "allegiance": "a vermin horde", "desc": "a corselet of small bronze scales over close-cut dark cloth, with a stolen sash at the waist"},
  {"name": "Basil Stag Hare", "book": "Redwall", "species": "hare", "gender": "Male", "role": "galloper", "allegiance": "the Long Patrol", "desc": "a faded green campaign tunic with tarnished brass buttons and one elbow neatly darned, worn with loose marching breeches"},
  {"name": "Beau Fethringsol Cosfortingham", "book": "The Legend of Luke", "species": "hare", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a threadbare green dress tunic with tarnished braid, worn with immense and entirely unearned dignity"},
  {"name": "Bella of Brockhall", "book": "Mossflower", "species": "badger", "gender": "Female", "role": "", "allegiance": "Mossflower woodlander", "desc": "a heavy quilted robe of undyed wool, wide enough for badger shoulders, with deep sleeves"},
  {"name": "Bisky", "book": "Doomwyte", "species": "mouse", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a plain green Abbey tunic belted with cord, travel-stained and torn at one shoulder"},
  {"name": "Boar the Fighter", "book": "Mossflower", "species": "badger", "gender": "Male", "role": "Badger Lord", "allegiance": "Salamandastron", "desc": "a forge-blackened war harness of riveted plates over bare fur, scorched along one side"},
  {"name": "Bragoon", "book": "Loamhedge", "species": "otter", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a battered hide harness over bare fur, scarred across the chest and cinched with a broad belt"},
  {"name": "Brome", "book": "Martin the Warrior", "species": "mouse", "gender": "Male", "role": "healer", "allegiance": "", "desc": "a plain travelling tunic with a healer's satchel slung across the body"},
  {"name": "Brooky Bank", "book": "Rakkety Tam", "species": "otter", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a short river-tunic of oiled hide with a broad belt, worn cheerfully askew"},
  {"name": "Bryony", "book": "Outcast of Redwall", "species": "mouse", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a simple green Abbey dress with a linen apron and the sleeves rolled to the elbow"},
  {"name": "Buckler Kordyne", "book": "The Sable Quean", "species": "hare", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a plain field tunic with a broad shoulder-belt and the sleeves cut short at the elbow"},
  {"name": "Cheesethief", "book": "Redwall", "species": "rat", "gender": "Male", "role": "", "allegiance": "a vermin horde", "desc": "filthy knotted rags with a stolen brass buckle worn as an ornament"},
  {"name": "Cluny the Scourge", "book": "Redwall", "species": "rat", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "black rags belted with a broad war-belt, under a battered breastplate of scavenged iron plates lashed together"},
  {"name": "Columbine", "book": "Mossflower", "species": "mouse", "gender": "Female", "role": "", "allegiance": "Mossflower woodlander", "desc": "a soft cream homespun dress with a laced bodice and a shawl folded at the shoulders"},
  {"name": "Constance", "book": "Redwall", "species": "badger", "gender": "Female", "role": "Badger Mother", "allegiance": "Redwall Abbey", "desc": "a plain undyed working smock stretched across enormous shoulders, with the sleeves torn away entirely"},
  {"name": "Cornflower", "book": "Redwall", "species": "mouse", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a soft blue-grey homespun dress with a laced bodice and an apron of undyed linen, sleeves pushed to the elbow"},
  {"name": "Cuthbert Blanedale Frunk", "book": "High Rhulain", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a wildly mismatched assembly of corsair finery over a Patrol field tunic"},
  {"name": "Damug Warfang", "book": "The Long Patrol", "species": "rat", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a corselet of scavenged bronze scales over dark rags, with a heavy war-belt and bracers of studded hide"},
  {"name": "Dandin", "book": "Mariel of Redwall", "species": "mouse", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a plain green Abbey tunic worn travel-stained and belted with a strip of hide"},
  {"name": "Dann Reguba", "book": "Marlfox", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a short climbing tunic in faded green with a quiver strapped flat against the back"},
  {"name": "Deyna the Taggerung", "book": "Taggerung", "species": "otter", "gender": "Male", "role": "", "allegiance": "a Juska tribe", "desc": "a short kilt of oiled hide with tribal tattoo-work inked the length of both forearms"},
  {"name": "Diggs", "book": "The Sable Quean", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a Patrol field tunic buttoned wrong, with pastry crumbs distributed generously down the front"},
  {"name": "Dippler", "book": "Marlfox", "species": "shrew", "gender": "Male", "role": "", "allegiance": "the Guosim shrews", "desc": "a brightly woven Guosim kilt with a broad plaited belt"},
  {"name": "Doogy Plumm", "book": "Rakkety Tam", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a clan-checked plaid pinned at the shoulder over a short leather jerkin"},
  {"name": "Dotti", "book": "Lord Brocktree", "species": "hare", "gender": "Female", "role": "", "allegiance": "the Long Patrol", "desc": "a smart green travelling tunic with polished buttons, worn with a haversack and a great deal of dignity"},
  {"name": "Dubbo", "book": "Doomwyte", "species": "mole", "gender": "Male", "role": "Abbey Dibbun", "allegiance": "Redwall Abbey", "desc": "an outsized working smock with the sleeves rolled up several times over"},
  {"name": "Dulam", "book": "The Legend of Luke", "species": "mouse", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a plain sea-worn tunic and cut-down breeches, belted with a strip of hide"},
  {"name": "Felldoh", "book": "Martin the Warrior", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "", "desc": "a bare-chested fighting rig with a broad belt and hide bindings wrapped up both forearms"},
  {"name": "Ferahgo the Assassin", "book": "Salamandastron", "species": "weasel", "gender": "Male", "role": "assassin", "allegiance": "a vermin horde", "desc": "a close-cut jerkin of pale hide with a dozen sheathed knives strapped flat across the chest"},
  {"name": "Filorn", "book": "Taggerung", "species": "otter", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a soft green Abbey dress with a linen apron and the sleeves pushed to the elbow"},
  {"name": "Finnbarr Galedeep", "book": "The Bellmaker", "species": "sea otter", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a salt-stiffened wrap belted at the waist over bare fur, scarred the length of one flank"},
  {"name": "Flib", "book": "The Sable Quean", "species": "shrew", "gender": "Female", "role": "", "allegiance": "the Guosim shrews", "desc": "a torn Guosim kilt and a knotted shirt, both worn through at the knee and elbow"},
  {"name": "Foremole Gurthstripe", "book": "Redwall", "species": "mole", "gender": "Male", "role": "Foremole", "allegiance": "a mole crew", "desc": "a stout brown working smock with the sleeves rolled back over immensely thick shoulders"},
  {"name": "Friar Hugo", "book": "Redwall", "species": "mouse", "gender": "Male", "role": "Friar", "allegiance": "Redwall Abbey", "desc": "a flour-dusted Abbey smock with a canvas apron tied twice about a very considerable waist"},
  {"name": "Gabool the Wild", "book": "Mariel of Redwall", "species": "searat", "gender": "Male", "role": "searat corsair", "allegiance": "a corsair ship", "desc": "a plundered coat of gold-shot crimson worn open over bare fur, with a broad sash of stolen silk knotted at the waist"},
  {"name": "General Ironbeak", "book": "Mattimeo", "species": "raven", "gender": "Male", "role": "vermin warlord", "allegiance": "a Northlands warband", "desc": "a war-harness of knotted cord strung with the small trophies of beaten birds"},
  {"name": "Gingivere", "book": "Mossflower", "species": "wildcat", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a plain undyed farm smock, the sleeves rolled and the hem worn ragged"},
  {"name": "Gonff", "book": "Mossflower", "species": "mouse", "gender": "Male", "role": "travelling bard", "allegiance": "", "desc": "a bright patchwork jerkin in mismatched scraps with far too many hidden pockets, over close-cut breeches"},
  {"name": "Goody Stickle", "book": "Mattimeo", "species": "hedgehog", "gender": "Female", "role": "cook", "allegiance": "Redwall Abbey", "desc": "a broad linen apron over a brown working dress, both well dusted with flour"},
  {"name": "Gorath the Flame", "book": "Eulalia!", "species": "badger", "gender": "Male", "role": "", "allegiance": "Salamandastron", "desc": "a torn farm smock stretched across enormous shoulders, one sleeve gone entirely"},
  {"name": "Grath Longfletch", "book": "Pearls of Lutra", "species": "otter", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a short river-tunic of oiled hide with a quiver strapped flat against the back"},
  {"name": "Groddil", "book": "Lord Brocktree", "species": "fox", "gender": "Male", "role": "vermin seer", "allegiance": "a vermin horde", "desc": "a long ragged seer's robe hung with feathers and small bones, dragging at the hem"},
  {"name": "Grumm Trencher", "book": "Martin the Warrior", "species": "mole", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a stout working smock with a great ladle thrust through the belt"},
  {"name": "Gulo the Savage", "book": "Rakkety Tam", "species": "wolverine", "gender": "Male", "role": "vermin warlord", "allegiance": "a Northlands warband", "desc": "a heavy mantle of matted white fur over bare hide, hung with the bones of things better not named"},
  {"name": "Hisk", "book": "Martin the Warrior", "species": "stoat", "gender": "Male", "role": "slavemaster", "allegiance": "a vermin horde", "desc": "a captain's jerkin of studded hide over dark rags, with a coiled whip at the belt"},
  {"name": "Hon Rosie", "book": "The Bellmaker", "species": "hare", "gender": "Female", "role": "", "allegiance": "the Long Patrol", "desc": "a rumpled travelling tunic with a haversack slung across the body"},
  {"name": "Horty Braebuck", "book": "Loamhedge", "species": "hare", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a rumpled green field tunic with the buttons fastened wrong and crumbs down the front"},
  {"name": "Jabez Stump", "book": "Mattimeo", "species": "hedgehog", "gender": "Male", "role": "", "allegiance": "Mossflower woodlander", "desc": "a stout leather working apron scorched at the hem, over a coarse woollen shirt"},
  {"name": "Jango Bigboat", "book": "The Sable Quean", "species": "shrew", "gender": "Male", "role": "Guosim Log-a-Log", "allegiance": "the Guosim shrews", "desc": "a bold checked kilt in clan weave with a wide plaited belt and a bare chest"},
  {"name": "Jess Squirrel", "book": "Redwall", "species": "squirrel", "gender": "Female", "role": "", "allegiance": "Mossflower woodlander", "desc": "a short russet climbing tunic cut close to the body, with a coil of thin rope looped across one shoulder"},
  {"name": "Joseph the Bellmaker", "book": "Mariel of Redwall", "species": "mouse", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a heavy scorched leather apron over a coarse shirt with the sleeves rolled past the elbow"},
  {"name": "Keyla", "book": "Martin the Warrior", "species": "otter", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "threadbare slave rags with rope-scars still raw at both wrists"},
  {"name": "Klitch", "book": "Salamandastron", "species": "weasel", "gender": "Male", "role": "", "allegiance": "a vermin horde", "desc": "a neat close-cut jerkin of pale hide, kept notably cleaner than any of his father's crew"},
  {"name": "Korvus Skurr", "book": "Doomwyte", "species": "raven", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a hanging cloak of black feathers and knotted cord, strung with small pale bones"},
  {"name": "Kroova Wavedog", "book": "Triss", "species": "sea otter", "gender": "Male", "role": "", "allegiance": "an otter holt", "desc": "a brief salt-stiffened working wrap and a broad hide belt"},
  {"name": "Lady Amber", "book": "Mossflower", "species": "squirrel", "gender": "Female", "role": "treetop scout", "allegiance": "a squirrel treetop clan", "desc": "a short forest-green tunic cut for climbing, with a quiver strapped flat against the back"},
  {"name": "Lady Cregga Rose Eyes", "book": "The Long Patrol", "species": "badger", "gender": "Female", "role": "Badger Mother", "allegiance": "Salamandastron", "desc": "a heavy war harness of dark riveted plates over bare striped fur"},
  {"name": "Lantur", "book": "Marlfox", "species": "Marlfox", "gender": "Female", "role": "assassin", "allegiance": "a vermin horde", "desc": "a close-fitted grey robe that seems to blur at every edge"},
  {"name": "Leatho Shellhound", "book": "High Rhulain", "species": "sea otter", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a salt-stiffened wrap belted at the waist, with a length of chain still riveted to one wrist"},
  {"name": "Log-a-Log Big Club", "book": "Mossflower", "species": "shrew", "gender": "Male", "role": "Guosim Log-a-Log", "allegiance": "the Guosim shrews", "desc": "a bold checked kilt in clan weave with a wide belt of plaited leather, and a bare chest"},
  {"name": "Lonna Bowstripe", "book": "Loamhedge", "species": "badger", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a broad studded war-belt over bare striped fur, with a great quiver of arrows strapped across the back"},
  {"name": "Lord Brocktree", "book": "Lord Brocktree", "species": "badger", "gender": "Male", "role": "Badger Lord", "allegiance": "Salamandastron", "desc": "a travel-worn war harness of dark hide with a heavy cloak of shaggy pelt thrown back from the shoulders"},
  {"name": "Luke the Warrior", "book": "The Legend of Luke", "species": "mouse", "gender": "Male", "role": "warrior", "allegiance": "masterless", "desc": "a warrior's harness of dark hardened leather buckled over a short travel-worn tunic"},
  {"name": "Major Perigord Habile Sinistra", "book": "The Long Patrol", "species": "hare", "gender": "Male", "role": "Long Patrol Colonel", "allegiance": "the Long Patrol", "desc": "an immaculate green dress tunic with gold braid at the cuffs and a sash across the chest"},
  {"name": "Malbun Grimp", "book": "Triss", "species": "mouse", "gender": "Female", "role": "Infirmary Keeper", "allegiance": "Redwall Abbey", "desc": "a grey Abbey habit with a healer's satchel slung across the body and spectacles pushed up on the brow"},
  {"name": "Mara", "book": "Salamandastron", "species": "badger", "gender": "Female", "role": "", "allegiance": "Salamandastron", "desc": "a short working tunic of undyed wool belted with plaited cord"},
  {"name": "Mariel Gullwhacker", "book": "Mariel of Redwall", "species": "mouse", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a ragged sea-bleached wrap belted with knotted cord, the whole of it stiff with salt"},
  {"name": "Martha Braebuck", "book": "Loamhedge", "species": "hare", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a soft blue-grey dress with a woollen blanket folded across the lap"},
  {"name": "Martin the Warrior", "book": "Mossflower", "species": "mouse", "gender": "Male", "role": "warrior", "allegiance": "Mossflower woodlander", "desc": "a warrior's harness of dark hardened leather buckled over a short undyed tunic, with worn hide bindings on the paws"},
  {"name": "Matthias", "book": "Redwall", "species": "mouse", "gender": "Male", "role": "Abbey Champion", "allegiance": "Redwall Abbey", "desc": "a green Abbey habit belted with a plain rope girdle, the sleeves rolled back to the elbow, worn over a plain undertunic"},
  {"name": "Mattimeo", "book": "Mattimeo", "species": "mouse", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a torn green tunic with a rusted slave collar riveted at the throat and a length of broken chain still hanging from it"},
  {"name": "Maudie Mugsberry Thropple", "book": "Eulalia!", "species": "hare", "gender": "Female", "role": "", "allegiance": "the Long Patrol", "desc": "a travel-stained green field tunic with crossed webbing and the sleeves cut short at the elbow"},
  {"name": "Meldrum the Magnificent", "book": "The Bellmaker", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a faded green dress tunic with much-polished buttons and a shoulder sash worn very straight"},
  {"name": "Memm Flackery", "book": "Triss", "species": "hare", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a Redwall working smock over a Patrol undertunic, with a linen apron tied firmly at the back"},
  {"name": "Methuselah", "book": "Redwall", "species": "mouse", "gender": "Male", "role": "Recorder", "allegiance": "Redwall Abbey", "desc": "a much-patched grey habit worn thin at the elbows, with a pair of small round spectacles pushed up on the brow"},
  {"name": "Mhera", "book": "Taggerung", "species": "otter", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a soft green Abbey dress with a linen apron and the sleeves pushed back"},
  {"name": "Midge Manycoats", "book": "The Long Patrol", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a patchwork coat of a dozen mismatched cloths, worn over a Patrol field tunic"},
  {"name": "Mokkan", "book": "Marlfox", "species": "Marlfox", "gender": "Male", "role": "assassin", "allegiance": "a vermin horde", "desc": "a hooded cloak of shifting grey that blurs at the edges, over close-cut dark clothes"},
  {"name": "Nightshade", "book": "Outcast of Redwall", "species": "fox", "gender": "Female", "role": "vermin seer", "allegiance": "a vermin horde", "desc": "a long ragged robe of dark stitched hide hung with feathers, beads and small pale bones"},
  {"name": "Nimbalo the Slayer", "book": "Taggerung", "species": "mouse", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "an outsized travelling tunic belted twice over to make it fit"},
  {"name": "Orkwil Prink", "book": "Eulalia!", "species": "hedgehog", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a much-patched short tunic with far too many pockets, every one of them suspiciously full"},
  {"name": "Orlando the Axe", "book": "Mattimeo", "species": "badger", "gender": "Male", "role": "", "allegiance": "Mossflower woodlander", "desc": "a broad war-kilt of thick hide over bare fur, with heavy leather bracers on both forearms"},
  {"name": "Pandion Piketalon", "book": "High Rhulain", "species": "falcon", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a narrow worked strap about one leg, and nothing else"},
  {"name": "Posy Bunn", "book": "The Rogue Crew", "species": "hedgehog", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a neat green Abbey kirtle with a linen apron tied twice about the waist"},
  {"name": "Princess Kurda", "book": "Triss", "species": "ermine", "gender": "Female", "role": "horde captain", "allegiance": "a Northlands warband", "desc": "a fitted white robe with a corselet of small silvered scales beneath and a stolen fur mantle"},
  {"name": "Raga Bol", "book": "Loamhedge", "species": "searat", "gender": "Male", "role": "searat corsair", "allegiance": "a searat crew", "desc": "salt-stiff sailcloth and stolen finery, hung about with gold chain and a broad plundered sash"},
  {"name": "Rake Nightfur", "book": "The Rogue Crew", "species": "hare", "gender": "Male", "role": "Long Patrol Colonel", "allegiance": "the Long Patrol", "desc": "a dark clan-checked plaid pinned at the shoulder over a close-cut fighting tunic"},
  {"name": "Rakkety Tam MacBurl", "book": "Rakkety Tam", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a clan-checked plaid pinned at the shoulder over a short leather jerkin, worn with a broad belt"},
  {"name": "Ranguvar Foeseeker", "book": "The Legend of Luke", "species": "squirrel", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a bare-armed fighting rig of dark hide with a broad belt and hide bindings up both forearms"},
  {"name": "Rangval the Rogue", "book": "Eulalia!", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a bright ragged motley coat over close-cut breeches, with knives tucked wherever a knife will go"},
  {"name": "Rasconza", "book": "Pearls of Lutra", "species": "fox", "gender": "Male", "role": "horde captain", "allegiance": "a corsair ship", "desc": "a looted brocade coat worn open over bare fur, hung with a dozen sheathed knives on crossed belts"},
  {"name": "Rawnblade Widestripe", "book": "Mariel of Redwall", "species": "badger", "gender": "Male", "role": "Badger Lord", "allegiance": "Salamandastron", "desc": "a war harness of blackened plates buckled over bare fur, with heavy bracers to the elbow"},
  {"name": "Rawnblade's Bosun", "book": "Mariel of Redwall", "species": "searat", "gender": "Male", "role": "", "allegiance": "a searat crew", "desc": "salt-stiff sailcloth breeches and a plundered shirt worn open to the waist"},
  {"name": "Razzid Wearat", "book": "The Rogue Crew", "species": "Wearet", "gender": "Male", "role": "vermin warlord", "allegiance": "a corsair ship", "desc": "sea-rotted rags belted with cord under a scavenged breastplate green with verdigris"},
  {"name": "Redtooth", "book": "Redwall", "species": "rat", "gender": "Male", "role": "horde captain", "allegiance": "a vermin horde", "desc": "greasy sailcloth rags with a stolen brass buckle at the belt"},
  {"name": "Riggu Felis", "book": "High Rhulain", "species": "wildcat", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a heavy mail shirt under a war-cloak of dark fur clasped at the throat"},
  {"name": "Romsca", "book": "Pearls of Lutra", "species": "ferret", "gender": "Female", "role": "searat corsair", "allegiance": "a corsair ship", "desc": "salt-stiff sailcloth breeches and a plundered shirt worn open, with a bright stolen sash knotted at the waist"},
  {"name": "Rose of Noonvale", "book": "Martin the Warrior", "species": "mouse", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a simple sea-worn shift of undyed linen, mended at the shoulder"},
  {"name": "Rufe Brush", "book": "The Bellmaker", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a short climbing tunic in faded green with a coil of thin rope across one shoulder"},
  {"name": "Ruff Tail", "book": "Lord Brocktree", "species": "otter", "gender": "Male", "role": "", "allegiance": "an otter holt", "desc": "a short hide kilt and a broad belt over bare fur, the chest crossed with old white scars"},
  {"name": "Ruggan Bor", "book": "Taggerung", "species": "fox", "gender": "Male", "role": "vermin warlord", "allegiance": "a Juska tribe", "desc": "a fine plundered coat of dark cloth over a scale corselet, kept notably clean"},
  {"name": "Russa Nodrey", "book": "The Long Patrol", "species": "squirrel", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a much-mended travelling tunic bleached by weather, with a small pack slung tight against the back"},
  {"name": "Sagitar Sawfang", "book": "Triss", "species": "rat", "gender": "Female", "role": "horde captain", "allegiance": "a vermin horde", "desc": "a captain's corselet of black-lacquered plates over close-cut dark rags"},
  {"name": "Salixa", "book": "Eulalia!", "species": "squirrel", "gender": "Female", "role": "travelling bard", "allegiance": "masterless", "desc": "a bright patchwork travelling dress hung with tiny bells at the hem"},
  {"name": "Samkim", "book": "Salamandastron", "species": "squirrel", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a russet climbing tunic with a quiver strapped across the back"},
  {"name": "Samolus Fixa", "book": "Doomwyte", "species": "mouse", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a much-mended working smock hung with small tools on loops of cord"},
  {"name": "Sapwood", "book": "Salamandastron", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a sleeveless training jerkin of scuffed hide with both paws bound in strips of linen"},
  {"name": "Saro", "book": "Loamhedge", "species": "squirrel", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a short travel-worn climbing tunic in faded russet with a small pack lashed tight at the shoulder"},
  {"name": "Sawney Rath", "book": "Taggerung", "species": "ferret", "gender": "Male", "role": "horde captain", "allegiance": "a Juska tribe", "desc": "a chieftain's rig of stitched hide hung with beadwork and small bones, over bare fur"},
  {"name": "Saxtus", "book": "Mariel of Redwall", "species": "mouse", "gender": "Male", "role": "Recorder", "allegiance": "Redwall Abbey", "desc": "a neat green Abbey habit with a corded girdle, worn carefully straight"},
  {"name": "Scarum", "book": "Triss", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a rumpled field tunic with the buttons done up wrong and crumbs down the front"},
  {"name": "Sela", "book": "Redwall", "species": "fox", "gender": "Female", "role": "healer", "allegiance": "masterless", "desc": "a threadbare cloak of stitched hide over a healer's apron hung with small pouches"},
  {"name": "Silent Sam", "book": "Redwall", "species": "squirrel", "gender": "Male", "role": "Abbey Dibbun", "allegiance": "Redwall Abbey", "desc": "an outsized green tunic belted twice over, the hem dragging on the ground"},
  {"name": "Silth", "book": "Marlfox", "species": "Marlfox", "gender": "Female", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a long trailing robe of grey plundered silk, the hem grey with dust"},
  {"name": "Silvamord", "book": "The Bellmaker", "species": "fox", "gender": "Female", "role": "horde captain", "allegiance": "a vermin horde", "desc": "a fitted robe of dark plundered silk with a corselet of small bronze scales beneath"},
  {"name": "Sister May", "book": "Mattimeo", "species": "mouse", "gender": "Female", "role": "Infirmary Keeper", "allegiance": "Redwall Abbey", "desc": "a grey Abbey habit with an infirmary apron and small pouches hung at the girdle"},
  {"name": "Sister Sorrel", "book": "High Rhulain", "species": "hedgehog", "gender": "Female", "role": "Infirmary Keeper", "allegiance": "Redwall Abbey", "desc": "a grey Abbey habit with an infirmary apron and small stoppered jars hung at the girdle"},
  {"name": "Skarlath", "book": "Outcast of Redwall", "species": "kestrel", "gender": "Male", "role": "", "allegiance": "Salamandastron", "desc": "a narrow strap of worked leather about one leg, and nothing else"},
  {"name": "Skipper of Otters", "book": "Mossflower", "species": "otter", "gender": "Male", "role": "Skipper of Otters", "allegiance": "an otter holt", "desc": "a short hide kilt for the water with a broad belt, worn over bare fur"},
  {"name": "Skor Axehound", "book": "The Rogue Crew", "species": "otter", "gender": "Male", "role": "Skipper of Otters", "allegiance": "an otter holt", "desc": "a broad war-belt over bare fur, the chest crossed by old white scars"},
  {"name": "Slagar the Cruel", "book": "Mattimeo", "species": "fox", "gender": "Male", "role": "slavemaster", "allegiance": "a vermin horde", "desc": "a full-length motley cloak of clashing patches hung with tiny bells that ring with every movement"},
  {"name": "Song of Swifts", "book": "Marlfox", "species": "squirrel", "gender": "Female", "role": "travelling bard", "allegiance": "Redwall Abbey", "desc": "a short green climbing tunic with a small bound harp slung across the back"},
  {"name": "Stiffener Medick", "book": "Lord Brocktree", "species": "hare", "gender": "Male", "role": "healer", "allegiance": "the Long Patrol", "desc": "a sleeveless training jerkin of scuffed hide with the paws bound in strips of linen"},
  {"name": "Sunflash the Mace", "book": "Outcast of Redwall", "species": "badger", "gender": "Male", "role": "Badger Lord", "allegiance": "Salamandastron", "desc": "a heavy war harness of dark hide buckled over bare fur, the plates scored by old blows"},
  {"name": "Swartt Sixclaw", "book": "Outcast of Redwall", "species": "ferret", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "scavenged mail lashed over black rags, with a heavy studded war-belt and bracers of studded hide"},
  {"name": "Swiffo", "book": "The Rogue Crew", "species": "sea otter", "gender": "Male", "role": "", "allegiance": "an otter holt", "desc": "a brief salt-stiffened working wrap and nothing more"},
  {"name": "Tammo", "book": "The Long Patrol", "species": "hare", "gender": "Male", "role": "", "allegiance": "the Long Patrol", "desc": "a green Long Patrol field tunic still stiff and new, worn with crossed webbing and a rolled blanket"},
  {"name": "Tansy", "book": "Pearls of Lutra", "species": "hedgehog", "gender": "Female", "role": "Recorder", "allegiance": "Redwall Abbey", "desc": "a soft green Abbey kirtle with an apron of undyed linen, the sleeves pushed back past the elbow"},
  {"name": "Tess Churchmouse", "book": "Mattimeo", "species": "mouse", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a torn green dress with a rusted slave collar riveted at the throat"},
  {"name": "Thura", "book": "Salamandastron", "species": "otter", "gender": "Male", "role": "", "allegiance": "an otter holt", "desc": "a short river-rig of oiled hide with a broad belt, worn over bare fur"},
  {"name": "Tiria Wildlough", "book": "High Rhulain", "species": "otter", "gender": "Female", "role": "", "allegiance": "an otter holt", "desc": "a short river-tunic of oiled hide with a green shoulder-cloak pinned by a silver brooch"},
  {"name": "Trimp", "book": "The Legend of Luke", "species": "hedgehog", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a short travelling dress of undyed homespun with a shoulder pack and rolled blanket"},
  {"name": "Triss", "book": "Triss", "species": "squirrel", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "a slave's threadbare wrap with an iron ring still closed about the throat"},
  {"name": "Tsarmina", "book": "Mossflower", "species": "wildcat", "gender": "Female", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a long war-cloak of dark fur clasped at the throat, over a close-fitted corselet of overlapping bronze scales"},
  {"name": "Ublaz Mad Eyes", "book": "Pearls of Lutra", "species": "pine marten", "gender": "Male", "role": "vermin warlord", "allegiance": "a corsair ship", "desc": "a long robe of plundered purple silk over a fitted corselet of overlapping gold scales, worn open at the throat"},
  {"name": "Uggo Wiltud", "book": "The Rogue Crew", "species": "hedgehog", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a short Abbey working smock with a conspicuously well-filled belt pouch"},
  {"name": "Ungatt Trunn", "book": "Lord Brocktree", "species": "wildcat", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a long robe of deep blue dyed silk over a fitted scale corselet, hung with small charms of bone"},
  {"name": "Urgan Nagru", "book": "The Bellmaker", "species": "fox", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "the whole grey pelt of a wolf worn as a mantle, its skull riding the shoulders, over scavenged mail"},
  {"name": "Urthstripe the Strong", "book": "Salamandastron", "species": "badger", "gender": "Male", "role": "Badger Lord", "allegiance": "Salamandastron", "desc": "a broad studded war-belt over bare striped fur, with heavy leather bracers scored by old blade cuts"},
  {"name": "Vallug Bowbeast", "book": "Taggerung", "species": "ferret", "gender": "Male", "role": "", "allegiance": "a Juska tribe", "desc": "a stitched hide jerkin with a great quiver strapped flat against the back"},
  {"name": "Veil Sixclaw", "book": "Outcast of Redwall", "species": "ferret", "gender": "Male", "role": "", "allegiance": "Redwall Abbey", "desc": "a plain Abbey tunic worn resentfully, too short in the sleeve and belted with a scrap of cord"},
  {"name": "Verdauga Greeneyes", "book": "Mossflower", "species": "wildcat", "gender": "Male", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a heavy fur-collared robe of dark cloth over a mail shirt gone dull with age"},
  {"name": "Vilaya the Sable Quean", "book": "The Sable Quean", "species": "sable", "gender": "Female", "role": "vermin warlord", "allegiance": "a vermin horde", "desc": "a long flowing robe of deep purple over a close-fitted dark underdress, the sleeves falling past the paws"},
  {"name": "Vilu Daskar", "book": "The Legend of Luke", "species": "searat", "gender": "Male", "role": "searat corsair", "allegiance": "a corsair ship", "desc": "a long coat of plundered crimson silk over a blackened corselet, with a broad stolen sash"},
  {"name": "Vizka Longtooth", "book": "Eulalia!", "species": "fox", "gender": "Male", "role": "searat corsair", "allegiance": "a corsair ship", "desc": "a plundered coat of bright cloth worn open over a scavenged breastplate, hung with stolen trinkets"},
  {"name": "Warbeak", "book": "Redwall", "species": "sparrow", "gender": "Female", "role": "", "allegiance": "the Sparra tribe", "desc": "a narrow band of woven grass worn as a warrior's circlet, and nothing else"},
  {"name": "Winifred the Otter", "book": "Redwall", "species": "otter", "gender": "Female", "role": "", "allegiance": "Redwall Abbey", "desc": "a short working tunic of oiled hide belted at the waist"},
  {"name": "Yoofus Lightpaw", "book": "Rakkety Tam", "species": "vole", "gender": "Male", "role": "", "allegiance": "masterless", "desc": "a much-patched travelling coat with a great many pockets, all of them full of things belonging to other beasts"},
  {"name": "Zaran the Black", "book": "Doomwyte", "species": "squirrel", "gender": "Female", "role": "", "allegiance": "masterless", "desc": "close-cut black climbing clothes with a bandolier of throwing blades across the chest"},
  {"name": "Zwilt the Shade", "book": "The Sable Quean", "species": "sable", "gender": "Male", "role": "assassin", "allegiance": "a vermin horde", "desc": "close-cut black clothes under a long dark cloak that takes the light out of a room"},
];
// <<< GENERATED DATA <<<

const ANY = "Any";
const STYLE_ID = "identity-forge-picker-style";
const CSS = `
.if-picker-backdrop { position: fixed; inset: 0; z-index: 10000; background: rgba(0,0,0,.55);
  display: flex; align-items: center; justify-content: center; }
.if-picker { width: min(960px, 94vw); height: min(720px, 90vh); display: flex;
  flex-direction: column; gap: 10px; padding: 14px; border-radius: 8px;
  background: var(--comfy-menu-bg, #2a2a2a); color: var(--fg-color, #ddd);
  border: 1px solid var(--border-color, #555); font: 13px/1.4 sans-serif; }
.if-picker-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.if-picker-bar input, .if-picker-bar select, .if-picker-bar button {
  padding: 6px 8px; border-radius: 4px; border: 1px solid var(--border-color, #555);
  background: var(--comfy-input-bg, #1e1e1e); color: inherit; font: inherit; }
.if-picker-bar input { flex: 1 1 220px; }
.if-picker-count { opacity: .7; margin-left: auto; }
.if-picker-list { flex: 1; overflow-y: auto; display: grid; gap: 8px; align-content: start;
  grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); }
.if-picker-card { text-align: left; padding: 8px 10px; border-radius: 6px; cursor: pointer;
  border: 1px solid var(--border-color, #555); background: var(--comfy-input-bg, #1e1e1e);
  color: inherit; font: inherit; }
.if-picker-card:hover, .if-picker-card:focus { border-color: #c9a24a; outline: none; }
.if-picker-card[aria-current="true"] { border-color: #c9a24a; background: rgba(201,162,74,.14); }
.if-picker-name { font-weight: 600; font-size: 14px; }
.if-picker-meta { opacity: .75; margin: 2px 0 4px; }
.if-picker-desc { opacity: .9; font-size: 12px; }
.if-picker-empty { opacity: .7; padding: 24px; text-align: center; grid-column: 1 / -1; }
`;

const fold = (text) =>
  String(text ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

const haystacks = new Map();
function haystack(beast) {
  let text = haystacks.get(beast);
  if (text === undefined) {
    text = fold(Object.values(beast).join(" "));
    haystacks.set(beast, text);
  }
  return text;
}

/**
 * Beasts matching every word of `query` (at the start of a word, so "rat" does
 * not find "pirate") and every filter that is not "Any". Beasts whose NAME
 * matches every word come first, so Enter picks the beast that was typed.
 */
export function filterRoster(query, { book = ANY, species = ANY, gender = ANY } = {}) {
  const words = fold(query).split(/[^a-z0-9']+/).filter(Boolean)
    .map((word) => new RegExp(`(^|[^a-z0-9])${word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`));
  const found = ROSTER.filter((beast) =>
    (book === ANY || beast.book === book)
    && (species === ANY || beast.species === species)
    && (gender === ANY || beast.gender === gender)
    && words.every((word) => word.test(haystack(beast))));
  const named = (beast) => words.every((word) => word.test(fold(beast.name)));
  return words.length
    ? [...found.filter(named), ...found.filter((beast) => !named(beast))]
    : found;
}

const sortedValues = (key) =>
  [...new Set(ROSTER.map((beast) => beast[key]))].sort((a, b) => a.localeCompare(b));

function element(tag, props = {}, children = []) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

/**
 * Select `name` on the node. The book filter narrows the combo's option list, so
 * it is cleared first when it would hide the beast being picked.
 */
export function selectBeast(node, name) {
  const widgets = node.widgets || [];
  const character = widgets.find((w) => w.name === "character");
  if (!character) return false;
  const filter = widgets.find((w) => w.name === "franchise_filter");
  const beast = ROSTER.find((entry) => entry.name === name);
  if (filter && filter.value !== ANY && beast && beast.book !== filter.value) {
    filter.value = ANY;
    filter.callback?.(ANY);
  }
  character.value = name;
  character.callback?.(name);
  node.setDirtyCanvas?.(true, true);
  return true;
}

let closeOpenPicker = null;

/** Open the picker for a Cosplayer node. Returns the dialog element. */
export function openPicker(node) {
  closeOpenPicker?.();
  if (!document.getElementById(STYLE_ID)) {
    document.head.append(element("style", { id: STYLE_ID, textContent: CSS }));
  }
  const current = (node.widgets || []).find((w) => w.name === "character")?.value;

  const search = element("input", {
    type: "search", placeholder: "Search name, species, book, office, garb…",
  });
  search.setAttribute("aria-label", "Search canon beasts");
  const select = (label, key) => {
    const box = element("select", {}, [
      element("option", { value: ANY, textContent: `${label}: any` }),
      ...sortedValues(key).map((value) => element("option", { value, textContent: value })),
    ]);
    box.setAttribute("aria-label", label);
    return box;
  };
  const book = select("Book", "book");
  const species = select("Species", "species");
  const gender = select("Sex", "gender");
  const count = element("span", { className: "if-picker-count" });
  const closeButton = element("button", { type: "button", textContent: "Close" });
  const list = element("div", { className: "if-picker-list" });
  const dialog = element("div", { className: "if-picker" }, [
    element("div", { className: "if-picker-bar" },
      [search, book, species, gender, count, closeButton]),
    list,
  ]);
  dialog.setAttribute("role", "dialog");
  dialog.setAttribute("aria-modal", "true");
  dialog.setAttribute("aria-label", "Canon beasts");
  const backdrop = element("div", { className: "if-picker-backdrop" }, [dialog]);

  const close = () => {
    backdrop.remove();
    document.removeEventListener("keydown", onKey, true);
    closeOpenPicker = null;
  };
  const pick = (name) => {
    selectBeast(node, name);
    close();
  };
  let shown = [];
  const render = () => {
    shown = filterRoster(search.value, {
      book: book.value, species: species.value, gender: gender.value,
    });
    count.textContent = `${shown.length} of ${ROSTER.length}`;
    list.replaceChildren(...shown.map((beast) => {
      const card = element("button", { type: "button", className: "if-picker-card" }, [
        element("div", { className: "if-picker-name", textContent: beast.name }),
        element("div", {
          className: "if-picker-meta",
          textContent: [beast.species, beast.role, beast.book].filter(Boolean).join(" · "),
        }),
        element("div", { className: "if-picker-desc", textContent: beast.desc }),
      ]);
      card.dataset.name = beast.name;
      if (beast.name === current) card.setAttribute("aria-current", "true");
      card.onclick = () => pick(beast.name);
      return card;
    }));
    if (!shown.length) {
      list.append(element("div", {
        className: "if-picker-empty", textContent: "No beast matches. Clear a filter or a word.",
      }));
    }
  };
  function onKey(event) {
    // Capture phase, and stopped: the canvas must not act on keys typed here
    // (Delete would remove the node, Escape would cancel a drag).
    event.stopPropagation();
    if (event.key === "Escape") {
      event.preventDefault();
      close();
    } else if (event.key === "Enter" && event.target === search && shown.length) {
      event.preventDefault();
      pick(shown[0].name);
    }
  }

  search.oninput = render;
  for (const box of [book, species, gender]) box.onchange = render;
  closeButton.onclick = close;
  backdrop.onmousedown = (event) => { if (event.target === backdrop) close(); };
  document.addEventListener("keydown", onKey, true);
  closeOpenPicker = close;

  render();
  document.body.append(backdrop);
  list.querySelector('[aria-current="true"]')?.scrollIntoView?.({ block: "center" });
  search.focus();
  return dialog;
}
