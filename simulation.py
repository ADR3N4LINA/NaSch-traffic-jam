
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider, Button
from matplotlib.colors import LinearSegmentedColormap

L       = 500   # długość drogi
VMAX    = 5       # max prędkość
ST_ROWS = 200  # ile kroków widać 

cmap = LinearSegmentedColormap.from_list(
    'speed', ['#1a1a2e', '#c0392b', '#e67e22', '#f1c40f', '#27ae60', '#00e676'])
cmap.set_bad('#1a1a2e')   # puste komórki


# ── model NaSch ──────────────────────────────────────────

def init(density):
    N   = max(1, int(density * L))
    pos = np.sort(np.random.choice(L, N, replace=False))
    return pos, np.full(N, VMAX)

def krok(pos, vel, p):
    order    = np.argsort(pos)                                   
    pos, vel = pos[order], vel[order]

    nast      = np.roll(pos, -1)
    nast[-1] += L
    gap       = nast - pos - 1

    vel = np.minimum(vel + 1, VMAX) #przyspieszenie 
    vel = np.minimum(vel, gap) #hamowanie 
    vel[( np.random.random(len(vel)) < p) & (vel > 0)] -= 1
    return (pos + vel) % L, vel # normalny ruch 


# ── stan ─────────────────────────────────────────────────

pos, vel  = init(0.08)
spacetime = np.full((ST_ROWS, L), -1)   # -1=puste, 0..5=prędkość
krok_nr   = 0
running   = False
akum      = 0.0                          
cyfry     = False                        


# ── rysunek ──────────────────────────────────────────────

fig = plt.figure(figsize=(10, 9), facecolor='#0d1117')
fig.canvas.manager.set_window_title('NaSch — Nagel & Schreckenberg (1992)')

ax = fig.add_axes([0.08, 0.20, 0.89, 0.78], facecolor='#0d1117')
ax.set_title(f'Model NaSch — Nagel & Schreckenberg (1992)   |   L={L}, v_max={VMAX}',
             color='#e6edf3', fontsize=10, pad=5)
im = ax.imshow(spacetime, aspect='auto', interpolation='nearest', cmap=cmap,
               vmin=0, vmax=VMAX, extent=[0, L, ST_ROWS, 0])
# napisy z cyframi (jeden na wiersz) - widoczne tylko w trybie cyfr
fs = 0.89 * fig.get_figwidth() * 72 / L / 0.602
wiersze_txt = [ax.text(0, i + 0.5, '', ha='left', va='center', color='#e6edf3',
                       fontfamily='monospace', fontsize=fs, visible=False) for i in range(ST_ROWS)]

ax.set_xlabel('Pozycja x [komórki]', color='#8b949e', fontsize=9)
ax.set_ylabel(f'Czas t [ostatnie {ST_ROWS} kroków]', color='#8b949e', fontsize=9)
ax.tick_params(colors='#8b949e', labelsize=8)

def etykieta(x, ha, color):
    return ax.text(x, 0.03, '', transform=ax.transAxes, ha=ha, va='bottom', fontsize=8.5,
                   color=color, fontfamily='monospace',
                   bbox=dict(boxstyle='round,pad=0.3', fc='#161b22', ec='#30363d', alpha=0.9))

txt_stat = etykieta(0.98, 'right', '#e6edf3')
txt_faza = etykieta(0.02, 'left',  '#f9a825')

# suwaki
def suwak(y, nazwa, vmin, vmax, init_val, color):
    sl = Slider(fig.add_axes([0.15, y, 0.55, 0.025], facecolor='#161b22'),
                nazwa, vmin, vmax, valinit=init_val, color=color)
    sl.label.set_color('#8b949e')
    sl.valtext.set_color(color)
    for t in (sl.label, sl.valtext):
        t.set_fontsize(8); t.set_fontfamily('monospace')
    return sl

sl_rho = suwak(0.11, 'ρ (gęstość)',   0.02, 0.95, 0.08, '#58a6ff')
sl_p   = suwak(0.07, 'p (losowość)',  0.00, 1.00, 0.50, '#58a6ff')
sl_spd = suwak(0.03, 'kroki/klatkę', 0.1,  5.0,  1.0,  '#3fb950')

