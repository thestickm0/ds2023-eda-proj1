"""Build the project infographic (infographic.png and infographic.pdf).

Takeaway: the genres audiences rate highest are not the ones that make the most money.
Styled as a movie-theater poster: a burgundy marquee header, ticket-stub stat cards,
and a film-strip credits footer.
Run:  python make_infographic.py
"""
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
import numpy as np
import pandas as pd

# ------------------------------------------------------------------ palette
CURTAIN = '#7a210f'     # burgundy: marquee, and "rated higher than it earns"
SAGE = '#a3b18a'        # sage: accents on dark/burgundy grounds
SAGE_DEEP = '#66764c'   # deeper sage for chart marks on cream (#a3b18a is only 2:1 on cream)
STONE = '#dad7cd'       # warm stone: ticket cards, panels
CREAM = '#f4f1ea'       # page (a lighter tint of the stone)
CHARCOAL = '#2b2724'    # theater dark: ink, film strip, "Animation"
INK2, MUTED = '#5c564f', '#8a847a'
GRID, GRAY_MARK, DOT = '#ddd8cc', '#c9c3b6', '#bdb6a6'

# Fonts: the Mac fonts the poster was designed with, else the open-licensed look-alikes bundled
# in fonts/ (Anton for DIN Condensed, Fira Sans for Avenir Next), so the layout fits on any computer.
for font_file in (Path(__file__).resolve().parent / 'fonts').glob('*.ttf'):
    font_manager.fontManager.addfont(str(font_file))
available = {f.name for f in font_manager.fontManager.ttflist}
def first_font(options):
    return next((f for f in options if f in available), 'DejaVu Sans')
