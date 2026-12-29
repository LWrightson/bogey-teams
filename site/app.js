'use strict';
const D = window.DATA;
const PAGE = 50;
let shown = PAGE;

const $ = id => document.getElementById(id);
const name = i => D.teams[i][0];
const division = i => D.teams[i][1];
const country = i => D.teams[i][2];
const COUNTRIES = [...new Set(Object.values(D ? D.divisions : {}).map(d => d[0]))];

function el(tag, attrs = {}, ...children) {
  const node = Object.assign(document.createElement(tag), attrs);
  node.append(...children.filter(c => c !== null && c !== undefined));
  return node;
}

const date = iso => new Date(iso + 'T12:00:00Z').toLocaleDateString('en-GB',
  { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });

const today = () => {
  const now = new Date();
  return new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
};

function span(from, to) {
  const months = Math.floor((Date.parse(to) - Date.parse(from)) / (86400000 * 30.4375));
  const years = Math.floor(months / 12);
  if (!years) return `${months} mo`;
  return months % 12 ? `${years} yr ${months % 12} mo` : `${years} yr`;
}

const teamLink = i => el('a', { href: '#team=' + encodeURIComponent(name(i)), textContent: name(i) });

// A current run: [team, opponent, length, since, draws, losses, lastWin|null]
const anchor = row => row[6] ? row[6][0] : row[3];

function lastWinText(row) {
  return row[6]
    ? `Last win ${date(row[6][0])} (${row[6][1]}\u2060–\u2060${row[6][2]})`
    : `No win on record (first met ${date(row[3])})`;
}

const COLOURS = new Map(Object.values(CLUB_COLOURS).flatMap(groups => Object.entries(groups)
  .flatMap(([pair, clubs]) => clubs.split('|').map(club => [club, pair.split('/').map(c => PAINT[c])]))));
// Black or white, whichever reads better on the colour.
function ink(hex) {
  const [r, g, b] = [1, 3, 5].map(at => (parseInt(hex.slice(at, at + 2), 16) / 255) ** 2.2);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.18 ? '#0b0d0c' : '#ffffff';
}
function badge(i, big) {
  const node = el('span', { className: big ? 'badge big' : 'badge', ariaHidden: 'true', textContent: initials(name(i)) });
  const [fill, ring] = COLOURS.get(name(i)) || [];
  if (fill) Object.assign(node.style, { background: fill, borderColor: ring, color: ink(fill) });
  return node;
}
const initials = text => {
  const words = text.replace(/[^\p{L}\p{N} ]/gu, '').split(' ').filter(Boolean);
  return (words.length > 1 ? words.slice(0, 3).map(w => w[0]).join('') : text.slice(0, 2)).toUpperCase();
};
const place = i => division(i) ? D.divisions[division(i)][1] : country(i);
const club = (i, before) => el('div', { className: 'club' }, badge(i),
  el('div', {}, before ? el('span', { className: 'sr', textContent: before }) : null, teamLink(i),
    el('div', { className: 'quiet', textContent: place(i) })));

// One mark per match: losses first, then draws (the data has the totals, not the order).
function marks(row, longest) {
  const node = el('div', { className: 'run', ariaHidden: 'true', title: `${row[5]} lost, ${row[4]} drawn` });
  node.style.setProperty('--of', longest);
  for (let n = 0; n < row[2]; n++) node.append(el('i', { className: n < row[5] ? '' : 'd' }));
  return node;
}
const legend = () => el('div', { className: 'legend quiet' },
  el('span', { textContent: 'Lost' }), el('span', { textContent: 'Drawn' }));

// On a team's own page (solo) its name is left out of every row.
const currentRow = (longest, solo) => row => el('li', { className: solo ? 'row solo' : 'row' },
  solo ? null : club(row[0]), club(row[1], solo ? '' : 'can’t beat '),
  el('div', { className: 'win' }, el('div', { className: 'lastwin', textContent: row[6] ? date(row[6][0]) : 'Never' }),
    el('div', { className: 'quiet', textContent: row[6]
      ? `Last win, ${row[6][1]}\u2060–\u2060${row[6][2]}` : `First met ${date(row[3])}` })),
  el('div', { className: 'record' }, marks(row, longest),
    el('div', { className: 'quiet', textContent: `${row[5]} lost, ${row[4]} drawn` })),
  el('div', { className: 'total' }, el('b', { textContent: row[2] }), ' matches',
    el('div', { className: 'quiet', textContent: span(anchor(row), today()) })));

