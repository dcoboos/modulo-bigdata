/* Instantánea consultada el 21/11/2026. Sin dependencias ni peticiones de red. */
const riders = {
  bez: [72, 'Marco Bezzecchi', 'Aprilia Racing', '🇮🇹'],
  marc: [93, 'Marc Márquez', 'Ducati Lenovo Team', '🇪🇸'],
  raul: [25, 'Raúl Fernández', 'SuperFile Trackhouse MotoGP Team', '🇪🇸'],
  ogura: [79, 'Ai Ogura', 'SuperFile Trackhouse MotoGP Team', '🇯🇵'],
  bast: [23, 'Enea Bastianini', 'Red Bull KTM Tech3', '🇮🇹'],
  acosta: [37, 'Pedro Acosta', 'Red Bull KTM Factory Racing', '🇪🇸'],
  martin: [89, 'Jorge Martín', 'Aprilia Racing', '🇪🇸'],
  diggia: [49, 'Fabio Di Giannantonio', 'Pertamina Enduro VR46 Racing Team', '🇮🇹'],
  zarco: [5, 'Johann Zarco', 'Castrol Honda LCR', '🇫🇷'],
  iker: [27, 'Iker Lecuona', 'BK8 Gresini Racing MotoGP', '🇪🇸'],
  franco: [21, 'Franco Morbidelli', 'Pertamina Enduro VR46 Racing Team', '🇮🇹'],
  fermin: [54, 'Fermín Aldeguer', 'BK8 Gresini Racing MotoGP', '🇪🇸'],
  maverick: [12, 'Maverick Viñales', 'Red Bull KTM Tech3', '🇪🇸'],
  dixon: [96, 'Jake Dixon', 'Honda HRC Castrol', '🇬🇧'],
  binder: [33, 'Brad Binder', 'Red Bull KTM Factory Racing', '🇿🇦'],
  moreira: [11, 'Diogo Moreira', 'Pro Honda LCR', '🇧🇷'],
  marini: [10, 'Luca Marini', 'Honda HRC Castrol', '🇮🇹'],
  bagnaia: [63, 'Francesco Bagnaia', 'Ducati Lenovo Team', '🇮🇹'],
  alex: [73, 'Álex Márquez', 'BK8 Gresini Racing MotoGP', '🇪🇸']
};
const races = [
  { id: 'qatar', name: 'Gran Premio de Qatar', short: 'Qatar', flag: '🇶🇦', circuit: 'Lusail International Circuit', round: 20, date: '2026-11-08', sprintDate: '2026-11-07', source: 'https://raceresultsapp.com/motogp-results', coverage: 'Clasificación publicada por la fuente',
    race: [['bez','41:29.173',25],['marc','+3.083',20],['raul','+3.614',16],['ogura','+4.885',13],['bast','+6.948',11],['acosta','+7.413',10],['martin','+14.023',9],['diggia','+15.517',8],['zarco','+16.257',7],['iker','+17.958',6],['franco','+20.275',5],['fermin','+20.576',4],['maverick','+21.095',3],['dixon','+28.734',2],['binder','DNF',0],['moreira','DNF',0]],
    sprint: [['marc','18:46.450',12],['diggia','+0.862',9],['martin','+1.519',7],['raul','+2.700',6],['zarco','+3.720',5],['acosta','+4.664',4],['ogura','+4.858',3],['bast','+5.582',2],['iker','+8.082',1],['moreira','+9.220',0],['fermin','+9.429',0],['binder','+9.483',0],['marini','+12.727',0],['franco','+12.874',0],['maverick','+13.483',0],['dixon','+19.373',0],['bez','DNF',0],['bagnaia','DNS',0]] },
  { id: 'malaysia', name: 'Gran Premio de Malasia', short: 'Malasia', flag: '🇲🇾', circuit: 'Sepang International Circuit', round: 19, date: '2026-11-01', sprintDate: '2026-10-31', source: 'https://motoracelab.com/en/events/2026-mal/', coverage: 'Podio · 3 primeros clasificados',
    race: [['marc','—',25],['acosta','+4.172',20],['alex','+5.955',16]],
    sprint: [['acosta','—',12],['marc','+0.578',9],['bez','—',7]] }
];
let selectedRace = races[0];
let session = 'race';
const $ = (selector) => document.querySelector(selector);
const dateLabel = (date) => new Intl.DateTimeFormat('es-ES', {day:'numeric',month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(date + 'T12:00:00Z'));
const normalize = (value) => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

function renderRows() {
  const query = normalize($('#search').value.trim());
  const rows = selectedRace[session].map(([id,time,points],index) => ({rider:riders[id],time,points,position:/DNF|DNS/.test(time) ? '—' : index+1}));
  const filtered = rows.filter(({rider}) => normalize(rider.join(' ')).includes(query));
  $('#result-rows').innerHTML = filtered.map(({rider:[number,name,team,flag],time,points,position}) => `<tr><td class="${position <= 3 ? 'top-position' : ''}">${position === '—' ? position : String(position).padStart(2,'0')}</td><td class="pilot"><span class="bib">${number}</span>${flag} ${name}</td><td class="team">${team}</td><td>${time}</td><td>${points}</td></tr>`).join('');
  $('#empty').hidden = filtered.length > 0;
  $('#coverage').textContent = `${selectedRace.coverage} · ${filtered.length} de ${rows.length} pilotos mostrados`;
}

function render() {
  $('#race-title').textContent = selectedRace.name;
  $('#race-meta').textContent = `${selectedRace.circuit} · Ronda ${selectedRace.round} · MotoGP`;
  $('#session-date').textContent = dateLabel(session === 'race' ? selectedRace.date : selectedRace.sprintDate);
  $('#race-select').value = selectedRace.id;
  $('#source-link').href = selectedRace.source;
  document.querySelectorAll('[data-session]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.session === session)));
  document.querySelectorAll('.race-card').forEach(button => {button.classList.toggle('selected',button.dataset.race === selectedRace.id);button.setAttribute('aria-pressed',String(button.dataset.race === selectedRace.id));});
  $('#podium').innerHTML = selectedRace[session].slice(0,3).map(([id,time,points],index) => {
    const [number,name,team,flag] = riders[id];
    return `<article class="podium-card"><span class="podium-place">${['GANADOR','SEGUNDO PUESTO','TERCER PUESTO'][index]}</span><span class="podium-number" aria-hidden="true">${number}</span><h3 class="rider-name">${flag} ${name}</h3><div class="rider-team">${team}</div><div class="podium-detail"><span>${time === '—' ? 'Tiempo no incluido' : time}</span><strong>+${points} PTS</strong></div></article>`;
  }).join('');
  renderRows();
}

$('#race-cards').innerHTML = races.map((race,index) => `<button class="race-card" type="button" data-race="${race.id}" aria-pressed="${index===0}"><div class="card-top"><span>RONDA ${race.round} · ${dateLabel(race.date)}</span><span class="badge">${index===0 ? 'MÁS RECIENTE' : 'FINALIZADA'}</span></div><h3>${race.flag} ${race.short}</h3><p>${race.circuit}</p><div class="card-bottom"><span>Ganador de la carrera</span><strong>${riders[race.race[0][0]][1]}</strong></div></button>`).join('');
$('#race-select').innerHTML = races.map(race => `<option value="${race.id}">${race.short} 2026</option>`).join('');
function selectRace(id) { selectedRace = races.find(race => race.id === id); $('#search').value = ''; render(); }
$('#race-select').addEventListener('change',event => selectRace(event.target.value));
$('#race-cards').addEventListener('click', event => {const card = event.target.closest('[data-race]');if(card) selectRace(card.dataset.race);});
document.querySelectorAll('[data-session]').forEach(button => button.addEventListener('click',()=>{session=button.dataset.session;$('#search').value='';render();}));
$('#search').addEventListener('input',renderRows);
render();