DISPLAY = first_font(['DIN Condensed', 'Anton'])   # marquee lettering
BODY = first_font(['Avenir Next', 'Fira Sans'])
plt.rcParams.update({'font.family': [BODY, 'DejaVu Sans'], 'text.color': CHARCOAL,
                     'axes.labelcolor': INK2, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.edgecolor': GRAY_MARK})
DISPLAY_FAMILY = [DISPLAY, 'DejaVu Sans']     # DejaVu fills glyphs the display face lacks (≠, →)
# Anton has much taller capitals than DIN Condensed and only one weight: scale it to DIN's cap height
DISPLAY_SCALE = 1.0 if DISPLAY == 'DIN Condensed' else 0.8
DISPLAY_WEIGHT = 'normal' if DISPLAY == 'Anton' else 'bold'
# Anton's tall ascender puts its capitals 0.31 x the font size below a 'top' anchor; DIN's sit right at it
DISPLAY_DROP = 0.31 if DISPLAY == 'Anton' else 0.0
# Anton's own ≠ glyph is drawn as a plain '=', so draw that symbol with math text (DejaVu) instead
NOT_EQUAL = r'$\!\neq\!$' if DISPLAY == 'Anton' else '≠'

# ------------------------------------------------------------------ data
movies = pd.read_csv('tmdb-movies.csv').drop_duplicates()
# Data fix: The Net (1995) lists $1.106B in revenue, its $110.6M worldwide gross with an extra digit
the_net = movies['imdb_id'] == 'tt0113957'
movies.loc[the_net, 'revenue'] //= 10
movies.loc[the_net, 'revenue_adj'] /= 10
for col in ['budget_adj', 'revenue_adj']:
    movies[col] = movies[col].replace(0, np.nan).where(lambda s: s >= 1e4)
movies['profit'] = movies['revenue_adj'] - movies['budget_adj']

def genre_table(df, min_films=30):
    """Median profit, average rating (films with 50+ votes) and ranks for each genre."""
    gen = (df.dropna(subset=['genres'])
           .assign(genre=lambda d: d['genres'].str.split('|'))
           .explode('genre'))
    gen = gen[gen['genre'] != 'TV Movie']
    t = gen.dropna(subset=['profit']).groupby('genre').agg(profit=('profit', 'median'), n=('id', 'count'))
    t['rating'] = gen[gen['vote_count'] >= 50].groupby('genre')['vote_average'].mean()
    t = t[t['n'] >= min_films].dropna()
    t['rank_rating'] = t['rating'].rank(ascending=False, method='first').astype(int)
    t['rank_profit'] = t['profit'].rank(ascending=False, method='first').astype(int)
    t['shift'] = t['rank_rating'] - t['rank_profit']      # + means it earns better than it rates
    return t

def rating_r2(df):
    """Share of the variation in log box office explained by rating (film level)."""
    f = df.dropna(subset=['revenue_adj'])
    return f['vote_average'].corr(np.log10(f['revenue_adj'])) ** 2

def rank_corr(t):
    """Rank correlation between a genre's rating rank and its profit rank (+1 = same order)."""
    return t['rank_rating'].corr(t['rank_profit'])

g = genre_table(movies)
N_GENRES = len(g)

films = movies.dropna(subset=['revenue_adj']).copy()
films['log_rev'] = np.log10(films['revenue_adj'])
r = films['vote_average'].corr(films['log_rev'])
slope, intercept = np.polyfit(films['vote_average'], films['log_rev'], 1)

# ---- era check (presentation feedback): TMDb launched in 2008, so older films are rated in
# hindsight and the older films with money data skew toward well-known titles. Re-run the two
# headline measures on recent films only and report both numbers on the poster.
RECENT_FROM = 2000
recent = movies[movies['release_year'] >= RECENT_FROM]
g_recent = genre_table(recent)
r2_all, r2_recent = r * r, rating_r2(recent)
rho_all, rho_recent = rank_corr(g), rank_corr(g_recent)
n_recent = recent['revenue_adj'].notna().sum()
older_share = (films['release_year'] < RECENT_FROM).mean()

print(f'\nEra check, films released {RECENT_FROM}-2015 vs all years')
print(f'  film level: rating explains {r2_recent:.1%} of box office ({r2_all:.1%} all years)')
print(f'  genre level: rating-rank vs profit-rank correlation {rho_recent:+.2f} ({rho_all:+.2f} all years)')
print(f'  {len(g_recent)} genres qualify in the recent subset (vs {len(g)})')
print(g_recent.sort_values('rank_rating')[['rating', 'rank_rating', 'profit', 'rank_profit', 'n']]
      .assign(profit=lambda d: d['profit'].map(lambda x: f'${x / 1e6:.0f}M')).to_string(), '\n')

def film(title):
    return films.loc[films['original_title'] == title].iloc[0]

shawshank, spiderman = film('The Shawshank Redemption'), film('Spider-Man 3')
times = spiderman['revenue_adj'] / shawshank['revenue_adj']
doc = g.loc['Documentary']

def money(x):
    if x >= 1e9:
        return f'${x / 1e9:.1f}B'
    return f'${x / 1e6:.0f}M'

# ------------------------------------------------------------------ canvas
# Everything is placed in inches: x from the left edge, y from the top edge.
FOOTER = (
    'Data: TMDb movie dataset, 10,865 films released 1960–2015. Money is inflation-adjusted to 2010 dollars; '
    f'profit = revenue − budget, for the {movies["profit"].notna().sum():,} films that report both. '
    'Revenue is box office only (no home video, TV or streaming income). '
    'Ratings are TMDb user averages; genre averages use films with 50+ votes. '
    'Genres need 30+ films with profit data, and a film counts toward every genre it is tagged with. '
    'These are associations, not causes.\n'
    f'Older films: TMDb launched in 2008, so earlier films were rated in hindsight, and older films with '
    f'money data lean toward well-known hits and classics ({older_share:.0%} of films with revenue predate '
    f'{RECENT_FROM}). Checking {RECENT_FROM}–2015 films alone ({n_recent:,} with revenue): rating explains '
    f'{r2_recent:.0%} of box office ({r2_all:.0%} for all years), and genre rating and profit ranks '
    f'correlate at {rho_recent:+.2f} ({rho_all:+.2f} for all years).'
)
FOOTER_WIDTH, FOOTER_LINE = 150, 0.19          # wrap width (characters), line height (inches)
footer_lines = sum(len(textwrap.wrap(p, FOOTER_WIDTH, break_on_hyphens=False)) for p in FOOTER.split('\n'))

W = 11
H = 19.8 + 0.33 + footer_lines * FOOTER_LINE + 0.40    # page grows with the footer (3 lines = 21.1 in)
X0, X1 = 0.75, 10.25                  # content margins
fig = plt.figure(figsize=(W, H), facecolor=CREAM)
page = fig.add_axes([0, 0, 1, 1], zorder=-1)
page.set_xlim(0, W)
page.set_ylim(H, 0)
page.axis('off')

def text(x, y, s, size, width=None, display=False, max_width=None, **kw):
    """Place text in page inches. If it is wider than max_width (default: up to the right margin,
    or between the margins when centred), the font shrinks until it fits, so a wider fallback
    font can never push text off the page or out of its card."""
    if width:
        s = '\n'.join(textwrap.fill(p, width, break_on_hyphens=False) for p in s.split('\n'))
    if display:
        kw.setdefault('fontfamily', DISPLAY_FAMILY)
        kw.setdefault('fontweight', DISPLAY_WEIGHT)
        size *= DISPLAY_SCALE
    kw.setdefault('va', 'top')
    if max_width is None:
        max_width = (W - 2 * X0) if kw.get('ha') == 'center' else X1 - x
    t = page.text(x, y, s, fontsize=size, **kw)
    renderer = fig.canvas.get_renderer()
    for _ in range(3):                                   # shrink to fit (converges in 1-2 steps)
        actual = t.get_window_extent(renderer).width / fig.dpi
        if actual <= max_width:
            break
        size *= max_width / actual * 0.99
        t.set_fontsize(size)
    if display:                                          # Anton: lift capitals up to the anchor
        t.set_y(y - DISPLAY_DROP * size / 72 * {'top': 1, 'center': 0.5}.get(kw['va'], 0))
    return t

def rect(x, y, w, h, color, radius=0.0, **kw):
    style = f'round,pad=0,rounding_size={radius}' if radius else 'square,pad=0'
    page.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style, facecolor=color, edgecolor='none', **kw))