const longestOf = rows => rows.reduce((most, r) => Math.max(most, r[2]), 1);

function runList(rows, empty, { limit = rows.length, solo = false } = {}) {
  return el('div', {},
    rows.length ? el('div', { className: solo ? 'heads solo' : 'heads', ariaHidden: 'true' },
      ...[...(solo ? [] : ['Team']), 'Can’t beat', 'Last win', 'The run', 'Winless'].map(t => el('span', { textContent: t }))) : null,
    list(rows.slice(0, limit), currentRow(longestOf(rows), solo), empty));
}

const panel = (title, aside, ...children) => el('section', { className: 'panel' },
  el('header', {}, el('h2', { textContent: title }), aside), ...children);

// A count out of a whole, with a 40-mark gauge.
function stat(label, count, whole, unit) {
  const filled = count ? Math.max(1, Math.round(40 * count / whole)) : 0;
  return el('div', { className: 'panel stat' },
    el('span', { textContent: label }), el('b', { textContent: count.toLocaleString('en-GB') }),
    el('span', { className: 'quiet', textContent: `of ${whole.toLocaleString('en-GB')} ${unit}` }),
    el('div', { className: 'gauge', ariaHidden: 'true' },
      ...Array.from({ length: 40 }, (_, n) => el('i', { className: n < filled ? 'fill' : '' }))));
}

function lead(row, sort) {
  return el('section', { className: 'panel lead' },
    el('div', {},
      el('h2', { className: 'quiet', textContent: sort === 'time' ? 'Longest current wait' : 'Longest current run' }),
      el('div', { className: 'faces' }, badge(row[0], true), badge(row[1], true)),
      el('p', { className: 'pair' }, teamLink(row[0]), ' can’t beat ', teamLink(row[1]))),
    el('div', { className: 'figure' }, el('b', { textContent: row[2] }),
      el('div', {}, marks(row, row[2]),
        el('div', { textContent: `matches without a win: ${row[5]} lost, ${row[4]} drawn` }),
        el('div', { className: 'quiet', textContent: `${lastWinText(row)}, ${span(anchor(row), today())} ago` }))));
}

function compare(sort) {
  const byName = (a, b) => name(a[0]).localeCompare(name(b[0])) || name(a[1]).localeCompare(name(b[1]));
  return sort === 'time'
    ? (a, b) => anchor(a).localeCompare(anchor(b)) || b[2] - a[2] || byName(a, b)
    : (a, b) => b[2] - a[2] || anchor(a).localeCompare(anchor(b)) || byName(a, b);
}

const settings = () => ({
  league: $('league').value, venue: $('venue').value, minimum: +$('minimum').value,
  sort: $('sort').value, rivals: $('rivals').checked, cups: $('cups').checked,
});

// Runs for the chosen venue. With cups on, England's come from league and cup matches together.
function runs(s, kind, venue = s.venue) {
  const league = D.views[venue][kind];
  return s.cups
    ? league.filter(r => country(r[0]) !== 'England').concat(D.cupViews[venue][kind])
    : league;
}

// The league filter is '', a country ('c:France') or a division code.
const inLeague = (team, league) => !league ||
  (league.startsWith('c:') ? country(team) === league.slice(2) : division(team) === league);
const isRival = (a, b) => division(a) !== null && division(a) === division(b);

function list(rows, render, empty) {
  if (!rows.length) return el('p', { className: 'quiet', textContent: empty });
  return el('ol', { className: 'rows' }, ...rows.map(render));
}

function tableView(s) {
  const rows = runs(s, 'current')
    .filter(r => r[2] >= s.minimum && inLeague(r[0], s.league) && (!s.rivals || isRival(r[0], r[1])))
    .sort(compare(s.sort));
  const more = rows.length > shown
    ? el('button', { type: 'button', textContent: 'Show more', onclick: () => { shown += PAGE; render(); } })
    : null;
  const all = [panel('Every bogey pairing', legend(), runList(rows, 'Nothing matches these filters.', { limit: shown }), more)];
  if (!rows.length) return all;
  const clubs = D.teams.filter((_, i) => inLeague(i, s.league)).length;
  return [el('div', { className: 'overview' }, lead(rows[0], s.sort),
    el('div', { className: 'stats' },
      stat('Teams with a bogey', new Set(rows.map(r => r[0])).size, clubs, 'teams'),
      stat('Never won', rows.filter(r => !r[6]).length, rows.length, 'pairings'),
      stat('Same division now', rows.filter(r => isRival(r[0], r[1])).length, rows.length, 'pairings'))),
    ...all];
}

