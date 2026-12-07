// Renders one card per tower from window.FLEET (see fleet-data.js).

function towerCard(tower) {
  const card = document.createElement("article");
  card.className = "tower";
  card.innerHTML = `
    <h2>${tower.id}</h2>
    <p class="site">${tower.site}</p>
    <p class="battery">battery ${tower.battery ?? "?"}%</p>
    <p class="camera">camera ${tower.camera}</p>`;
  return card;
}

function render(fleet) {
  const main = document.getElementById("towers");
  main.replaceChildren(...fleet.map(towerCard));
  document.getElementById("tower-count").textContent = fleet.length;
}

render(window.FLEET);