def axes_at(x, top, w, height):
    return fig.add_axes([x / W, 1 - (top + height) / H, w / W, height / H])

# ---- marquee header
rect(0, 0, W, 3.75, CURTAIN)
for y in [0.2, 3.55]:                                   # rows of marquee bulbs
    for x in np.arange(0.3, W, 0.3):
        page.add_patch(Circle((x, y), 0.085, color=CREAM, alpha=0.18, lw=0))
        page.add_patch(Circle((x, y), 0.045, color=CREAM, lw=0))
text(X0, 0.5, 'NOW SHOWING   ·   TMDb MOVIES   ·   10,865 FILMS   ·   1960–2015', 15, display=True, color=SAGE)
text(X0, 0.86, 'THE MOVIES AUDIENCES LOVE MOST\nAREN’T THE ONES THAT MAKE THE MOST MONEY',
     42, display=True, color=CREAM, linespacing=1.02)
text(X0, 2.33,
     'We compared audience ratings with inflation-adjusted profit across 18 genres. The best-rated '
     'genres are among the least profitable. The biggest earners sit in the middle or bottom of the '
     'ratings, with one exception.',
     13, width=98, color=STONE, linespacing=1.4)

# ---- ticket-stub stat cards
tickets = [
    ('No. 01  ·  THE PARADOX', '1st → last',
     f'Documentaries are the best-rated genre (avg {doc["rating"]:.1f}/10) '
     f'and the least profitable ({money(doc["profit"])} median profit)'),
    ('No. 02  ·  THE GAP', f'{times:.0f}×',
     f'Spider-Man 3 (rated {spiderman["vote_average"]:.1f}) earned {times:.0f} times as much as '
     f'The Shawshank Redemption (rated {shawshank["vote_average"]:.1f})'),
    ('No. 03  ·  THE LINK', f'{r * r * 100:.0f}%',
     'of the difference in box office between films is explained by their rating'),
]
gap, ty, th = 0.3, 4.1, 2.15
tw = (X1 - X0 - 2 * gap) / 3
for i, (label, big, small) in enumerate(tickets):
    tx = X0 + i * (tw + gap)
    rect(tx, ty, tw, th, STONE, radius=0.12)
    for nx in [tx, tx + tw]:                                     # punched notches
        page.add_patch(Circle((nx, ty + 0.47), 0.13, color=CREAM, lw=0))
    page.plot([tx + 0.2, tx + tw - 0.2], [ty + 0.47] * 2, color='#b3ac9c', lw=1.2, ls=(0, (2, 3)))
    card_w = tw - 0.5                                            # text area inside the card
    text(tx + 0.25, ty + 0.17, label, 12.5, display=True, color=CURTAIN, max_width=card_w)
    text(tx + 0.25, ty + 0.6, big, 44, display=True, color=CHARCOAL, max_width=card_w)
    text(tx + 0.25, ty + 1.2, small, 10.5, width=37, color=INK2, linespacing=1.35, max_width=card_w)

