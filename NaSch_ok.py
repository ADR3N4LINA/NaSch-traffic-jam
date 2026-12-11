import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# ============================================================================
# Model Nagela-Schreckenberga (1992), ruch drogowy na pierścieniu
#
# WYMAGANIA:
#   Python 3.8+
#   pip install numpy matplotlib
#   (animation, widgets i colors są częścią matplotliba, osobno ich nie instalujemy)
#
# URUCHOMIENIE:
#   python simulation.py   -> animacja na żywo z suwakami; potrzebuje okna graficznego
#                             (nie zadziała w Colabie ani przez SSH)
#   python NaSch_ok.py     -> zapisuje pliki PNG (bez okien); diagram fundamentalny
#                             dla dużego L_FUND liczy się kilka minut
# ============================================================================
# WYNIK: fig1a/fig1b_spacetime_kolor.png, fig1a/fig1b_spacetime_num.png, fig2_fundamental.png

L_FUND       = 5000      #długość toru do diagramu fundamentalnego
L_SPT        = 70           #długość toru do diagramów czasoprzestrzennych
VMAX         = 5
P            = 0.0
T_SPT        = 40
WARMUP       = L_FUND * 10
KROKI_POMIAR = 10000        #łączna liczba kroków pomiarowych na gęstość (jak w artykule)
BLOK_KROKOW  = 100          #długość okna czasowego dla jednej kropki (100 kroków)


def init_ring(L, density, rng, vmax=VMAX):
    N = max(1, int(round(density * L)))
    pos = np.sort(rng.choice(L, size=N, replace=False))
    vel = np.zeros(N, dtype=int)
    return pos, vel


def step_ring(pos, vel, L, p, vmax, rng, return_after_update=False):
    N = len(pos)
    if N == 0:
        if return_after_update:
            return pos, vel, vel.copy()
        return pos, vel

    gap = np.array([L - 1]) if N == 1 else (np.roll(pos, -1) - pos - 1) % L

    # 1. Przyspieszanie
    vel = np.minimum(vel + 1, vmax)
    # 2. Hamowanie
    vel = np.minimum(vel, gap)
    # 3. Losowe spowolnienie
    slow = rng.random(N) < p
    vel = np.where(slow & (vel > 0), vel - 1, vel)

    vel_after_update = vel.copy()

    # 4. Ruch
    pos = (pos + vel) % L

    if return_after_update:
        return pos, vel, vel_after_update
    return pos, vel


def symulacja(gestosc, L, T, p=P, vmax=VMAX, seed=42, warmup=WARMUP):
    rng = np.random.default_rng(seed)
    pos, vel = init_ring(L, gestosc, rng, vmax)

    for _ in range(warmup):
        pos, vel = step_ring(pos, vel, L, p, vmax, rng)

    spacetime = np.full((T, L), -1, dtype=int)
    for t in range(T):
        pos, vel, vel_before_move = step_ring(
            pos, vel, L, p, vmax, rng, return_after_update=True
        )
        old_pos = (pos - vel_before_move) % L
        spacetime[t, old_pos] = vel_before_move

    return spacetime


def diagram_fundamentalny(
    L=L_FUND,
    p=P,
    vmax=VMAX,
    kroki_pomiar=KROKI_POMIAR,
    blok_krokow=BLOK_KROKOW,
    warmup=WARMUP,
    seed=42,
):

    assert kroki_pomiar % blok_krokow == 0, "kroki_pomiar musi dzielić się przez blok_krokow"
    n_blokow = kroki_pomiar // blok_krokow

    rng = np.random.default_rng(seed)
    #gestosci = np.linspace(0.01, 0.999, 200)
    #gestosci = np.linspace(0.01, 0.999, 60)
    gestosci = np.sort(np.append(np.linspace(0.01, 0.999, 60),1/6))

    xs, qs = [], []
    srednie = []

    for rho in gestosci:
        pos, vel = init_ring(L, rho, rng, vmax)

        for _ in range(warmup):
            pos, vel = step_ring(pos, vel, L, p, vmax, rng)

        q_kroki = np.empty(kroki_pomiar, dtype=float)
        for t in range(kroki_pomiar):
            pos, vel = step_ring(pos, vel, L, p, vmax, rng)
            q_kroki[t] = vel.sum() / L

        q_bloki = q_kroki.reshape(n_blokow, blok_krokow).mean(axis=1)
        xs.extend([rho] * n_blokow)
        qs.extend(q_bloki)
        srednie.append(q_kroki.mean())

    return gestosci, np.array(srednie), np.array(xs), np.array(qs)


# style ----------------------------------------------------------------------

BG, FG, MUTED, SPINE = '#ffffff', '#000000', '#000000', '#000000'
LINIA, SWOBODNY, PUNKTY = '#1f6feb', '#d9480f', '#6e7781'
SZARY = '#808080'

KOLORY = ['#ffffff', '#c62828', '#e65100', '#f9a825', '#558b2f', '#2e7d32', '#00c853']
cmap   = ListedColormap(KOLORY)


def styl_osi(ax, xlabel, ylabel):
    ax.set_facecolor(BG)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.tick_params(colors=MUTED)
    for sp in ax.spines.values():
        sp.set_edgecolor(SPINE)


# symulacje ------------------------------------------------------------------

print(f'Symulacja ρ=0.03 na L={L_SPT} ...')
st_maly = symulacja(0.03, L=L_SPT, T=T_SPT, p=P, vmax=VMAX, seed=3, warmup=WARMUP)

print(f'Symulacja ρ=0.25 na L={L_SPT} ...')
st_duzy = symulacja(0.25, L=L_SPT, T=T_SPT, p=P, vmax=VMAX, seed=18, warmup=WARMUP)