function teamView(team, s) {
  const allPast = runs(s, 'past');
  const wanted = r => r[0] === team && (!s.rivals || isRival(r[0], r[1]));
  const current = runs(s, 'current').filter(wanted);
  const bogeys = current.filter(r => r[2] >= s.minimum).sort(compare(s.sort));
  const past = allPast.filter(r => wanted(r) && r[2] >= s.minimum)
    .sort((a, b) => b[4].localeCompare(a[4]));
  // every stretch, ended or not: [opponent, length, from, winning date or null]
  const gaps = allPast.filter(wanted).map(r => [r[1], r[2], r[3], r[4]])
    .concat(current.map(r => [r[1], r[2], r[3], null]))
    .sort((a, b) => b[1] - a[1] || a[2].localeCompare(b[2]))
    .slice(0, 10);
  const stretch = (opponent, length, detail, bar) => el('li', { className: 'row wait' },
    el('div', { className: 'club' }, badge(opponent),
      el('div', {}, teamLink(opponent), el('div', { className: 'quiet', textContent: detail }))),
    el('div', { className: 'total' }, el('b', { textContent: length }), ' matches'), bar);
  const first = Date.parse('1993-07-01');
  const share = iso => 100 * (Date.parse(iso) - first) / (Date.parse(today()) - first);
  const when = g => {
    const bar = el('i', { className: g[3] ? '' : 'on' });
    bar.style.left = `min(${share(g[2])}%, 100% - .5rem)`;
    bar.style.width = `${share(g[3] || today()) - share(g[2])}%`;
    return el('div', { className: 'when', ariaHidden: 'true' }, bar);
  };
  return [
    panel('Current bogey teams', legend(), runList(bogeys, 'None with these filters.', { solo: true })),
    el('div', { className: 'split' },
      panel('Longest waits for a win', null,
        list(gaps, g => stretch(g[0], g[1], g[3]
          ? `${date(g[2])} to ${date(g[3])}, ${span(g[2], g[3])}`
          : `Since ${date(g[2])}, still running`, when(g)), 'No run of 3 or more.'),
        gaps.length ? el('div', { className: 'years quiet', ariaHidden: 'true' },
          el('span', { textContent: '1993' }), el('span', { textContent: 'Now' })) : null),
      panel('Past bogey teams', null,
        list(past, r => stretch(r[1], r[2], `${date(r[3])} until a win on ${date(r[4])}`, null), 'None with these filters.'))),
  ];
}

function comingView(s) {
  const fixtures = D.fixtures.filter(f => f[0] >= today() && (!s.league || f[2] === s.league ||
    s.league === 'c:' + D.divisions[f[2]][0]));
  const current = { all: runs(s, 'current', 'all'), home: runs(s, 'current', 'home'), away: runs(s, 'current', 'away') };
  const run = (venue, a, b) => current[venue].find(r => r[0] === a && r[1] === b && r[2] >= s.minimum);
  const notes = ([, , , home, away]) => [
    [run('all', home, away), home, away, ''], [run('home', home, away), home, away, ' at home'],
    [run('all', away, home), away, home, ''], [run('away', away, home), away, home, ' away'],
  ].filter(n => n[0]).map(([r, a, b, where]) => el('div', {
    className: 'note', textContent: `${name(a)}: no win in ${r[2]}${where} against ${name(b)}. ${lastWinText(r)}.`,
  }));
  const bogeys = fixtures.map(f => [f, notes(f)]).filter(([, found]) => found.length);
  const card = ([f, found]) => el('li', { className: 'row fixture' },
      el('div', { className: 'quiet', textContent: `${date(f[0])} ${f[1]} · ${D.divisions[f[2]].join(' ')}` }),
      ...[f[3], f[4]].map((i, n) => el('div', { className: 'club' }, badge(i),
        el('div', {}, n ? el('span', { className: 'sr', textContent: 'v ' }) : null, teamLink(i)))),
      ...found);
  const cards = list(bogeys, card, fixtures.length
    ? 'No team meets a bogey team in the next few days with these filters.'
    : 'No upcoming fixtures in the last update. Run the update again to get the next few days.');
  if (bogeys.length) cards.className = 'fixtures';
  const count = `${bogeys.length} of ${fixtures.length} fixtures, home team first`;
  return [panel('Next few days', bogeys.length ? el('span', { className: 'quiet', textContent: count }) : null, cards)];
}