# ---- feature 1: rank slope chart
text(X0, 6.6, f'RATED HIGHEST {NOT_EQUAL} EARNS MOST', 28, display=True)
text(X0, 7.07, 'Each line follows one genre from its rank by average audience rating (left) '
               'to its rank by median profit per film (right). Genres that move 9 or more places are '
               'highlighted.', 12, width=110, color=INK2, linespacing=1.35)

def classify(row):
    if row.name == 'Animation':
        return CHARCOAL
    if row['shift'] <= -9:
        return CURTAIN
    if row['shift'] >= 9:
        return SAGE_DEEP
    return ''
g['color'] = g.apply(classify, axis=1)

legend = [(CURTAIN, 'Rated much higher than it earns'),
          (SAGE_DEEP, 'Earns much more than it is rated'),
          (CHARCOAL, 'Animation: top 4 on both')]
for (c, label), lx in zip(legend, [X0, X0 + 3.25, X0 + 6.5]):
    page.plot([lx, lx + 0.32], [7.85, 7.85], color=c, lw=3.5, solid_capstyle='round')
    text(lx + 0.42, 7.85, label, 11, color=INK2, va='center')

ax = axes_at(X0, 8.4, X1 - X0, 4.45)
ax.patch.set_alpha(0)
ax.set_xlim(-0.95, 1.95)
ax.set_ylim(N_GENRES + 0.6, 0.4)
ax.axis('off')

for name, row in sorted(g.iterrows(), key=lambda kv: kv[1]['color'] != ''):
    c = row['color']
    y0, y1 = row['rank_rating'], row['rank_profit']
    ax.plot([0, 1], [y0, y1], color=c or GRAY_MARK, lw=3.4 if c else 1.4, solid_capstyle='round',
            zorder=3 if c else 1)
    for x, y in [(0, y0), (1, y1)]:
        ax.scatter(x, y, s=80 if c else 28, color=c or GRAY_MARK, edgecolor=CREAM, linewidth=2,
                   zorder=4 if c else 2)

for name, row in g.iterrows():
    hl = row['color'] != ''
    style = dict(fontsize=12 if hl else 11, color=CHARCOAL if hl else INK2,
                 fontweight='bold' if hl else 'normal', va='center')
    ax.text(-0.05, row['rank_rating'], f'{row["rating"]:.1f}', ha='right', **style)
    ax.text(-0.22, row['rank_rating'], name, ha='right', **style)
    ax.text(1.05, row['rank_profit'], money(row['profit']), ha='left', **style)
    ax.text(1.27, row['rank_profit'], name, ha='left', **style)

for k in range(1, N_GENRES + 1):
    ax.text(-0.93, k, str(k), ha='left', va='center', fontsize=9.5, color=MUTED)
    ax.text(1.93, k, str(k), ha='right', va='center', fontsize=9.5, color=MUTED)

head_style = dict(va='bottom', fontsize=12.5 * DISPLAY_SCALE, color=MUTED, fontfamily=DISPLAY_FAMILY,
                  fontweight=DISPLAY_WEIGHT)
ax.text(-0.05, -0.15, 'AVG RATING (0–10)', ha='right', **head_style)
ax.text(1.05, -0.15, 'MEDIAN PROFIT', ha='left', **head_style)
ax.text(-0.93, -0.15, 'RANK', ha='left', **head_style)
ax.text(1.93, -0.15, 'RANK', ha='right', **head_style)

# ---- feature 2: film-level scatter
page.plot([X0, X1], [13.3, 13.3], color=GRID, lw=1)
text(X0, 13.55, 'FILM BY FILM, A RATING SAYS LITTLE ABOUT THE BOX OFFICE', 28, display=True)
text(X0, 14.02, f'Each dot is one of {len(films):,} films with reported revenue. Better-rated films earn '
                f'slightly more on average (the line), but the spread swamps the trend.',
     12, width=110, color=INK2, linespacing=1.35)

