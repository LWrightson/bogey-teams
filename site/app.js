'use strict';
const PAGE = 50;
let shown = PAGE;

const $ = id => document.getElementById(id);

// data.js holds plain arrays to stay small. From here on they are objects with named fields.
function unpack(data) {
  const current = ([team, opponent, length, since, draws, losses, win]) => ({
    team, opponent, length, since, draws, losses,
    lastWin: win && { date: win[0], score: `${win[1]}\u2060–\u2060${win[2]}` },
  });
  const past = ([team, opponent, length, since, wonOn]) => ({ team, opponent, length, since, wonOn });
  const views = packed => Object.fromEntries(Object.entries(packed).map(([venue, runs]) =>
    [venue, { current: runs.current.map(current), past: runs.past.map(past) }]));
  return {
    ...data,
    divisions: new Map(Object.entries(data.divisions).map(([code, [country, league]]) => [code, { country, league }])),
    teams: data.teams.map(([name, division, country]) => ({ name, division, country })),
    fixtures: data.fixtures.map(([date, time, division, home, away]) => ({ date, time, division, home, away })),
    views: views(data.views),
    cupViews: views(data.cupViews),
  };
}
const D = window.DATA && unpack(window.DATA);

// Teams are referred to by their place in D.teams.
const name = i => D.teams[i].name;
const division = i => D.teams[i].division;
const country = i => D.teams[i].country;

function el(tag, attrs = {}, ...children) {
  const node = Object.assign(document.createElement(tag), attrs);
  node.append(...children.filter(c => c !== null && c !== undefined));
  return node;
}

const DATE = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
const date = iso => DATE.format(new Date(iso + 'T12:00:00Z'));

const today = () => {
  const now = new Date();
  return new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
};

// Whole calendar months between two dates, so 1 Mar to 1 Mar is a year.
function span(from, to) {
  const [y1, m1, d1] = from.split('-').map(Number);
  const [y2, m2, d2] = to.split('-').map(Number);
  const months = 12 * (y2 - y1) + m2 - m1 - (d2 < d1 ? 1 : 0);
  const years = Math.floor(months / 12);
  if (!years) return `${months} mo`;
  return months % 12 ? `${years} yr ${months % 12} mo` : `${years} yr`;
}

const teamLink = i => el('a', { href: '#team=' + encodeURIComponent(name(i)), textContent: name(i) });

// Time winless is counted from the last win, or from the first meeting if there is none.
const anchor = run => run.lastWin ? run.lastWin.date : run.since;
const waited = run => span(anchor(run), today());
const record = run => `${run.losses} lost, ${run.draws} drawn`;

const lastWinText = run => run.lastWin
  ? `Last win ${date(run.lastWin.date)} (${run.lastWin.score})`
  : `No win on record (first met ${date(run.since)})`;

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
const place = i => division(i) ? D.divisions.get(division(i)).league : country(i);
const club = (i, before) => el('div', { className: 'club' }, badge(i),
  el('div', {}, before ? el('span', { className: 'sr', textContent: before }) : null, teamLink(i),
    el('div', { className: 'quiet', textContent: place(i) })));

// One mark per match: losses first, then draws (the data has the totals, not the order).
function marks(run, longest) {
  const node = el('div', { className: 'run', ariaHidden: 'true', title: record(run) });
  node.style.setProperty('--of', longest);
  for (let n = 0; n < run.length; n++) node.append(el('i', { className: n < run.losses ? '' : 'd' }));
  return node;
}
const legend = () => el('div', { className: 'legend quiet' },
  el('span', { textContent: 'Lost' }), el('span', { textContent: 'Drawn' }));

