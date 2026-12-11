# NaSch-traffic-jam

Symulacja ruchu drogowego według modelu Nagela-Schreckenberga (K. Nagel, M. Schreckenberg, J. Phys. I France 2 (1992) 2221). Projekt "Fizyka systemów".

## Biblioteki

```
pip install numpy matplotlib
```

Python 3.8+. Moduły `matplotlib.animation`, `matplotlib.widgets` i `matplotlib.colors` są częścią matplotliba.

## Pliki

| Plik | Co przedstawia | Na podstawie czego |
|---|---|---|
| `simulation.py` | animacja ruchu aut na żywo (diagram czasoprzestrzenny), suwaki gęstości ρ, prawdopodobieństwa p i szybkości, tryb kolorów lub cyfr | reguły modelu R1-R4 liczone krok po kroku w pętli animacji |
| `NaSch_ok.py` | wykresy do raportu: diagramy czasoprzestrzenne dla ρ = 0,03 i 0,25 oraz diagram fundamentalny (przepływ q vs gęstość ρ) | ta sama symulacja (pierścień, v = 0 na starcie, rozgrzewka), parametry w stałych na początku pliku |

## Uruchomienie

```
python simulation.py
python NaSch_ok.py
```

- `simulation.py` otwiera okno z animacją (potrzebny interaktywny backend matplotliba; nie działa w Colabie ani przez SSH).
- `NaSch_ok.py` nie otwiera okien, tylko zapisuje pliki. Diagram fundamentalny dla dużego `L_FUND` liczy się kilka minut.

## Co powstaje

`NaSch_ok.py` zapisuje w bieżącym folderze:

- `fig1a_spacetime_kolor.png`, `fig1b_spacetime_kolor.png`: diagramy czasoprzestrzenne w kolorach (ρ = 0,03 i 0,25)
- `fig1a_spacetime_num.png`, `fig1b_spacetime_num.png`: te same diagramy z cyframi (prędkości aut)
- `fig2_fundamental.png`: diagram fundamentalny (kropki: średnie z 100 kroków, linia: średnia z całego pomiaru)

`simulation.py` nic nie zapisuje, tylko wyświetla animację.