# przyciski
def przycisk(x, tekst, color, hover):
    b = Button(fig.add_axes([x, 0.06, 0.065, 0.05], facecolor='#161b22'),
               tekst, color=color, hovercolor=hover)
    b.label.set_color('#e6edf3'); b.label.set_fontsize(9); b.label.set_fontfamily('monospace')
    return b

btn_play  = przycisk(0.76, '▶ Start',   '#1f6feb', '#388bfd')
btn_reset = przycisk(0.83, '↺ Reset',   '#21262d', '#30363d')
btn_tryb  = przycisk(0.90, '123 Cyfry', '#21262d', '#30363d')

# legenda gradientu
leg = fig.add_axes([0.07, 0.005, 0.35, 0.012])
leg.imshow(np.linspace(0, 1, 256).reshape(1, -1), aspect='auto', cmap=cmap, extent=[0, 1, 0, 1])
leg.set_yticks([])
leg.set_xticks([0, 0.5, 1])
leg.set_xticklabels(['v=0 stop', 'v=2-3', 'v=5 max'],
                    color='#8b949e', fontsize=7, fontfamily='monospace')
leg.tick_params(length=0)

for a in (ax, leg):
    for sp in a.spines.values(): sp.set_edgecolor('#30363d')


# ── odświeżanie i callbacki ──────────────────────────────

def odswiez ():
    if cyfry:
        for t, w in zip(wiersze_txt, spacetime):
            t.set_text(''.join(' ' if v < 0 else str(v) for v in w))
    else:
        im.set_data(np.ma.masked_less(spacetime, 0))

    rho = sl_rho.val
    txt_stat.set_text(f'krok={krok_nr:5d}  ρ={rho:.2f}  q={vel.sum() / L:.3f}  v̄={vel.mean():.2f}')

    # tekst, kolor = (('ruch laminarny',   '#3fb950') if rho < 0.10 else
    #                 ('przejście fazowe', '#d29922') if rho < 0.18 else
    #                 ('fale stop-and-go', '#f85149'))
    # txt_faza.set_text(tekst); txt_faza.set_color(kolor)

def ustaw_play(on):
    global running
    running = on
    btn_play.label.set_text('⏸ Pauza' if on else '▶ Start')
    btn_play.color = '#388bfd' if on else '#1f6feb'
    fig.canvas.draw_idle()

def ustaw_tryb(on):
    global cyfry
    cyfry = on
    im.set_visible(not on)
    leg.set_visible(not on)
    for t in wiersze_txt:
        t.set_visible(on)
    btn_tryb.label.set_text('▦ Kolory' if on else '123 Cyfry')
    odswiez ()
    fig.canvas.draw_idle()

def reset(_=None):
    global pos, vel, spacetime, krok_nr
    pos, vel  = init(sl_rho.val)
    spacetime = np.full((ST_ROWS, L), -1)
    krok_nr   = 0
    odswiez ()

def on_reset(event):
    ustaw_play(False)
    reset()

btn_play.on_clicked(lambda event: ustaw_play(not running))
btn_reset.on_clicked(on_reset)
btn_tryb.on_clicked(lambda event: ustaw_tryb(not cyfry))
sl_rho.on_changed(reset)


# ── pętla animacji ───────────────────────────────────────

def animate(frame):
    global pos, vel, spacetime, krok_nr, akum
    if not running:
        return

    akum += sl_spd.val
    kroki = int(akum)
    akum -= kroki

    for _ in range(kroki):
        pos, vel = krok(pos, vel, sl_p.val)
        krok_nr += 1

        wiersz = np.full(L, -1)
        wiersz[pos] = vel
        spacetime = np.vstack([spacetime[1:], wiersz])   # nowy wiersz na dole

    odswiez ()

ani = animation.FuncAnimation(fig, animate, interval=30, blit=False, cache_frame_data=False)

odswiez ()
plt.show()
