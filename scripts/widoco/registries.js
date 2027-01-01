(() => {
  'use strict';
  const root = document.getElementById('registry-dashboard');
  if (!root) return;
  const get = id => document.getElementById('registry-' + id);
  const search = get('search'), status = get('status'), category = get('category');
  const tbody = root.querySelector('tbody');
  const rows = Array.from(tbody.rows);
  const headers = Array.from(root.querySelectorAll('th'));
  const collator = new Intl.Collator('en', {numeric: true, sensitivity: 'base'});
  let column = -1, direction = 1;
  function update() {
    const query = search.value.trim().toLocaleLowerCase();
    const ordered = [...rows];
    if (column >= 0) ordered.sort((a,b) => {
      const x = a.cells[column].dataset.sort, y = b.cells[column].dataset.sort;
      if (!x || !y) return x ? -1 : y ? 1 : 0;
      return direction * collator.compare(x,y);
    });
    const counts = {registered: 0, indexed: 0, pending: 0};
    let visible = 0;
    for (const row of ordered) {
      row.hidden = !((row.textContent + " " + row.dataset.category).toLocaleLowerCase().includes(query) &&
        (!status.value || row.dataset.status === status.value) &&
        (!category.value || row.dataset.category === category.value));
      if (!row.hidden) { visible++; counts[row.dataset.status] = (counts[row.dataset.status] || 0) + 1; }
      tbody.appendChild(row);
    }
    get('count').textContent = `${visible} of ${rows.length} records · ` + Object.entries(counts).map(([k,v]) => `${k}: ${v}`).join(' · ');
    get('empty').hidden = visible !== 0;
    headers.forEach((h,i) => {
      h.removeAttribute('aria-sort');
      if (i === column) h.setAttribute('aria-sort', direction === 1 ? 'ascending' : 'descending');
    });
  }
  headers.slice(0,-1).forEach((header,i) => {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'registry-sort';
    button.textContent = header.textContent;
    header.replaceChildren(button);
    button.addEventListener('click', () => {
      direction = column === i ? -direction : 1; column = i; update();
    });
  });
  search.addEventListener('input', update);
  status.addEventListener('change', update);
  category.addEventListener('change', update);
  get('reset').addEventListener('click', () => {
    search.value = status.value = category.value = ''; column = -1; direction = 1; update();
  });
  get('controls').hidden = false;
  update();
})();