ax2 = axes_at(X0 + 0.75, 14.8, X1 - X0 - 0.75, 2.95)
ax2.set_facecolor(CREAM)
ax2.scatter(films['vote_average'], films['revenue_adj'], s=8, color=DOT, alpha=0.5, linewidth=0, zorder=1)
xs = np.linspace(2, 8.6, 50)
ax2.plot(xs, 10 ** (slope * xs + intercept), color=CHARCOAL, lw=2, zorder=2)
ax2.set_yscale('log')
ax2.set_ylim(3e4, 1e10)
ax2.set_xlim(1.8, 10.9)
ax2.set_yticks([1e5, 1e6, 1e7, 1e8, 1e9, 1e10], ['$100K', '$1M', '$10M', '$100M', '$1B', '$10B'])
ax2.set_xticks(range(2, 11))
ax2.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax2.set_xlabel('Average audience rating (0–10)', fontsize=11)
ax2.set_ylabel('Revenue (2010 $)', fontsize=11)
ax2.tick_params(length=0, labelsize=10)
ax2.grid(axis='y', color=GRID, lw=0.8)
ax2.set_axisbelow(True)
for side in ['top', 'right', 'left']:
    ax2.spines[side].set_visible(False)

callouts = [  # title, color, label position (rating, revenue)
    ('Spider-Man 3', SAGE_DEEP, (3.0, 3.5e9)),
    ('The Smurfs', SAGE_DEEP, (3.0, 1.3e8)),
    ('The Shawshank Redemption', CURTAIN, (8.85, 1.5e8)),
    ('Whiplash', CURTAIN, (8.85, 2.5e6)),
]
for title, c, (lx_, ly_) in callouts:
    f = film(title)
    ax2.scatter(f['vote_average'], f['revenue_adj'], s=90, color=c, edgecolor=CREAM, linewidth=2, zorder=4)
    ax2.annotate(f'{title}\n{f["vote_average"]:.1f} rating · {money(f["revenue_adj"])}',
                 xy=(f['vote_average'], f['revenue_adj']), xytext=(lx_, ly_), ha='left', va='center',
                 fontsize=10.5, color=CHARCOAL, linespacing=1.3,
                 arrowprops=dict(arrowstyle='-', color=MUTED, lw=1, shrinkA=4, shrinkB=6))
ax2.text(2.05, 10 ** (slope * 2.05 + intercept) * 2.2, 'average trend', fontsize=9.5, color=INK2,
         va='bottom', ha='left')

# ---- takeaway panel
rect(X0, 18.5, X1 - X0, 1.0, STONE, radius=0.12)
page.add_patch(Rectangle((X0, 18.5), 0.09, 1.0, facecolor=CURTAIN, edgecolor='none'))
text(X0 + 0.35, 19.0, 'THE\nTAKEAWAY', 19, display=True, color=CURTAIN, va='center', linespacing=0.95,
     max_width=1.25)
text(X0 + 1.75, 19.0,
     'Acclaim and profit reward different kinds of films. The most dependable money comes from broad, '
     'family-friendly spectacle (animation, adventure, fantasy, action), while the films audiences rate '
     'highest are often modest earners. Animation is the one genre near the top of both lists.',
     11.5, width=100, color=CHARCOAL, linespacing=1.4, va='center')

# ---- film-strip credits footer
rect(0, 19.8, W, H - 19.8, CHARCOAL)
for y in [19.9, H - 0.18]:                                   # sprocket holes
    for x in np.arange(0.25, W, 0.34):
        rect(x, y, 0.17, 0.08, CREAM, radius=0.025, alpha=0.85)
text(W / 2, 20.13, FOOTER, 9.5, width=FOOTER_WIDTH, color=STONE, linespacing=1.45, ha='center')

fig.savefig('infographic.png', dpi=200, facecolor=CREAM)
fig.savefig('infographic.pdf', facecolor=CREAM)
print('saved infographic.png and infographic.pdf | fonts:', DISPLAY, '/', BODY, '| r =', round(r, 3))