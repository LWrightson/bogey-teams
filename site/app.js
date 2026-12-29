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

function currentRow(row) {
  return el('li', {},
    el('div', {},
      el('div', {}, teamLink(row[0]), ' can’t beat ', teamLink(row[1])),
      el('div', { className: 'lastwin', textContent: lastWinText(row) }),
      el('div', { className: 'quiet', textContent: `${row[4]} drawn, ${row[5]} lost` })),
    el('div', { className: 'run' },
      el('b', { textContent: row[2] }), 'matches', el('br'), span(anchor(row), today())));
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
  if (!rows.length) return el('p', { textContent: empty });
  return el('ol', {}, ...rows.map(render));
}

function tableView(s) {
  const rows = runs(s, 'current')
    .filter(r => r[2] >= s.minimum && inLeague(r[0], s.league) && (!s.rivals || isRival(r[0], r[1])))
    .sort(compare(s.sort));
  const more = rows.length > shown
    ? el('button', { type: 'button', textContent: 'Show more', onclick: () => { shown += PAGE; render(); } })
    : null;
  return [el('p', { className: 'quiet', textContent: `${rows.length} bogey pairings` }),
    list(rows.slice(0, shown), currentRow, 'Nothing matches these filters.'), more];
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
  const stretch = (opponent, length, detail) => el('li', {},
    el('div', {}, el('div', {}, teamLink(opponent)), el('div', { className: 'quiet', textContent: detail })),
    el('div', { className: 'run' }, el('b', { textContent: length }), 'matches'));
  const where = division(team)
    ? D.divisions[division(team)].join(' · ')
    : `${country(team)} · not in a division covered here now`;
  return [
    el('h2', { textContent: name(team) }), el('p', { className: 'quiet', textContent: where }),
    el('h2', { textContent: 'Current bogey teams' }), list(bogeys, currentRow, 'None with these filters.'),
    el('h2', { textContent: 'Past bogey teams' }),
    list(past, r => stretch(r[1], r[2], `${date(r[3])} until a win on ${date(r[4])}`), 'None with these filters.'),
    el('h2', { textContent: 'Longest waits for a win' }),
    list(gaps, g => stretch(g[0], g[1], g[3]
      ? `${date(g[2])} to ${date(g[3])}, ${span(g[2], g[3])}`
      : `Since ${date(g[2])}, still running`), 'No run of 3 or more.'),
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
    className: 'lastwin', textContent: `${name(a)}: no win in ${r[2]}${where} against ${name(b)}. ${lastWinText(r)}.`,
  }));
  const card = f => {
    const found = notes(f);
    return el('li', {}, el('div', {},
      el('div', { className: 'quiet', textContent: `${date(f[0])} ${f[1]} · ${D.divisions[f[2]].join(' ')}` }),
      el('div', {}, teamLink(f[3]), ' v ', teamLink(f[4])),
      ...(found.length ? found : [el('div', { className: 'quiet', textContent: 'No bogey run.' })])));
  };
  return [el('p', { className: 'quiet', textContent: 'The next few days only.' }),
    list(fixtures, card, 'No upcoming fixtures in the last update. Run the update again to get the next few days.')];
}

function route() {
  const hash = location.hash.slice(1);
  if (hash === 'coming') return { tab: 'coming' };
  if (hash.startsWith('team=')) {
    const wanted = decodeURIComponent(hash.slice(5));
    const team = D.teams.findIndex(t => t[0] === wanted);
    if (team >= 0) return { tab: 'team', team };
  }
  return { tab: 'table' };
}

function render() {
  const { tab, team } = route();
  const s = settings();
  $('team').value = tab === 'team' ? name(team) : '';
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', a.dataset.tab === tab));
  // Hide the filters that do nothing on this tab.
  for (const [id, tabs] of [['team', ['table', 'team']], ['league', ['table', 'coming']], ['venue', ['table', 'team']],
    ['sort', ['table', 'team']], ['rivals', ['table', 'team']]]) {
    $(id).parentElement.hidden = !tabs.includes(tab);
  }
  const view = tab === 'coming' ? comingView(s) : tab === 'team' ? teamView(team, s) : tableView(s);
  $('cupnote').hidden = !s.cups;
  $('content').replaceChildren(...view.filter(Boolean));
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
  $('filters').addEventListener('change', event => {
    shown = PAGE;
    if (event.target.id === 'team') {
      location.hash = event.target.value ? 'team=' + encodeURIComponent(event.target.value) : '';
    }
    render();
  });
  window.addEventListener('hashchange', () => { shown = PAGE; render(); window.scrollTo(0, 0); });
  render();
}

if (D) start();
else $('content').textContent = 'No data yet. Run: python3 build.py --download';