// The site's sections, in menu order. To add one: write a view that takes the settings and returns
// nodes, then list it here with its address (#id), heading, intro and the filters it uses.
const SECTIONS = [
  { id: '', label: 'Bogey teams', title: 'Who can’t your team beat?',
    intro: 'England’s top four tiers, Germany’s top two and the top divisions of Scotland, France, the Netherlands, Italy and Spain. League matches only unless you include England’s cups, since 1993 (Scotland since 1994).',
    filters: ['team', 'league', 'venue', 'minimum', 'sort', 'rivals', 'cups'], view: tableView },
  { id: 'coming', label: 'Coming up', title: 'Who meets their bogey team next?',
    intro: 'Fixtures in the next few days where a team faces a side it can’t beat, overall or at that venue.',
    filters: ['league', 'minimum', 'cups'], view: comingView },
];
const TEAM_FILTERS = ['team', 'venue', 'minimum', 'sort', 'rivals', 'cups'];

// A team page belongs to the first section.
function route() {
  const hash = location.hash.slice(1);
  if (hash.startsWith('team=')) {
    let wanted = '';
    try { wanted = decodeURIComponent(hash.slice(5)); } catch { /* a broken link shows the main table */ }
    const team = D.teams.findIndex(t => t[0] === wanted);
    if (team >= 0) return { section: SECTIONS[0], team };
  }
  return { section: SECTIONS.find(x => x.id === hash) || SECTIONS[0], team: null };
}

function render() {
  const { section, team } = route();
  const onTeam = team !== null;
  const s = settings();
  $('team').value = onTeam ? name(team) : '';
  $('sections').replaceChildren(...SECTIONS.map(x => {
    const link = el('a', { href: '#' + x.id, textContent: x.label, className: x === section ? 'on' : '' });
    if (x === section) link.setAttribute('aria-current', onTeam ? 'true' : 'page');
    return link;
  }));
  const title = onTeam ? name(team) : section.title;
  $('title').replaceChildren(...[onTeam ? badge(team, true) : null, el('h1', { textContent: title })].filter(Boolean));
  document.title = onTeam || section.id ? `${title} · Bogey Teams` : 'Bogey Teams';
  $('intro').textContent = !onTeam ? section.intro : division(team)
    ? D.divisions[division(team)].join(' · ')
    : `${country(team)} · not in a division covered here now`;
  // Hide the filters that do nothing here.
  const used = onTeam ? TEAM_FILTERS : section.filters;
  for (const id of ['team', 'league', 'venue', 'minimum', 'sort', 'rivals', 'cups']) $(id).closest('label').hidden = !used.includes(id);
  $('cupnote').hidden = !(s.cups && used.includes('cups'));
  $('content').replaceChildren(...(onTeam ? teamView(team, s) : section.view(s)));
}

function start() {
  $('updated').textContent = `Updated ${date(D.built)}. Results up to ${date(D.resultsTo)}.`;
  document.querySelectorAll('.until').forEach(node => { node.textContent = D.cupsUntil; });
  const option = (value, textContent) => el('option', { value, textContent });
  const group = (label, options) => el('optgroup', { label }, ...options);
  $('team').append(...COUNTRIES.map(c => group(c, D.teams.filter(t => t[2] === c)
    .map(t => t[0]).sort((a, b) => a.localeCompare(b)).map(n => option(n, n)))));
  $('league').append(...COUNTRIES.map(c => {
    const leagues = Object.entries(D.divisions).filter(([, d]) => d[0] === c);
    return group(c, [option('c:' + c, `${c}: all clubs`),
      ...leagues.map(([code, d]) => option(code, `${d[1]} now`))]);
  }));
  for (let n = 3; n <= 30; n++) $('minimum').append(el('option', { value: n, textContent: `${n} matches`, selected: n === 6 }));
  $('team').addEventListener('change', event => {
    location.hash = event.target.value ? 'team=' + encodeURIComponent(event.target.value) : '';
  });
  $('filters').addEventListener('change', () => { shown = PAGE; render(); });
  window.addEventListener('hashchange', () => { shown = PAGE; render(); window.scrollTo(0, 0); });
  render();
}

if (D) start();
else $('content').textContent = 'No data yet. Run: python3 build.py --download';