print('Diagram fundamentalny')
gestosci, przeplyw, x_k, q_k = diagram_fundamentalny(
    L=L_FUND,
    p=P,
    vmax=VMAX,
    kroki_pomiar=KROKI_POMIAR,
    blok_krokow=BLOK_KROKOW,
    warmup=WARMUP,
    seed=42,
)

idx_max = np.argmax(przeplyw)
rho_max = gestosci[idx_max]
q_max   = przeplyw[idx_max]

print()
print(f'  Maksymalny przepływ:  q_max = {q_max:.4f}')
print(f'  Przy gęstości:        ρ     = {rho_max:.4f}')
print(f'  Parametry:            L={L_FUND}, vmax={VMAX}, p={P}, warmup={WARMUP}, kroki={KROKI_POMIAR}')
print()




# wykresy czasoprzestrzenne ------------------------------------------------

PANELE = [
    (st_maly, 'Rys. 1: ρ = 0,03 aut/komórkę (ruch płynny)',      'fig1a'),
    (st_duzy, 'Rys. 2: ρ = 0,25 aut/komórkę (fala stop-and-go)', 'fig1b'),
]


def rysuj_kolor(st, tytul, plik):
    L_rys = st.shape[1]
    T_rys = st.shape[0]

    fig_w = 11.0
    obszar_w = 0.92
    obszar_h = 0.92
    fig_h = min(max(fig_w * (obszar_w / obszar_h) * (T_rys / L_rys) + 1.2, 4.0), 25.0)

    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title(tytul, fontsize=13, pad=26, color=FG)

    ax.annotate('', xy=(1.0, 0.97), xytext=(0.04, 0.97),
                arrowprops=dict(arrowstyle='->', lw=1.2, color=FG))
    ax.annotate('', xy=(0.04, 0.0), xytext=(0.04, 0.97),
                arrowprops=dict(arrowstyle='->', lw=1.2, color=FG))
    ax.text(0.52, 1.0, 'space (road)', ha='center', va='bottom',
            fontsize=14, family='serif', color=FG)
    ax.text(0.005, 0.5, 'time', rotation=90, ha='left', va='center',
            fontsize=14, family='serif', color=FG)

    ax.imshow(
        st + 1,
        cmap=cmap,
        vmin=0,
        vmax=6,
        interpolation='nearest',
        extent=[0.07, 0.07 + obszar_w, 0.94 - obszar_h, 0.94],
        aspect='equal',
    )

    fig.savefig(plik, dpi=150, bbox_inches='tight', facecolor=BG)
    return fig


for st, tytul, prefix in PANELE:
    rysuj_kolor(st, tytul, f'{prefix}_spacetime_kolor.png')
    print('Zapisano', f'{prefix}_spacetime_kolor.png')

plt.close('all')


def rysuj_num(st, tytul, plik):
    L_rys = st.shape[1]
    T_rys = st.shape[0]

    linie = [''.join('.' if v < 0 else str(v) for v in wiersz) for wiersz in st]

    fig_h = min(0.22 * T_rys + 2.2, 60)
    fig_w = 11
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=BG)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title(tytul, fontsize=13, pad=26, color=FG)

    ax.annotate('', xy=(1.0, 0.97), xytext=(0.04, 0.97),
                arrowprops=dict(arrowstyle='->', lw=1.2, color=FG))
    ax.annotate('', xy=(0.04, 0.0), xytext=(0.04, 0.97),
                arrowprops=dict(arrowstyle='->', lw=1.2, color=FG))
    ax.text(0.52, 1.0, 'space (road)', ha='center', va='bottom',
            fontsize=14, family='serif', color=FG)
    ax.text(0.005, 0.5, 'time', rotation=90, ha='left', va='center',
            fontsize=14, family='serif', color=FG)

    szer_osi = 0.92
    fs = szer_osi * fig_w * 72 / L_rys / 0.602 * 0.75

    dy = 0.92 / T_rys
    for i, linia in enumerate(linie):
        y = 0.94 - i * dy
        ax.text(0.07, y, linia, family='monospace', fontsize=fs,
                va='top', ha='left', color=FG)

    fig.savefig(plik, dpi=150, bbox_inches='tight', facecolor=BG)
    return fig


for st, tytul, prefix in PANELE:
    rysuj_num(st, tytul, f'{prefix}_spacetime_num.png')
    print('Zapisano', f'{prefix}_spacetime_num.png')

plt.close('all')


# diagram fundamentalny ------------------------------------------------------

fig2, ax = plt.subplots(figsize=(7, 5), facecolor=BG)
ax.scatter(x_k, q_k, s=3, alpha=0.35, color=PUNKTY,
           label=f'średnie co {BLOK_KROKOW} kroków')
ax.plot(gestosci, przeplyw, 'o-', ms=2, lw=1, color=LINIA,
        label=f'średnia z {KROKI_POMIAR} kroków')

# pionowa szara linia przez maksimum i etykieta pod osią X
ax.axvline(rho_max, color=SZARY, ls='--', lw=1.2,
           label=f'maks: q = {q_max:.3f} przy ρ = {rho_max:.3f}')

ax.set_ylim(0, 1) #####
ax.set_xlim(0, 1)


#ax.set_title('Rys. 4: weryfikacja modelu dla p = 0', color=FG, fontsize=11)
ax.set_title('Rys. 3: wykres fundamentalny przepływ vs gęstość', color=FG, fontsize=11)

styl_osi(ax, 'Gęstość ρ', 'Przepływ q')
ax.grid(True, color='#cccccc')
ax.legend(facecolor=BG, edgecolor='#999999', labelcolor=FG, loc='upper right')
plt.tight_layout()
fig2.savefig('fig2_fundamental.png', dpi=150, facecolor=BG)
print('Zapisano fig2_fundamental.png')
plt.close('all')