---
slug: finales-y-epilogos
title: "Endings and Epilogues"
summary: "Final battle, farewell, reunion and credits; character epilogues, completion party and the state of the continent after freeing the souls."
translation_status: reviewed
---
Endings and Epilogues is a game system of Braviestale: Final battle, farewell, reunion and credits; character epilogues, completion party and the state of the continent after freeing the souls.
**farewell**, the **final reunion**, the **credits** and, afterwards, the **character epilogues**
and a **completion party** (`game/69_campana_final.rpy`, `game/71_epilogos.rpy`,
`game/99_cierre_epilogos_20261101.rpy`).

<!-- spoiler -->
## Ending sequence

| Piece | Label | Function |
|---|---|---|
| Final battle | `campana_combate_final` | Resolves the campaign's climax. |
| Farewell | `campana_despedida` | Closes the journey before the epilogue. |
| Final reunion | `campana_reunion_final` | Gathering after the ending. |
| Credits | `campana_creditos` | Closing of the game. |

After the `continente_final` stage, if the plane is enabled the group travels to `fin_llegada`
(`game/69_campana_compat.rpy`).

## Character epilogues

Each companion has their own epilogue, and the supporting characters (Bram, Ysolda) have theirs:

- `epilogo_dorian` · `epilogo_mira` · `epilogo_theron` · `epilogo_wren` ·
  `epilogo_elyra` · `epilogo_sable` · `epilogo_bram`

The epilogues are shown only once (they are marked as seen) and depend on the state of the arc,
the romance and who survives. There is also a **joint Dorian and Sable epilogue**
when the protagonist ends up with Mira, both are still alive and both arcs are complete
(`dorian_sable_epilogo_conjunto`).

## The completion party

If all arcs are finished, a birthday party is held that gathers whoever
can be present:

> **«Theron checks the plane and arranges the pickups before going to fetch anyone. Everyone
> keeps a life to return to after the party.»**

> **«The invitations pass among those who can meet. There will be no plane pickup;
> the places of those who are absent are kept without making them appear.»**

The journal records: *«Completion party: arcs finished; N years old. Those who could be there gathered. The calendar did not change for celebrating.»*

## The continent afterwards

Once the souls are freed, the Forgotten Continent begins to recover, but it does not heal on its own:

> **«Among the turned earth a few shoots appear. They are small; they have not covered the ruins nor
> repaired what happened here.»**

> **«Freeing the souls let life begin to return to the continent. It has not by itself healed
> the transformed villagers.»**

If Ysolda fell, the final detail changes:

> **«Where Ysolda fell, a shoot opens among the stones. [player_name!q]
> pauses for a moment before following the group.»**

> Sources: `game/69_campana_final.rpy`, `game/69_campana_compat.rpy`,
> `game/71_epilogos.rpy`, `game/99_cierre_epilogos_20261101.rpy`.
