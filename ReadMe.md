# Algorithmes de Flots

Implémentation Python des algorithmes de flot maximum et de flot à coût minimum.

---

## Fichiers

| Fichier | Rôle |
|---|---|
| `main.py` | Point d'entrée — parsing des arguments et dispatch |
| `max_flow.py` | Ford-Fulkerson (DFS) + extraction de la coupe minimale |
| `min_cost.py` | Flot à coût min : Bellman-Ford (`-mc`) et Dijkstra (`-mcd`) |
| `neg_cycle.py` | Détecteur de cycles négatifs — appelé avant chaque résolution |

---

## Utilisation

```bash
python main.py <type_probleme> <fichier.txt>
```

| Type | Algorithme |
|---|---|
| `-mf` | Flot maximum — Ford-Fulkerson (DFS) |
| `-mc` | Flot à coût minimum — chemins successifs (Bellman-Ford) |
| `-mcd` | Flot à coût minimum — Dijkstra avec coûts réduits |

---

## Format d'entrée

```
<nb_noeuds> <nb_arcs> <source> <puits>
<u> <v> <capacite> <cout_unitaire>
...
```

La colonne `cout_unitaire` est ignorée pour `-mf`.

---

## Exemples

```bash
python main.py -mf  mf_ex1.txt   # flot max
python main.py -mc  mc_ex1.txt   # coût min, Bellman-Ford
python main.py -mcd mc_ex1.txt   # coût min, Dijkstra
```

Fichiers d'exemple fournis : `mf_ex1.txt`, `mc_ex1.txt`, `mc_ex2.txt`, `mc_ex3.txt`.