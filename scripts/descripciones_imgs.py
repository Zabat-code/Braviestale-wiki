"""Descripciones breves por criatura/personaje para los prompts de imagen.

Derivadas del nombre y del lore ya documentado en cada ficha; no inventan datos
nuevos: describen lo que la propia entrada del bestiario dice.
"""

DESCRIPCIONES = {
    # ── enemigos ──
    "enemigo-arpia": "harpy scavenger with mother-of-pearl feathered wings, salt-crystal claws, ragged brown and grey plumage, hunched aggressive pose",
    "enemigo-asaltantes-asesinos": "ruthless human bandit pair, hooded leather armor, daggers and short swords, scarred faces, alert ambush stance",
    "enemigo-asesinos-sectarios": "fanatical masked cult assassin in dark red robes, curved ritual dagger, hooded, ritual marks on the mask",
    "enemigo-aspirante-del-coliseo": "young arena aspirant gladiator, light bronze armor, round shield and spear, determined expression",
    "enemigo-banshee-bruja-erratica": "wailing banshee witch with long white hair, tattered pale dress, glowing cyan mouth and eyes, floating pose",
    "enemigo-basilisco": "basilisk serpent with slate-grey scales, crown-like crest, petrifying amber eyes, coiled body",
    "enemigo-buitre-rapaz": "large rapacious vulture bird, bald pinkish head, dark spread wings, hooked beak, perched aggressively",
    "enemigo-cuervo-de-karmilla": "large black raven with iridescent feathers and small spectral bone charms, perched, intelligent eyes",
    "enemigo-demonio": "horned demon with charcoal skin, molten cracks across its chest, burning amber eyes, bat-like wings, clawed hands",
    "enemigo-destigio-ascendido": "ascended dark lord figure in cracked black armor wreathed in shadow and miasma, towering, menacing halo of smoke",
    "enemigo-dolor": "gaunt spectral embodiment of pain, thin grey humanoid wrapped in thorny chains, hollow white eyes",
    "enemigo-echidna": "spiny echidna beast with a long snout, quills like flint shards, low prowling stance",
    "enemigo-fantasma-errante": "drifting ghost in tattered burial cloth, semi-transparent bluish body, mournful glowing face",
    "enemigo-fauna-mutada": "mutated forest beast with asymmetrical limbs, mossy fur, extra eyes and distorted jaw",
    "enemigo-ghoul": "gaunt ghoul scavenger, emaciated grey-purple undead humanoid, torn flesh, glowing pale eyes, clawed hands, hunched",
    "enemigo-goblin": "small green goblin scout with pointed ears, ragged leather gear, crude dagger, mischievous grin",
    "enemigo-guardi-n-de-arena": "heavy arena guardian gladiator, full steel plate, tower shield and mace, plumed helm",
    "enemigo-guerrero-del-coliseo": "seasoned coliseum warrior, scarred face, red cape, gladius and round shield, confident stance",
    "enemigo-gusano-de-arena": "giant sand worm with ringed beige segments, circular toothed maw, emerging from desert dunes",
    "enemigo-karmilla-arp-a": "tragic harpy girl with wild dark hair, crow-feather wings, tattered shawl, sickly violet skin, wary expression",
    "enemigo-lich": "undead lich in rotted royal robes, crown of tarnished gold, skeletal blue-flamed eyes, holding a rune staff",
    "enemigo-lobo": "lean grey wolf with scarred muzzle and bristling fur, snarling, low predatory stance",
    "enemigo-lobo-l-der-del-huerto": "massive alpha wolf with darker mane and battle scars, imposing leader stance, glowing amber eyes",
    "enemigo-lothar-quimera": "monstrous chimera with lion torso, goat head on the back, serpent tail, armored plates, royal remnants",
    "enemigo-manticora-menor": "young manticore with tawny lion body, small bat wings, scorpion tail raised, alert",
    "enemigo-minotauro": "hulking minotaur with dark bull head, nose ring, great axe, leather harness over muscular torso",
    "enemigo-morwena-grifo": "griffin with eagle head and wings, lion hindquarters, white-and-gold plumage, fierce screeching pose",
    "enemigo-murcielago-de-obsidiana": "obsidian bat with glassy black wing membranes, jagged edges, crimson eyes",
    "enemigo-oso-de-montanas": "mountain bear with thick brown fur, scarred shoulders, rearing up on hind legs",
    "enemigo-perro-de-hueso-inspiracion-tipo-cubone": "small dog-like creature wearing a cracked bone skull over its head, carrying a bone club",
    "enemigo-pie-grande-criptido": "hairy bigfoot cryptid with long arms, walking upright through mist, dark brown fur",
    "enemigo-piratas": "rugged pirate crew captain with tricorn hat, cutlass and pistol, sea-worn coat, confident smirk",
    "enemigo-quimera": "chimera beast combining lion, goat and serpent heads, patched hide, aggressive crouched pose",
    "enemigo-quimera-del-laboratorio": "laboratory chimera experiment, stitched flesh, glass tank tubes grafted on the back, glowing rune stitches",
    "enemigo-robot-centinela": "sleek bronze rune automaton sentinel, single glowing cyan eye, segmented limbs, hovering scanner drone companion",
    "enemigo-robot-guardia": "boxy bronze patrol robot guard, teal core light, heavy piston legs, riveted plates",
    "enemigo-robot-jefe": "massive boss war machine, dark steel hull, multiple cannon arms, red reactor core, battle damage",
    "enemigo-sectarios-clandestinos": "clandestine sectarian conspirators in dark hooded robes, hidden blades, candle-lit secret meeting",
    "enemigo-sirena": "siren of the coast, long sea-green hair, pearl ornaments, iridescent fish tail, haunting song pose",
    "enemigo-slime-negro": "black slime blob with glossy tar-like surface, absorbing bones and a rusted sword, faint violet glow inside",
    "enemigo-tibur-n-de-arena": "sand shark with ridged dorsal fin, razor teeth, sand streaming off its armoured hide",
    "enemigo-tristeza": "slender spirit of sorrow in a draped ash-grey veil, empty sleeves, faint tears of mist, bowed posture",
    "enemigo-troll": "hulking troll with moss-green warty skin, crude stone club, hunched shoulders, small clever eyes",
    "enemigo-vampiro": "pale aristocratic vampire in a high-collared dark cloak, slicked hair, blood-red eyes, bared fangs",
    "enemigo-veterano-del-coliseo": "veteran coliseum champion with trophy scars, ornate armor, long spear and net, weathered face",
    "enemigo-ysolda-pose-da": "possessed priestess in a torn white-and-gold robe, black miasma veins across her face, hollow glowing eyes",
    # ── personajes ──
    "belios": "young human man, Elyra's first love in the past era, warm expression, simple traveller clothes, bronze hair",
    "diara": "Kael's deceased mother remembered softly, gentle woman in a simple blue shawl, calm smile",
    "hernes": "old elf friend of Elyra from centuries past, silver hair, travel-worn green cloak, distant gaze",
}


def obtener(slug):
    return DESCRIPCIONES.get(slug)