// On a team's own page (solo) its name is left out of every row.
const currentRow = (longest, solo) => run => el('li', { className: solo ? 'row solo' : 'row' },
  solo ? null : club(run.team), club(run.opponent, solo ? '' : 'can’t beat '),
  el('div', { className: 'win' },
    el('div', { className: 'lastwin', textContent: run.lastWin ? date(run.lastWin.date) : 'Never' }),
    el('div', { className: 'quiet', textContent: run.lastWin
      ? `Last win, ${run.lastWin.score}` : `First met ${date(run.since)}` })),
  el('div', { className: 'record' }, marks(run, longest), el('div', { className: 'quiet', textContent: record(run) })),
  el('div', { className: 'total' }, el('b', { textContent: run.length }), ' matches',
    el('div', { className: 'quiet', textContent: waited(run) })));

const longestOf = runs => runs.reduce((most, run) => Math.max(most, run.length), 1);

function runList(runs, empty, { limit = runs.length, solo = false } = {}) {
  const heads = [...(solo ? [] : ['Team']), 'Can’t beat', 'Last win', 'The run', 'Winless'];
  return el('div', {},
    runs.length ? el('div', { className: solo ? 'heads solo' : 'heads', ariaHidden: 'true' },
      ...heads.map(textContent => el('span', { textContent }))) : null,
    list(runs.slice(0, limit), currentRow(longestOf(runs), solo), empty));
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

function lead(run, sort) {
  return el('section', { className: 'panel lead' },
    el('div', {},
      el('h2', { className: 'quiet', textContent: sort === 'time' ? 'Longest current wait' : 'Longest current run' }),
      el('div', { className: 'faces' }, badge(run.team, true), badge(run.opponent, true)),
      el('p', { className: 'pair' }, teamLink(run.team), ' can’t beat ', teamLink(run.opponent))),
    el('div', { className: 'figure' }, el('b', { textContent: run.length }),
      el('div', {}, marks(run, run.length),
        el('div', { textContent: `matches without a win: ${record(run)}` }),
        el('div', { className: 'quiet', textContent: `${lastWinText(run)}, ${waited(run)} ago` }))));
}

function compare(sort) {
  const byLength = (a, b) => b.length - a.length;
  const byWait = (a, b) => anchor(a).localeCompare(anchor(b));
  const byName = (a, b) => name(a.team).localeCompare(name(b.team)) || name(a.opponent).localeCompare(name(b.opponent));
  const [first, second] = sort === 'time' ? [byWait, byLength] : [byLength, byWait];
  return (a, b) => first(a, b) || second(a, b) || byName(a, b);
}

const settings = () => ({
  league: $('league').value, venue: $('venue').value, minimum: +$('minimum').value,
  sort: $('sort').value, rivals: $('rivals').checked, cups: $('cups').checked,
});

// Runs for the chosen venue. With cups on, England's come from league and cup matches together.
function runs(s, kind, venue = s.venue) {
  const league = D.views[venue][kind];
  return s.cups
    ? league.filter(run => country(run.team) !== 'England').concat(D.cupViews[venue][kind])
    : league;
}

// The league filter is '', a country ('c:France') or a division code.
const inLeague = (team, league) => !league ||
  (league.startsWith('c:') ? country(team) === league.slice(2) : division(team) === league);
const isRival = run => division(run.team) !== null && division(run.team) === division(run.opponent);

function list(rows, render, empty) {
  if (!rows.length) return el('p', { className: 'quiet', textContent: empty });
  return el('ol', { className: 'rows' }, ...rows.map(render));
}

function tableView(s) {
  const found = runs(s, 'current')
    .filter(run => run.length >= s.minimum && inLeague(run.team, s.league) && (!s.rivals || isRival(run)))
    .sort(compare(s.sort));
  const more = found.length > shown
    ? el('button', { type: 'button', textContent: 'Show more', onclick: () => { shown += PAGE; render(); } })
    : null;
  const all = panel('Every bogey pairing', legend(),
    runList(found, 'Nothing matches these filters.', { limit: shown }), more);
  if (!found.length) return [all];
  const clubs = D.teams.filter((_, i) => inLeague(i, s.league)).length;
  return [el('div', { className: 'overview' }, lead(found[0], s.sort),
    el('div', { className: 'stats' },
      stat('Teams with a bogey', new Set(found.map(run => run.team)).size, clubs, 'teams'),
      stat('Never won', found.filter(run => !run.lastWin).length, found.length, 'pairings'),
      stat('Same division now', found.filter(isRival).length, found.length, 'pairings'))),
    all];
}

// A bar on a line from the first season to now. A run with no end is still going.
function timeline(from, to) {
  const first = Date.parse(`${D.firstSeason}-07-01`);
  const share = iso => 100 * (Date.parse(iso) - first) / (Date.parse(today()) - first);
  const bar = el('i', { className: to ? '' : 'on' });
  bar.style.left = `min(${share(from)}%, 100% - .5rem)`;
  bar.style.width = `${share(to || today()) - share(from)}%`;
  return el('div', { className: 'when', ariaHidden: 'true' }, bar);
}

const stretch = (run, detail, bar = null) => el('li', { className: 'row wait' },
  el('div', { className: 'club' }, badge(run.opponent),
    el('div', {}, teamLink(run.opponent), el('div', { className: 'quiet', textContent: detail }))),
  el('div', { className: 'total' }, el('b', { textContent: run.length }), ' matches'), bar);

function teamView(team, s) {
  const wanted = run => run.team === team && (!s.rivals || isRival(run));
  const longEnough = run => run.length >= s.minimum;
  const current = runs(s, 'current').filter(wanted);
  const past = runs(s, 'past').filter(wanted);
  const bogeys = current.filter(longEnough).sort(compare(s.sort));
  const pastBogeys = past.filter(longEnough).sort((a, b) => b.wonOn.localeCompare(a.wonOn));
  // Every stretch, ended or not. Only an ended one has wonOn.
  const waits = [...past, ...current]
    .sort((a, b) => b.length - a.length || a.since.localeCompare(b.since))
    .slice(0, 10);
  const wait = run => stretch(run, run.wonOn
    ? `${date(run.since)} to ${date(run.wonOn)}, ${span(run.since, run.wonOn)}`
    : `Since ${date(run.since)}, still running`, timeline(run.since, run.wonOn));
  return [
    panel('Current bogey teams', legend(), runList(bogeys, 'None with these filters.', { solo: true })),
    el('div', { className: 'split' },
      panel('Longest waits for a win', null,
        list(waits, wait, `No run of ${D.shortestRun} or more.`),
        waits.length ? el('div', { className: 'years quiet', ariaHidden: 'true' },
          el('span', { textContent: D.firstSeason }), el('span', { textContent: 'Now' })) : null),
      panel('Past bogey teams', null,
        list(pastBogeys, run => stretch(run, `${date(run.since)} until a win on ${date(run.wonOn)}`),
          'None with these filters.'))),
  ];
}

function comingView(s) {
  const fixtures = D.fixtures.filter(f => f.date >= today() && (!s.league || f.division === s.league ||
    s.league === 'c:' + D.divisions.get(f.division).country));
  const current = Object.fromEntries(['all', 'home', 'away'].map(venue => [venue,
    new Map(runs(s, 'current', venue).filter(run => run.length >= s.minimum)
      .map(run => [`${run.team} ${run.opponent}`, run]))]));
  // What each side can't do: win in this pairing at all, or at the venue it is about to play at.
  const notes = ({ home, away }) => [
    ['all', home, away, ''], ['home', home, away, ' at home'],
    ['all', away, home, ''], ['away', away, home, ' away'],
  ].flatMap(([venue, team, opponent, where]) => {
    const run = current[venue].get(`${team} ${opponent}`);
    return run ? [el('div', { className: 'note',
      textContent: `${name(team)}: no win in ${run.length}${where} against ${name(opponent)}. ${lastWinText(run)}.` })] : [];
  });
  const bogeys = fixtures.map(fixture => ({ fixture, found: notes(fixture) })).filter(({ found }) => found.length);
  const card = ({ fixture, found }) => {
    const { country, league } = D.divisions.get(fixture.division);
    return el('li', { className: 'row fixture' },
      el('div', { className: 'quiet', textContent: `${date(fixture.date)} ${fixture.time} · ${country} ${league}` }),
      ...[fixture.home, fixture.away].map((team, n) => el('div', { className: 'club' }, badge(team),
        el('div', {}, n ? el('span', { className: 'sr', textContent: 'v ' }) : null, teamLink(team)))),
      ...found);
  };
  const cards = list(bogeys, card, fixtures.length
    ? 'No team meets a bogey team in the next few days with these filters.'
    : 'No upcoming fixtures in the last update. Run the update again to get the next few days.');
  if (bogeys.length) cards.className = 'fixtures';
  const count = `${bogeys.length} of ${fixtures.length} fixtures, home team first`;
  return [panel('Next few days', bogeys.length ? el('span', { className: 'quiet', textContent: count }) : null, cards)];
}

// The site's sections, in menu order. To add one: write a view that takes the settings and returns
// nodes, then list it here with its address (#id), heading, intro and the filters it uses.
const FILTERS = ['team', 'league', 'venue', 'minimum', 'sort', 'rivals', 'cups'];
const TEAM_FILTERS = FILTERS.filter(id => id !== 'league');
const SECTIONS = [
  { id: '', label: 'Bogey teams', title: 'Who can’t your team beat?',
    intro: 'England’s top four tiers, Germany’s top two and the top divisions of Scotland, France, the Netherlands, Italy and Spain. League matches only unless you include England’s cups, since 1993 (Scotland since 1994).',
    filters: FILTERS, view: tableView },
  { id: 'coming', label: 'Coming up', title: 'Who meets their bogey team next?',
    intro: 'Fixtures in the next few days where a team faces a side it can’t beat, overall or at that venue.',
    filters: ['league', 'minimum', 'cups'], view: comingView },
];

// A team page belongs to the first section.
function route() {
  const hash = location.hash.slice(1);
  if (hash.startsWith('team=')) {
    let wanted = '';
    try { wanted = decodeURIComponent(hash.slice(5)); } catch { /* a broken link shows the main table */ }
    const team = D.teams.findIndex(t => t.name === wanted);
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
  $('intro').textContent = onTeam ? `${country(team)} · ${division(team)
    ? D.divisions.get(division(team)).league : 'not in a division covered here now'}` : section.intro;
  // Hide the filters that do nothing here.
  const used = onTeam ? TEAM_FILTERS : section.filters;
  for (const id of FILTERS) $(id).closest('label').hidden = !used.includes(id);
  $('cupnote').hidden = !(s.cups && used.includes('cups'));
  $('content').replaceChildren(...(onTeam ? teamView(team, s) : section.view(s)));
}

function start() {
  $('updated').textContent = `Updated ${date(D.built)}. Results up to ${date(D.resultsTo)}.`;
  document.querySelectorAll('.until').forEach(node => { node.textContent = D.cupsUntil; });
  const option = (value, textContent) => el('option', { value, textContent });
  const group = (label, options) => el('optgroup', { label }, ...options);
  const divisions = [...D.divisions];
  const countries = [...new Set(divisions.map(([, d]) => d.country))];
  $('team').append(...countries.map(c => group(c, D.teams.filter(t => t.country === c)
    .map(t => t.name).sort((a, b) => a.localeCompare(b)).map(n => option(n, n)))));
  $('league').append(...countries.map(c => group(c, [option('c:' + c, `${c}: all clubs`),
    ...divisions.filter(([, d]) => d.country === c).map(([code, d]) => option(code, `${d.league} now`))])));
  for (let n = D.shortestRun; n <= 30; n++) $('minimum').append(option(n, `${n} matches`));
  $('minimum').value = 6;
  $('team').addEventListener('change', event => {
    location.hash = event.target.value ? 'team=' + encodeURIComponent(event.target.value) : '';
  });
  $('filters').addEventListener('change', () => { shown = PAGE; render(); });
  window.addEventListener('hashchange', () => { shown = PAGE; render(); window.scrollTo(0, 0); });
  render();
}

if (D) start();
else $('content').textContent = 'No data yet. Run: python3 build.py --download';
