---
slug: guia-companeros-afinidad
title: "Companion guide: unlocking, affinity and arcs"
summary: "Recruitment of the six companions, the 0-100 affinity scale, abilities and romance, with each arc's plot development cited from the game files."
translation_status: reviewed
---

Companion guide: unlocking, affinity and arcs is a game system in Braviestale: recruitment of the six companions, the 0-100 affinity scale, abilities and romance, with each arc's plot development cited from the game files.

> arcs. If you'd rather discover it by playing, read only the
> unlocking table and the "How affinity works" section.

Some companions join because you beat them at a bet, others because you come back a third time with exactly the right coins, and one joins once you already have all the others. In Braviestale recruitment isn't a list of gifts: it's a consequence of having paid attention. This guide gathers, with sources from the game, what you need to do for each of them to take the step and what happens afterward.

## The six at a glance

| Companion | Where | Condition for joining | First bond | Ending of their arc |
|---|---|---|---|---|
| [Mira](#/wiki/mira) | Aldenbrock | Accept her three errands, deliver them and return | +5 affinity | +15 affinity for healing Miranda |
| [Dorian](#/wiki/dorian) | Aldenbrock | Finish "The Goblin Bet" and ask if he joins | +5 affinity (+3 if you defeat the fifth goblin) | +15 affinity for finding Héctor |
| [Theron](#/wiki/theron) | Ciudadela / monastery | Resolve "Theron's Authorship" and offer him a place | +5 affinity | Three possible outcomes before Occam |
| [Wren](#/wiki/wren) | Ciudadela Guild | Three contracts of 50 coins and 4 battles each | No initial bonus; agreement on rare ingredients | +20 affinity for closing Ralf's arc |
| [Elyra](#/wiki/elyra) | Walls of Ciudadela | Already have Mira, Dorian, Theron, Wren and Sable | +10 affinity | +20 affinity for reading Hernes's letter |
| [Sable](#/wiki/sable) | Ciudadela Coliseum | Beat Gorrak twice and defeat her in a morning duel | +15 affinity | +20 affinity once Marek's situation is resolved |

> Source: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/10_party.rpy`, `game/31_ciudadela_dialogos.rpy`,
> `game/32_ciudadela_reclutas.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/35_ajustes_sin_arte.rpy`, `game/50_arcos_mira.rpy` to `game/55_arcos_sable.rpy`.

## How affinity works

Affinity runs from **0 to 100**, and `modificar_afinidad()` keeps it within that
range. There isn't a single bar: there are thresholds that unlock behaviors.

| Affinity | Threshold (`umbral_afinidad`) | Effect on the special ability |
|---|---|---|
| 0-24 | `bloqueada` | The ability responds "Insufficient affinity". |
| 25-49 | `basica` | The simple version of the ability opens up. |
| 50-74 | `mejorada` | The version improves (more turns, more targets, more healing). |
| 75-100 | `fuerte` | Keeps the improved version and allows you to approach romance. |

Abilities by companion (`game/07_habilidades.rpy`):

- **Mira**: group magical defense barrier → larger barrier, more turns.
- **Dorian**: steps in and absorbs much of the damage → protects the group for 2 turns.
- **Theron**: reveals the enemy's elemental type → also reveals weapon weakness.
- **Wren**: heals the group → greater healing.
- **Elyra**: weakens one enemy → weakens all enemies.
- **Sable**: frenzy with increased critical → increased critical and duration.

For romance, `puede_romance()` requires **affinity 80 or higher** and that the
character be in `party_activa`, not merely in reserve. Romance scenes exist for
Mira, Wren, Elyra and Sable; in the labels reviewed there is no equivalent scene
for Dorian or Theron, even though both appear in `romance_state`. Rejecting a
confession lowers affinity (Mira loses 5), and breaking off a relationship leaves
it at 75 at most (`romper_romance()`).

### Ways to gain affinity

- **Chats in Ciudadela**: many questions give +1, +2 or +3 the first time
  (or once per day, depending on the option). Some answers subtract: Mira's
  entry has an option with -2 (`game/31_ciudadela_dialogos.rpy`).
- **Guild and missions**: helping Wren sort out the cases (+2) or preparing her
  medicine (+5) are concrete examples (`game/34_misiones_arcos_ciudadela.rpy`).
- **Southern cabin**: bar, dinner, breakfast and cleaning give +1; working,
  physical training, magic, patrolling and library give +2. Sharing a room for
  the first time gives +1 (`game/92_cabana_base_20261119.rpy`).
- **Cabin minigames**: winning spearfishing, shield descent, pulse or target
  practice gives +1 affinity with the companion and experience
  (`docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md`).
- **Personal arcs**: the final stages deliver the big jumps: Mira +15, Dorian
  +15, Theron +15 in Quazelia, Wren +20, Elyra +20 and Sable +20.

> Source: `game/00_core.rpy`, `game/06_afinidad.rpy`, `game/07_habilidades.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/50_arcos_mira.rpy` to `game/55_arcos_sable.rpy`,
> `game/92_cabana_base_20261119.rpy`,
> `docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md`.

## The six, one by one

### Mira — the healer who stopped measuring everything twice

**How she joins.** In Aldenbrock, accept "Mira's Errands": ointment for Bram,
bandages for the soldier and a remedy for Nadia. Deliver the three packages and
talk to her again. `terminar_encargos_mira` adds her to the party with +5
affinity; if the party is full, she stays in "Available".

**How to raise affinity.** Besides the Ciudadela chats, the cabin and the
minigames, her family dinners and the errands strengthen the bond. The final
stage of her arc adds +15.

**How her story develops.** At first she can fight, but she's "not yet used to
something really trying to kill her". In the refugee district she stops
measuring everything twice, because if she does, someone gets worse while she
counts. Then Aldric is dead and Miranda no longer seems human: Mira looks at the
door of her house and doesn't go in, convinced that life should have room for
corrections too. With the notes and the technique Alindras taught her, she
prepares the treatment; the alteration gives way, Miranda becomes herself again,
but Aldric doesn't come back and neither does the house. "Today I don't know
where to start. Can we stay like this a moment?" If both are [Kael](#/wiki/kael)'s
partners, Mira and Elyra agree on clear rules for polyamory.

> Source: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/50_arcos_mira.rpy`.

### Dorian — the boy who wanted armor and learned to look before leaping

**How he joins.** You compete in "The Goblin Bet": four or five goblins,
depending on whether you dare take the fifth. Winning or losing leaves
recruitment available; then you ask "Will you join my party?" in Aldenbrock and
he joins with +5. If you take down the fifth goblin before he does, you get +3
extra.

**How to raise affinity.** Ciudadela chats, the cabin, minigames and, above all,
not mistaking his pride for a joke: accepting that he wants to be a knight by
choosing his own path opens up his conversations. The end of his arc gives +15.

**How his story develops.** He wants money, status and armor that never belonged
to his grandfather; what he really wants is for no one to look at him as "the
son of the village blacksmith". The shoulder plate he wears did belong to his
knight grandfather. When his mother changes, Tomas changes and his father
doesn't return, he decides he won't lose anyone else: "Then I'll make her depend
on me." After Mira's rejection, Sable trains him at the tavern to dodge without
attacking and to wait for an opening: "I don't need you to think like Theron. I
need you to look before you leap." In Extenia he finds Héctor alive in a bar; the
axe he carried half the journey wasn't a monster. His father tells him he can't
protect everyone, that he's part of the family, not their shield. Dorian cries
and, for the first time, stops looking for something to hit so he won't feel it.

> Source: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/10_party.rpy`, `game/51_arcos_dorian.rpy`.

### Theron — three years of work, a name that wasn't his and a theory that was wrong better

**How he joins.** You talk to him in the Ciudadela and choose "What do you
need?" to open "Theron's Authorship". The path goes through Occam's journal in
the monastery, the codex kept on the forest path and the presentation of
evidence. Then `theron_desbloqueado` activates: talk to him again and accept
"Will you join the party?" (+5).

**How to raise affinity.** Precise questions matter to him: with INT 6 in the
library, pointing out that he needs dates and method rather than an argument
already gives +2. Then come the daily chats, the cabin, the minigames and the
+15 in Quazelia.

**How his story develops.** He has spent three years working on a runic coupling
theory and Occam put his name on it; he asks for people who can open a lock
without writing a treatise about it, and carries a hammer "to adjust mechanisms"
that also works if something tries to kill them. After proving the authorship
they expel him: he has no intention of going home defeated and asks to travel
until he has saved enough money or found a theory worth more than his return. In
Quazelia he discovers he was wrong, and smiles: runes aren't vessels, they're
interfaces. "I can pilot now. And now I know exactly how much I don't know. It's
a wonderful feeling." The ending leaves him three ways out: demand Occam's
position, refuse it and ask to leave, or forgive him, correct the authorship and
share the knowledge.

> Source: `game/31_ciudadela_dialogos.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/10_party.rpy`, `game/53_arcos_theron.rpy`.

### Wren — the healer who refused to work out of pity

**How she joins.** At the Ciudadela guild you hire her services: 50 coins for
four battles. During the contract she enters the active party and the other
companions become available; when it ends they return. After **three**
contracts she says it's worth continuing and stays on with an explicit deal:
the rare ingredients from loot are hers, not the documents or the quest
rewards.

**How to raise affinity.** Helping her sort out the cases with INT 6 gives +2;
obtaining alraune essence and preparing the medicine for Ralf gives +5. The
guild chats, the cabin, the minigames and the +20 at the end of her arc all add
up.

**How her story develops.** She greets you by asking how much it pays and what
time you finish; the "hello" comes later. She works, makes potions, studies and
makes sure her brother Ralf is still breathing. Ralf doesn't want to live just
so she won't be afraid: he wants to go to the fair, catch a ridiculous fish and
choose his own seat. Wren agrees, and he asks her to bring bread. For his
treatment they look for alraunes on the path. In the end, if Ralf's necklace
received the blessing under the altar in Extenia, Wren speaks Fénix: the light
holds a door while he decides whether to cross, the pendants shatter and the
gift can't be repeated. Without the blessing, Wren stays holding his hand until
his last breath. In romance she doesn't accept half measures and refuses to
start if you already have another partner.

> Source: `game/32_irene_gremio.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/35_ajustes_sin_arte.rpy`, `game/52_arcos_wren.rpy`, `game/06_afinidad.rpy`.

### Elyra — two centuries and still running when something hurts

**How she joins.** You find her on the walls of Ciudadela. Talking isn't enough:
her condition is that Mira, Dorian, Theron, Wren and Sable are already recruited.
If not, she says it herself: "Gather Mira, Dorian, Theron, Wren and Sable. I come
last, like dessert." With the group complete, "Would you travel with us?" makes
her join with +10.

**How to raise affinity.** Her daily conversations give +1 or +2; in the cabin
there are shared activities with Mira that require both of them to have at least
15 affinity. Target practice with her gives +1 if you win, and Hernes's letter
in Lumensia opens her final stage (+20).

**How her story develops.** A 200-year-old half-elf who looks 22, she enjoys
what she finds and sometimes uses another adventure to put off a conversation.
In Lumenia she opens her human father's house: Thomas didn't promise to watch
her grow up, he promised to be there for her birth, and he didn't arrive. In
Slevferia her mother Alindras tells her: "Knowing how something ends doesn't
mean it isn't worth living through." Mother and daughter embrace for the first
time in fifty years and agree to talk again without rehearsed answers. Then
Hernes's grandson hands her a letter kept for years and Elyra visits Belios's
grave for the first time since his death: "You look terrible. I still look
fantastic." She tries to smile, can't, and finally stays until she finishes
crying. Her romance promises nothing that can't be delivered: "Friends with
benefits. Sounds efficient."

> Source: `game/86_apoyo_mira_wren.rpy`, `game/31_ciudadela_dialogos.rpy`,
> `game/36_ciudadela_vidas_y_misiones.rpy`, `game/54_arcos_elyra.rpy`,
> `docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md`.

### Sable — the samurai who chose her own name

**How she joins.** At the Ciudadela Coliseum she agrees to talk after you beat
Gorrak twice: "Beat Gorrak twice. Then you and I can talk about fighting." With
`mision_coliseo` active, the duel is only offered in the morning; winning it
adds her to the party with +15 affinity.

**How to raise affinity.** The Coliseum chats give +1, +2 or +3, target practice
and the cabin add points, and the resolution of her arc grants +20.

**How her story develops.** She used to be a samurai, had Sombra, strength and
too much confidence; she lost the Don and learned to do without it. She dreams
of her old party defeated and Geras disappearing amid screams: Marek had hired
him to watch over her without knowing how to ask her to come back. In Bahía
Wyndmere nobody knows the name Sable, but Orin recognizes Roselia's description.
On the boat, with clean hands and weapons set aside, she tells her father: "I
want to go fishing with you. We still need to talk about Geras" and demands: "And
call me Sable. It's the name I chose." A sea monster forces Mano Limpia to fight:
evasion, reading and counterattack. Marek can survive or die; if he dies, neither
potions, nor the defibrillator, nor Fénix bring him back. Her romance sums it up
without frills: "Fighting with you is easy. Needing you is the part I don't like."

> Source: `game/31_ciudadela_dialogos.rpy`, `game/32_ciudadela_reclutas.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/55_arcos_sable.rpy`.

## Who isn't in this system

- **Kael** is the protagonist, not a recruitment.
- **Bram** appears from the start of the game and has his own epilogue, but is
  not in the affinity dictionary and has no recruitment label in the files
  reviewed (`game/00_core.rpy`, `game/71_epilogos.rpy`).
- **Ysolda** has her own epilogue and her outcome is decided in the main
  campaign, with no entry in the six companions' affinity system
  (`game/71_epilogos.rpy`).
- **Marek** is part of Sable's arc; he isn't added to `afinidad` or to
  `agregar_companero()` (`game/00_core.rpy`, `game/55_arcos_sable.rpy`).

## How it connects to the endings

Completing the six arcs opens the reunion of the whole group at the southern
cabin after the individual epilogues. The outcomes depend on the arc, the
recruitment, the partner and who is still alive; so coming back for a conversation
or winning a minigame isn't just numbers: it changes which scene is written at
the end. See [Endings and epilogues](#/wiki/finales-y-epilogos).

> Source: `game/71_epilogos.rpy`, `game/99_cierre_epilogos_20261101.rpy`.
