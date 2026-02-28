const CATEGORY_LABELS = {
  comida: "Alimentation",
  alimentation: "Alimentation",
  transporte: "Transport",
  transport: "Transport",
  ocio: "Loisirs",
  loisirs: "Loisirs",
  casa: "Logement",
  logement: "Logement",
  salud: "Sante",
  sante: "Sante",
  educacion: "Education",
  education: "Education",
  viajes: "Voyages",
  voyage: "Voyages",
  voyages: "Voyages",
  seguros: "Assurances",
  assurance: "Assurances",
  assurances: "Assurances",
  salary: "Salaire",
  bonus: "Bonus",
  freelance: "Freelance",
  rental: "Location",
  allowance: "Allocation",
  other: "Autre",
  otros: "Autres",
  autres: "Autres",
  crypto: "Crypto",
  stocks: "Bourse",
  bolsa: "Bourse",
  emergency: "Fonds d'urgence",
  real_estate: "Immobilier",
  inmobiliaria: "Immobilier",
  immobilier: "Immobilier",
  cash: "Cash/Banque",
  bank: "Cash/Banque",
  banque: "Cash/Banque",
};

const EXPENSE_TYPE_LABELS = {
  shared: "Partagee",
  individual: "Individuelle",
};

const ENTRY_KIND_LABELS = {
  snapshot: "Instantane",
  transaction: "Transaction",
};

const SPLIT_METHOD_LABELS = {
  equal: "Repartition egale",
  custom_percent: "Part personnalisee (%)",
  custom_fixed: "Part personnalisee (montants)",
};

const TREEMAP_COLORS = [
  "#2f8f83",
  "#3f6fb5",
  "#d46e2f",
  "#6b7f35",
  "#8b5fa8",
  "#4f9bb3",
  "#c8537c",
  "#5977c8",
];

const CATEGORY_COLORS = {
  alimentation: "#146b5b",
  transport: "#1d7765",
  loisirs: "#27836f",
  logement: "#30917a",
  sante: "#3a9f86",
  education: "#45ac92",
  voyages: "#52b99d",
  assurances: "#63c5a8",
  salaire: "#146b5b",
  bonus: "#1d7765",
  freelance: "#27836f",
  location: "#30917a",
  allocation: "#3a9f86",
  autre: "#45ac92",
  crypto: "#1a715f",
  bourse: "#27836f",
  emergency: "#3a9f86",
  real_estate: "#146b5b",
  immobilier: "#146b5b",
  cash: "#52b99d",
  banque: "#52b99d",
};

const FALLBACK_CATEGORY_COLORS = [
  "#146b5b",
  "#1a715f",
  "#1f7a67",
  "#24836f",
  "#2b8d77",
  "#32977f",
  "#3aa288",
  "#44ad92",
];

const state = {
  month: getCurrentMonth(),
  view: "household",
  personId: null,
  tab: "dashboard",
  sorting: {
    expense_categories: { key: "name", direction: "asc" },
    expenses: { key: "expense_date", direction: "desc" },
    incomes: { key: "income_date", direction: "desc" },
    pockets: { key: "name", direction: "asc" },
    entries: { key: "entry_date", direction: "desc" },
  },
  persons: [],
  meta: null,
  dashboard: null,
  expenseCategories: [],
  expenses: [],
  incomes: [],
  pockets: [],
  entries: [],
};

const els = {
  alert: document.getElementById("alert"),
  globalMonth: document.getElementById("global-month"),
  globalView: document.getElementById("global-view"),
  globalPerson: document.getElementById("global-person"),
  personWrapper: document.getElementById("person-wrapper"),
  tabs: Array.from(document.querySelectorAll(".tab")),
  panels: {
    dashboard: document.getElementById("tab-dashboard"),
    expenses: document.getElementById("tab-expenses"),
    incomes: document.getElementById("tab-incomes"),
    wealth: document.getElementById("tab-wealth"),
  },
  dashboardCards: document.getElementById("dashboard-cards"),
  expenseBreakdownChart: document.getElementById("expense-breakdown-chart"),
  expenseTrendChart: document.getElementById("expense-trend-chart"),
  networthDistributionChart: document.getElementById("networth-distribution-chart"),
  networthTrendChart: document.getElementById("networth-trend-chart"),
  cashflowSankeyChart: document.getElementById("cashflow-sankey-chart"),

  expenseTableBody: document.getElementById("expenses-table-body"),
  expenseForm: document.getElementById("expense-form"),
  expenseCategorySelect: document.getElementById("expense-category-select"),
  expenseCancel: document.getElementById("expense-cancel"),
  expenseType: document.getElementById("expense-type"),
  expensePaidBy: document.getElementById("expense-paid-by"),
  expenseAssigned: document.getElementById("expense-assigned"),
  expenseSplitMethod: document.getElementById("expense-split-method"),
  splitInputs: document.getElementById("split-inputs"),
  assignedWrapper: document.getElementById("assigned-wrapper"),
  splitWrapper: document.getElementById("split-wrapper"),
  expenseCategoryForm: document.getElementById("expense-category-form"),
  expenseCategoryCancel: document.getElementById("expense-category-cancel"),
  expenseCategoriesTableBody: document.getElementById("expense-categories-table-body"),

  incomeTableBody: document.getElementById("incomes-table-body"),
  incomeForm: document.getElementById("income-form"),
  incomeCancel: document.getElementById("income-cancel"),
  incomeReceivedBy: document.getElementById("income-received-by"),

  pocketForm: document.getElementById("pocket-form"),
  pocketCancel: document.getElementById("pocket-cancel"),
  pocketOwnerType: document.getElementById("pocket-owner-type"),
  pocketOwnerPersonWrapper: document.getElementById("pocket-owner-person-wrapper"),
  pocketOwnerPerson: document.getElementById("pocket-owner-person"),
  pocketsTableBody: document.getElementById("pockets-table-body"),

  entryForm: document.getElementById("entry-form"),
  entryCancel: document.getElementById("entry-cancel"),
  entryPocketId: document.getElementById("entry-pocket-id"),
  entriesTableBody: document.getElementById("entries-table-body"),
  sortHeaders: Array.from(document.querySelectorAll("th[data-table][data-sort-key]")),
};

function getCurrentMonth() {
  const now = new Date();
  const year = now.getFullYear();
  const month = `${now.getMonth() + 1}`.padStart(2, "0");
  return `${year}-${month}`;
}

function formatEur(cents) {
  return new Intl.NumberFormat("fr-FR", {
    style: "currency",
    currency: "EUR",
  }).format((Number(cents) || 0) / 100);
}

function toCents(value) {
  return Math.round(Number(value || 0) * 100);
}

function fromCents(cents) {
  return ((Number(cents) || 0) / 100).toFixed(2);
}

function normalizeLabelKey(value) {
  return String(value || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
}

function formatCategoryLabel(category) {
  const raw = String(category || "");
  if (!raw) return "-";
  const key = normalizeLabelKey(raw);
  return CATEGORY_LABELS[key] || raw;
}

function formatExpenseTypeLabel(expenseType) {
  return EXPENSE_TYPE_LABELS[expenseType] || expenseType;
}

function formatEntryKindLabel(entryKind) {
  return ENTRY_KIND_LABELS[entryKind] || entryKind;
}

function compareSortValues(a, b) {
  if (typeof a === "number" && typeof b === "number") {
    return a - b;
  }
  const left = String(a || "").toLowerCase();
  const right = String(b || "").toLowerCase();
  return left.localeCompare(right, "fr", { sensitivity: "base" });
}

function getSortValue(tableKey, item, sortKey) {
  if (tableKey === "expenses" && sortKey === "detail") {
    return splitPreview(item);
  }
  if (tableKey === "pockets" && sortKey === "owner") {
    return item.owner_type === "household" ? "Foyer" : item.owner_name || "";
  }
  return item?.[sortKey] ?? "";
}

function getSortedItems(tableKey, items) {
  const list = Array.isArray(items) ? [...items] : [];
  const sort = state.sorting[tableKey];
  if (!sort || !sort.key) {
    return list;
  }
  list.sort((left, right) => {
    const valueLeft = getSortValue(tableKey, left, sort.key);
    const valueRight = getSortValue(tableKey, right, sort.key);
    const result = compareSortValues(valueLeft, valueRight);
    return sort.direction === "asc" ? result : -result;
  });
  return list;
}

function updateSortHeadersUI() {
  if (!els.sortHeaders || !els.sortHeaders.length) return;
  for (const header of els.sortHeaders) {
    const tableKey = header.dataset.table;
    const sortKey = header.dataset.sortKey;
    const activeSort = state.sorting[tableKey];
    header.classList.remove("sorted-asc", "sorted-desc");
    header.removeAttribute("aria-sort");
    if (activeSort && activeSort.key === sortKey) {
      header.classList.add(activeSort.direction === "asc" ? "sorted-asc" : "sorted-desc");
      header.setAttribute("aria-sort", activeSort.direction === "asc" ? "ascending" : "descending");
    }
  }
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  let payload = {};
  try {
    payload = await response.json();
  } catch (_error) {
    payload = {};
  }
  if (!response.ok) {
    throw new Error(payload.error || "Erreur API");
  }
  return payload;
}

function setAlert(message, level = "info") {
  if (!message) {
    els.alert.classList.add("hidden");
    els.alert.textContent = "";
    return;
  }
  els.alert.classList.remove("hidden");
  els.alert.textContent = message;
  els.alert.style.background = level === "error" ? "#fdeceb" : "#fef4e8";
  els.alert.style.color = level === "error" ? "#922629" : "#7b3e0f";
}

function populatePersonSelects() {
  const options = state.persons
    .map((person) => `<option value="${person.id}">${person.name}</option>`)
    .join("");

  if (els.globalPerson) {
    els.globalPerson.innerHTML = options;
  }
  if (els.expensePaidBy) {
    els.expensePaidBy.innerHTML = options;
  }
  if (els.expenseAssigned) {
    els.expenseAssigned.innerHTML = options;
  }
  if (els.incomeReceivedBy) {
    els.incomeReceivedBy.innerHTML = options;
  }
  if (els.pocketOwnerPerson) {
    els.pocketOwnerPerson.innerHTML = options;
  }

  if (!state.personId && state.persons.length > 0) {
    state.personId = state.persons[0].id;
  }
  if (els.globalPerson) {
    els.globalPerson.value = String(state.personId || "");
  }
}

function renderSplitInputs(expense = null) {
  const expenseType = els.expenseType.value;
  const splitMethod = els.expenseSplitMethod.value;

  if (expenseType !== "shared" || splitMethod === "equal") {
    els.splitInputs.innerHTML = "";
    return;
  }

  const isPercent = splitMethod === "custom_percent";
  els.splitInputs.innerHTML = `
    <div class="card-panel">
      <h4>${isPercent ? "Parts (%)" : "Parts fixes (EUR)"}</h4>
      <div class="grid-form">
        ${state.persons
          .map((person) => {
            const share = expense?.shares?.find((item) => item.person_id === person.id);
            const value = isPercent
              ? share
                ? (share.share_bps / 100).toFixed(2)
                : ""
              : share
                ? fromCents(share.fixed_cents)
                : "";
            return `
              <label>
                ${person.name}
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  data-share-person-id="${person.id}"
                  data-share-kind="${isPercent ? "percent" : "fixed"}"
                  value="${value}"
                  required
                />
              </label>
            `;
          })
          .join("")}
      </div>
    </div>
  `;
}

function renderExpenseTypeControls(expense = null) {
  if (!els.expenseType) return;
  const expenseType = els.expenseType.value;
  if (expenseType === "individual") {
    els.assignedWrapper.classList.remove("hidden");
    els.splitWrapper.classList.add("hidden");
    els.splitInputs.innerHTML = "";
  } else {
    els.assignedWrapper.classList.add("hidden");
    els.splitWrapper.classList.remove("hidden");
    renderSplitInputs(expense);
  }
}

function renderPocketOwnerControls() {
  if (!els.pocketOwnerType) return;
  if (els.pocketOwnerType.value === "person") {
    els.pocketOwnerPersonWrapper.classList.remove("hidden");
  } else {
    els.pocketOwnerPersonWrapper.classList.add("hidden");
  }
}

function renderCards() {
  if (!state.dashboard) {
    els.dashboardCards.innerHTML = "";
    return;
  }
  const cards = state.dashboard.cards;
  const cardDefs = [
    { label: "Depenses du foyer ce mois", value: cards.household_expense_cents },
    { label: "Depenses de la vue active", value: cards.selected_expense_cents },
    { label: "Patrimoine net", value: cards.net_worth_cents },
  ];
  if (state.view === "individual") {
    cardDefs.splice(1, 0, {
      label: "Mes depenses personnelles ce mois",
      value: cards.individual_expense_cents || 0,
    });
  }
  els.dashboardCards.innerHTML = cardDefs
    .map(
      (card) => `
      <article class="card">
        <div class="label">${card.label}</div>
        <div class="value">${formatEur(card.value)}</div>
      </article>
    `
    )
    .join("");
}

function labelForSeriesItem(item) {
  if (item.category) {
    return formatCategoryLabel(item.category);
  }
  return item.month || "-";
}

function colorForSeriesItem(item, index = 0) {
  const key = normalizeLabelKey(item?.category || "");
  if (key && CATEGORY_COLORS[key]) {
    return CATEGORY_COLORS[key];
  }
  return FALLBACK_CATEGORY_COLORS[index % FALLBACK_CATEGORY_COLORS.length];
}

function renderBarList(target, items) {
  if (!items || items.length === 0) {
    target.innerHTML = `<p class="muted">Aucune donnee pour cette periode.</p>`;
    return;
  }
  const max = Math.max(...items.map((item) => item.value_cents), 1);
  target.innerHTML = `
    <div class="bar-list">
      ${items
        .map((item, index) => {
          const pct = Math.max((item.value_cents / max) * 100, 1);
          const barColor = colorForSeriesItem(item, index);
          return `
            <div class="bar-item">
              <div class="bar-meta">
                <span>${labelForSeriesItem(item)}</span>
                <span>${formatEur(item.value_cents)}</span>
              </div>
              <div class="bar-track">
                <div class="bar-fill" style="width:${pct}%; background:${barColor};"></div>
              </div>
            </div>
          `;
        })
        .join("")}
    </div>
  `;
}

function renderLineChart(target, points) {
  if (!points || points.length === 0) {
    target.innerHTML = `<p class="muted">Aucune donnee pour cette periode.</p>`;
    return;
  }
  const width = 520;
  const height = 200;
  const padding = 20;
  const values = points.map((point) => point.value_cents);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = max - min || 1;

  const coords = points.map((point, index) => {
    const x =
      padding + (index * (width - padding * 2)) / Math.max(points.length - 1, 1);
    const y = height - padding - ((point.value_cents - min) / range) * (height - padding * 2);
    return [x, y];
  });
  const d = coords
    .map(([x, y], index) => `${index === 0 ? "M" : "L"} ${x.toFixed(2)} ${y.toFixed(2)}`)
    .join(" ");
  const lineColor = "#146b5b";

  target.innerHTML = `
    <svg class="line-chart" viewBox="0 0 ${width} ${height}">
      <path d="${d}" fill="none" stroke="${lineColor}" stroke-width="3"></path>
      ${coords
        .map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4" fill="${lineColor}"></circle>`)
        .join("")}
    </svg>
    <div class="line-labels">
      ${points.map((point) => `<span>${point.month}</span>`).join("")}
    </div>
  `;
}

function sankeyRibbonPath(x0, y0, x1, y1, h) {
  const c = (x1 - x0) * 0.42;
  return [
    `M ${x0} ${y0}`,
    `C ${x0 + c} ${y0}, ${x1 - c} ${y1}, ${x1} ${y1}`,
    `L ${x1} ${y1 + h}`,
    `C ${x1 - c} ${y1 + h}, ${x0 + c} ${y0 + h}, ${x0} ${y0 + h}`,
    "Z",
  ].join(" ");
}

function distributeLabelCenters(nodes, minGap, minY, maxY) {
  if (!nodes.length) {
    return {};
  }

  const desired = nodes
    .map((node) => ({ id: node.id, y: node.y + node.h / 2 }))
    .sort((a, b) => a.y - b.y);

  if (desired.length === 1) {
    return { [desired[0].id]: Math.max(minY, Math.min(desired[0].y, maxY)) };
  }

  const maxGap = (maxY - minY) / (desired.length - 1);
  const gap = Math.max(8, Math.min(minGap, maxGap));
  const yValues = new Array(desired.length);

  yValues[0] = Math.max(minY, desired[0].y);
  for (let i = 1; i < desired.length; i += 1) {
    yValues[i] = Math.max(desired[i].y, yValues[i - 1] + gap);
  }
  if (yValues[yValues.length - 1] > maxY) {
    yValues[yValues.length - 1] = maxY;
    for (let i = yValues.length - 2; i >= 0; i -= 1) {
      yValues[i] = Math.min(yValues[i], yValues[i + 1] - gap);
    }
  }
  if (yValues[0] < minY) {
    yValues[0] = minY;
    for (let i = 1; i < yValues.length; i += 1) {
      yValues[i] = Math.max(yValues[i], yValues[i - 1] + gap);
    }
  }

  const output = {};
  desired.forEach((node, index) => {
    output[node.id] = yValues[index];
  });
  return output;
}

function renderCashflowSankey(target, dashboard) {
  if (!target) return;
  if (!dashboard) {
    target.innerHTML = `<p class="muted">Aucune donnee pour cette periode.</p>`;
    return;
  }

  const totalIncome = Number(dashboard.cards?.selected_income_cents || 0);
  const totalExpense = Number(dashboard.cards?.selected_expense_cents || 0);
  if (totalIncome <= 0 && totalExpense <= 0) {
    target.innerHTML = `<p class="muted">Aucune donnee pour cette periode.</p>`;
    return;
  }

  const surplus = Math.max(totalIncome - totalExpense, 0);
  const deficit = Math.max(totalExpense - totalIncome, 0);
  const budgetTotal = Math.max(totalIncome, totalExpense);

  const incomeNodes = (dashboard.income_breakdown || [])
    .filter((item) => Number(item.value_cents) > 0)
    .map((item) => ({
      id: `income-${item.category}`,
      label: formatCategoryLabel(item.category),
      value_cents: Number(item.value_cents),
      kind: "income",
    }));
  if (deficit > 0) {
    incomeNodes.push({
      id: "income-deficit",
      label: "Déficit couvert",
      value_cents: deficit,
      kind: "deficit",
    });
  }

  const expenseNodes = (dashboard.expense_breakdown || [])
    .filter((item) => Number(item.value_cents) > 0)
    .map((item) => ({
      id: `expense-${item.category}`,
      label: formatCategoryLabel(item.category),
      value_cents: Number(item.value_cents),
      kind: "expense",
    }));
  if (surplus > 0) {
    expenseNodes.push({
      id: "expense-remaining",
      label: "Reste",
      value_cents: surplus,
      kind: "remaining",
    });
  }

  if (!incomeNodes.length || !expenseNodes.length || budgetTotal <= 0) {
    target.innerHTML = `<p class="muted">Aucune donnee pour cette periode.</p>`;
    return;
  }

  const width = 1200;
  const height = 420;
  const nodeWidth = 14;
  const xLeft = 140;
  const xMiddle = 560;
  const xRight = 930;
  const innerHeight = height - 48;
  const topPadding = 24;
  const gap = 12;

  const scale = Math.min(
    (innerHeight - gap * Math.max(incomeNodes.length - 1, 0)) / budgetTotal,
    (innerHeight - gap * Math.max(expenseNodes.length - 1, 0)) / budgetTotal,
    innerHeight / budgetTotal
  );
  const safeScale = Math.max(scale, 0.00001);

  const leftColumnHeight =
    budgetTotal * safeScale + gap * Math.max(incomeNodes.length - 1, 0);
  const rightColumnHeight =
    budgetTotal * safeScale + gap * Math.max(expenseNodes.length - 1, 0);
  const middleHeight = budgetTotal * safeScale;
  const leftStart = topPadding + (innerHeight - leftColumnHeight) / 2;
  const rightStart = topPadding + (innerHeight - rightColumnHeight) / 2;
  const middleStart = topPadding + (innerHeight - middleHeight) / 2;

  let yCursor = leftStart;
  const leftLayout = incomeNodes.map((node) => {
    const h = node.value_cents * safeScale;
    const layout = { ...node, x: xLeft, y: yCursor, h };
    yCursor += h + gap;
    return layout;
  });

  yCursor = rightStart;
  const rightLayout = expenseNodes.map((node) => {
    const h = node.value_cents * safeScale;
    const layout = { ...node, x: xRight, y: yCursor, h };
    yCursor += h + gap;
    return layout;
  });

  const middleNode = {
    id: "budget-month",
    label: `Budget ${dashboard.month}`,
    x: xMiddle,
    y: middleStart,
    h: middleHeight,
  };

  const ribbons = [];
  const leftOffsetById = {};
  const rightOffsetById = {};
  let middleInOffset = 0;
  let middleOutOffset = 0;

  for (const sourceNode of leftLayout) {
    const h = sourceNode.h;
    leftOffsetById[sourceNode.id] = (leftOffsetById[sourceNode.id] || 0) + h;
    const y0 = sourceNode.y + (leftOffsetById[sourceNode.id] - h);
    const y1 = middleNode.y + middleInOffset;
    middleInOffset += h;
    ribbons.push({
      d: sankeyRibbonPath(sourceNode.x + nodeWidth, y0, middleNode.x, y1, h),
      cls: sourceNode.kind === "deficit" ? "sankey-ribbon-deficit" : "sankey-ribbon-income",
      title: `${sourceNode.label}: ${formatEur(sourceNode.value_cents)}`,
    });
  }

  for (const targetNode of rightLayout) {
    const h = targetNode.h;
    rightOffsetById[targetNode.id] = (rightOffsetById[targetNode.id] || 0) + h;
    const y0 = middleNode.y + middleOutOffset;
    const y1 = targetNode.y + (rightOffsetById[targetNode.id] - h);
    middleOutOffset += h;
    ribbons.push({
      d: sankeyRibbonPath(middleNode.x + nodeWidth, y0, targetNode.x, y1, h),
      cls: targetNode.kind === "remaining" ? "sankey-ribbon-remaining" : "sankey-ribbon-expense",
      title: `${targetNode.label}: ${formatEur(targetNode.value_cents)}`,
    });
  }

  const leftLabels = leftLayout
    .map(
      (node) => `
      <text class="sankey-node-title" x="${node.x - 16}" y="${(node.y + node.h / 2 - 7).toFixed(2)}" text-anchor="end">${node.label}</text>
      <text class="sankey-node-value" x="${node.x - 16}" y="${(node.y + node.h / 2 + 10).toFixed(2)}" text-anchor="end">${formatEur(node.value_cents)}</text>
    `
    )
    .join("");

  const remainingNode = rightLayout.find((node) => node.kind === "remaining");
  const expenseNodesOnly = rightLayout.filter((node) => node.kind === "expense");
  const expenseLabelCenters = distributeLabelCenters(
    expenseNodesOnly,
    22,
    topPadding + 16,
    height - 20
  );

  const rightLabels = rightLayout
    .map((node) => {
      const nodeCenterY = node.y + node.h / 2;
      if (node.kind === "remaining") {
        return `
          <text class="sankey-node-title" x="${node.x + nodeWidth + 16}" y="${(
            nodeCenterY - 7
          ).toFixed(2)}">${node.label}</text>
          <text class="sankey-node-value is-positive" x="${node.x + nodeWidth + 16}" y="${(
            nodeCenterY + 10
          ).toFixed(2)}">${formatEur(node.value_cents)}</text>
        `;
      }

      const labelY = expenseLabelCenters[node.id] || nodeCenterY;
      const xLabel = node.x + nodeWidth + 38;
      return `
        <path class="sankey-label-line" d="M ${node.x + nodeWidth} ${nodeCenterY.toFixed(
          2
        )} L ${node.x + nodeWidth + 20} ${nodeCenterY.toFixed(2)} L ${(
          xLabel - 8
        ).toFixed(2)} ${labelY.toFixed(2)}"></path>
        <text class="sankey-node-inline" x="${xLabel}" y="${(
          labelY + 4
        ).toFixed(2)}">${node.label}: ${formatEur(node.value_cents)}</text>
      `;
    })
    .join("");

  const monthLabel = `Mois: ${dashboard.month} | Revenus: ${formatEur(totalIncome)} | Dépenses: ${formatEur(totalExpense)}`;
  const deltaLabel =
    surplus > 0
      ? `Reste: ${formatEur(surplus)}`
      : deficit > 0
        ? `Déficit: ${formatEur(deficit)}`
        : "Équilibre";
  const sideLabel = remainingNode
    ? `Reste: ${formatEur(remainingNode.value_cents)}`
    : deficit > 0
      ? `Déficit: ${formatEur(deficit)}`
      : "Équilibre";

  target.innerHTML = `
    <div class="sankey-legend">
      <span><i class="dot income"></i>Revenus</span>
      <span><i class="dot expense"></i>Dépenses</span>
      <span><i class="dot remaining"></i>Reste</span>
      <span><i class="dot deficit"></i>Déficit</span>
    </div>
    <div class="sankey-meta">
      <span>${monthLabel}</span>
      <span>${sideLabel || deltaLabel}</span>
    </div>
    <svg class="sankey-chart" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" role="img" aria-label="Sankey du mois sélectionné">
      ${ribbons
        .map(
          (item) => `<path class="${item.cls}" d="${item.d}"><title>${item.title}</title></path>`
        )
        .join("")}

      ${leftLayout
        .map(
          (node) =>
            `<rect class="sankey-node ${
              node.kind === "deficit" ? "sankey-deficit" : "sankey-income"
            }" x="${node.x}" y="${node.y}" width="${nodeWidth}" height="${node.h}" rx="4" ry="4"></rect>`
        )
        .join("")}
      <rect class="sankey-node sankey-middle" x="${middleNode.x}" y="${middleNode.y}" width="${nodeWidth}" height="${middleNode.h}" rx="4" ry="4"></rect>
      ${rightLayout
        .map(
          (node) =>
            `<rect class="sankey-node ${
              node.kind === "remaining" ? "sankey-remaining" : "sankey-expense"
            }" x="${node.x}" y="${node.y}" width="${nodeWidth}" height="${node.h}" rx="4" ry="4"></rect>`
        )
        .join("")}

      <text class="sankey-middle-title" x="${middleNode.x + nodeWidth / 2}" y="${middleNode.y - 10}" text-anchor="middle">${middleNode.label}</text>
      ${leftLabels}
      ${rightLabels}
    </svg>
  `;
}

function buildTreemapLayout(items, x, y, width, height, depth = 0) {
  if (!items.length) {
    return [];
  }
  if (items.length === 1) {
    return [{ ...items[0], x, y, width, height, depth }];
  }

  const total = items.reduce((acc, item) => acc + item.value_cents, 0);
  if (total <= 0) {
    return items.map((item) => ({ ...item, x, y, width, height, depth }));
  }

  let leftSum = 0;
  let splitIndex = 0;
  for (let i = 0; i < items.length; i += 1) {
    if (leftSum >= total / 2) {
      break;
    }
    leftSum += items[i].value_cents;
    splitIndex = i + 1;
  }
  splitIndex = Math.max(1, Math.min(splitIndex, items.length - 1));

  const leftItems = items.slice(0, splitIndex);
  const rightItems = items.slice(splitIndex);
  const leftRatio = leftSum / total;

  const horizontalSplit = width >= height;
  if (horizontalSplit) {
    const leftWidth = Math.max(1, width * leftRatio);
    const rightWidth = Math.max(1, width - leftWidth);
    return [
      ...buildTreemapLayout(leftItems, x, y, leftWidth, height, depth + 1),
      ...buildTreemapLayout(rightItems, x + leftWidth, y, rightWidth, height, depth + 1),
    ];
  }

  const topHeight = Math.max(1, height * leftRatio);
  const bottomHeight = Math.max(1, height - topHeight);
  return [
    ...buildTreemapLayout(leftItems, x, y, width, topHeight, depth + 1),
    ...buildTreemapLayout(rightItems, x, y + topHeight, width, bottomHeight, depth + 1),
  ];
}

function renderTreemap(target, items) {
  const data = (items || []).filter((item) => Number(item.value_cents) > 0);
  if (!data.length) {
    target.innerHTML = `<p class="muted">Aucune donnee pour cette periode.</p>`;
    return;
  }

  const sorted = [...data].sort((a, b) => b.value_cents - a.value_cents);
  const width = 560;
  const height = 260;
  const padding = 3;

  const layout = buildTreemapLayout(sorted, 0, 0, width, height);
  const total = sorted.reduce((acc, item) => acc + item.value_cents, 0);

  const svgContent = layout
    .map((item, index) => {
      const x = item.x + padding / 2;
      const y = item.y + padding / 2;
      const w = Math.max(1, item.width - padding);
      const h = Math.max(1, item.height - padding);
      const fill = TREEMAP_COLORS[index % TREEMAP_COLORS.length];
      const label = formatCategoryLabel(item.category);
      const pct = ((item.value_cents / total) * 100).toFixed(1);
      const canShowValue = w > 120 && h > 56;
      const canShowLabel = w > 68 && h > 28;
      const labelY = y + 18;
      const valueY = y + 36;

      return `
        <g>
          <rect class="treemap-node" x="${x.toFixed(2)}" y="${y.toFixed(2)}" width="${w.toFixed(2)}" height="${h.toFixed(2)}" rx="8" ry="8" fill="${fill}">
            <title>${label}: ${formatEur(item.value_cents)} (${pct}%)</title>
          </rect>
          ${canShowLabel ? `<text class="treemap-label" x="${(x + 10).toFixed(2)}" y="${labelY.toFixed(2)}">${label}</text>` : ""}
          ${canShowValue ? `<text class="treemap-value" x="${(x + 10).toFixed(2)}" y="${valueY.toFixed(2)}">${formatEur(item.value_cents)} (${pct}%)</text>` : ""}
        </g>
      `;
    })
    .join("");

  const legend = sorted
    .map((item, index) => {
      const color = TREEMAP_COLORS[index % TREEMAP_COLORS.length];
      const label = formatCategoryLabel(item.category);
      const pct = ((item.value_cents / total) * 100).toFixed(1);
      return `
        <div class="treemap-legend-item">
          <span class="treemap-legend-dot" style="background:${color};"></span>
          <span class="treemap-legend-text">${label}</span>
          <span class="treemap-legend-value">${formatEur(item.value_cents)} (${pct}%)</span>
        </div>
      `;
    })
    .join("");

  target.innerHTML = `
    <svg class="treemap-chart" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" role="img" aria-label="Treemap patrimoine global">
      ${svgContent}
    </svg>
    <div class="treemap-legend">${legend}</div>
  `;
}

function renderDashboard() {
  if (!state.dashboard) {
    return;
  }
  const expenseTop7 = (state.dashboard.expense_breakdown || []).slice(0, 7);
  renderCards();
  renderBarList(els.expenseBreakdownChart, expenseTop7);
  renderLineChart(els.expenseTrendChart, state.dashboard.expense_trend);
  renderTreemap(els.networthDistributionChart, state.dashboard.net_worth_distribution);
  renderLineChart(els.networthTrendChart, state.dashboard.net_worth_trend);
  renderCashflowSankey(els.cashflowSankeyChart, state.dashboard);
}

function splitPreview(expense) {
  if (expense.expense_type === "individual") {
    return `Pour ${expense.assigned_name || "-"}`;
  }
  if (expense.split_method === "equal") {
    return SPLIT_METHOD_LABELS.equal;
  }
  if (!expense.shares || expense.shares.length === 0) {
    return SPLIT_METHOD_LABELS[expense.split_method] || expense.split_method;
  }
  if (expense.split_method === "custom_percent") {
    return expense.shares
      .map((share) => `${share.person_name}: ${(share.share_bps / 100).toFixed(2)}%`)
      .join(" | ");
  }
  return expense.shares
    .map((share) => `${share.person_name}: ${formatEur(share.fixed_cents)}`)
    .join(" | ");
}

function refreshExpenseCategorySelect() {
  if (!els.expenseCategorySelect) return;
  const previousValue = els.expenseCategorySelect.value;
  if (!state.expenseCategories.length) {
    els.expenseCategorySelect.innerHTML = `<option value="">Aucune catégorie</option>`;
    return;
  }
  els.expenseCategorySelect.innerHTML = state.expenseCategories
    .map(
      (category) =>
        `<option value="${category.name}">${formatCategoryLabel(category.name)}</option>`
    )
    .join("");
  const hasPrevious = state.expenseCategories.some((category) => category.name === previousValue);
  els.expenseCategorySelect.value = hasPrevious
    ? previousValue
    : state.expenseCategories[0].name;
}

function ensureExpenseCategoryOption(categoryName) {
  if (!els.expenseCategorySelect || !categoryName) return;
  const exists = Array.from(els.expenseCategorySelect.options).some(
    (option) => option.value === categoryName
  );
  if (exists) return;
  const option = document.createElement("option");
  option.value = categoryName;
  option.textContent = `${formatCategoryLabel(categoryName)} (historique)`;
  els.expenseCategorySelect.appendChild(option);
}

function renderExpenseCategoriesTable() {
  if (!els.expenseCategoriesTableBody) return;
  const categories = getSortedItems("expense_categories", state.expenseCategories);
  if (!categories.length) {
    els.expenseCategoriesTableBody.innerHTML =
      `<tr><td colspan="2" class="muted">Aucune catégorie.</td></tr>`;
    return;
  }
  els.expenseCategoriesTableBody.innerHTML = categories
    .map(
      (category) => `
      <tr>
        <td>${formatCategoryLabel(category.name)}</td>
        <td>
          ${
            category.is_locked
              ? `<span class="muted">Système</span>`
              : `<button data-expense-category-action="edit" data-id="${category.id}">Modifier</button>
                 <button data-expense-category-action="delete" data-id="${category.id}" class="ghost">Supprimer</button>`
          }
        </td>
      </tr>
    `
    )
    .join("");
}

function renderExpensesTable() {
  const expenses = getSortedItems("expenses", state.expenses);
  els.expenseTableBody.innerHTML = expenses
    .map(
      (expense) => `
      <tr>
        <td>${expense.expense_date}</td>
        <td>${formatCategoryLabel(expense.category)}</td>
        <td>${formatExpenseTypeLabel(expense.expense_type)}</td>
        <td>${formatEur(expense.amount_cents)}</td>
        <td>${expense.paid_by_name}</td>
        <td>${splitPreview(expense)}</td>
        <td>
          <button data-action="edit" data-id="${expense.id}">Modifier</button>
          <button data-action="delete" data-id="${expense.id}" class="ghost">Supprimer</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function renderIncomesTable() {
  const incomes = getSortedItems("incomes", state.incomes);
  els.incomeTableBody.innerHTML = incomes
    .map(
      (income) => `
      <tr>
        <td>${income.income_date}</td>
        <td>${formatCategoryLabel(income.category)}</td>
        <td>${formatEur(income.amount_cents)}</td>
        <td>${income.received_by_name}</td>
        <td>${income.source || "-"}</td>
        <td>${income.description || "-"}</td>
        <td>
          <button data-income-action="edit" data-id="${income.id}">Modifier</button>
          <button data-income-action="delete" data-id="${income.id}" class="ghost">Supprimer</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function renderPocketsTable() {
  const pockets = getSortedItems("pockets", state.pockets);
  els.pocketsTableBody.innerHTML = pockets
    .map(
      (pocket) => `
      <tr>
        <td>${pocket.name}</td>
        <td>${formatCategoryLabel(pocket.category)}</td>
        <td>${pocket.owner_type === "household" ? "Foyer" : pocket.owner_name}</td>
        <td>
          <button data-pocket-action="edit" data-id="${pocket.id}">Modifier</button>
          <button data-pocket-action="delete" data-id="${pocket.id}" class="ghost">Supprimer</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function renderEntriesTable() {
  const entries = getSortedItems("entries", state.entries);
  els.entriesTableBody.innerHTML = entries
    .map(
      (entry) => `
      <tr>
        <td>${entry.entry_date}</td>
        <td>${entry.pocket_name}</td>
        <td>${formatEntryKindLabel(entry.entry_kind)}</td>
        <td>${formatEur(entry.amount_cents)}</td>
        <td>${entry.description || "-"}</td>
        <td>
          <button data-entry-action="edit" data-id="${entry.id}">Modifier</button>
          <button data-entry-action="delete" data-id="${entry.id}" class="ghost">Supprimer</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function refreshEntryPocketSelect() {
  els.entryPocketId.innerHTML = state.pockets
    .map((pocket) => `<option value="${pocket.id}">${pocket.name}</option>`)
    .join("");
}

function resetExpenseForm() {
  if (!els.expenseForm) return;
  els.expenseForm.reset();
  els.expenseForm.id.value = "";
  els.expenseForm.expense_date.value = `${state.month}-01`;
  els.expenseForm.amount_eur.value = "";
  if (els.expenseCategorySelect && state.expenseCategories.length) {
    els.expenseCategorySelect.value = state.expenseCategories[0].name;
  }
  els.expenseType.value = "shared";
  els.expenseSplitMethod.value = "equal";
  renderExpenseTypeControls();
}

function resetExpenseCategoryForm() {
  if (!els.expenseCategoryForm) return;
  els.expenseCategoryForm.reset();
  els.expenseCategoryForm.id.value = "";
}

function resetIncomeForm() {
  if (!els.incomeForm) return;
  els.incomeForm.reset();
  els.incomeForm.id.value = "";
  els.incomeForm.income_date.value = `${state.month}-01`;
  els.incomeForm.amount_eur.value = "";
}

function resetPocketForm() {
  if (!els.pocketForm) return;
  els.pocketForm.reset();
  els.pocketForm.id.value = "";
  els.pocketOwnerType.value = "household";
  renderPocketOwnerControls();
}

function resetEntryForm() {
  if (!els.entryForm) return;
  els.entryForm.reset();
  els.entryForm.id.value = "";
  els.entryForm.entry_date.value = `${state.month}-01`;
}

async function loadDashboard() {
  const query = new URLSearchParams({
    month: state.month,
    view: state.view,
  });
  if (state.view === "individual" && state.personId) {
    query.set("person_id", state.personId);
  }
  state.dashboard = await api(`/api/dashboard?${query.toString()}`);
  renderDashboard();
}

async function loadExpenses() {
  const query = new URLSearchParams({ month: state.month });
  const response = await api(`/api/expenses?${query.toString()}`);
  state.expenses = response.items || [];
  renderExpensesTable();
}

async function loadExpenseCategories() {
  const response = await api("/api/expense-categories");
  state.expenseCategories = response.items || [];
  renderExpenseCategoriesTable();
  refreshExpenseCategorySelect();
}

async function loadIncomes() {
  const query = new URLSearchParams({ month: state.month });
  const response = await api(`/api/incomes?${query.toString()}`);
  state.incomes = response.items || [];
  renderIncomesTable();
}

async function loadPockets() {
  const response = await api("/api/pockets");
  state.pockets = response.items || [];
  renderPocketsTable();
  refreshEntryPocketSelect();
}

async function loadEntries() {
  const query = new URLSearchParams({ month: state.month });
  const response = await api(`/api/wealth-entries?${query.toString()}`);
  state.entries = response.items || [];
  renderEntriesTable();
}

async function loadAll() {
  setAlert("");
  const results = await Promise.allSettled([
    loadDashboard(),
    loadExpenseCategories(),
    loadExpenses(),
    loadIncomes(),
    loadPockets(),
    loadEntries(),
  ]);
  const rejected = results.filter((result) => result.status === "rejected");
  if (rejected.length > 0) {
    const firstError = rejected[0].reason;
    const errorMessage = firstError?.message || "Erreur de chargement partiel";
    setAlert(`${errorMessage} (${rejected.length} module(s) en erreur)`, "error");
  }
}

function expensePayloadFromForm() {
  const form = els.expenseForm;
  const expenseType = form.expense_type.value;
  const category = form.category.value.trim();
  if (!category) {
    throw new Error("Sélectionnez une catégorie de dépense.");
  }
  const payload = {
    expense_date: form.expense_date.value,
    amount_cents: toCents(form.amount_eur.value),
    currency: "EUR",
    category,
    expense_type: expenseType,
    paid_by_person_id: Number(form.paid_by_person_id.value),
    description: form.description.value.trim(),
  };

  if (expenseType === "individual") {
    payload.assigned_person_id = Number(form.assigned_person_id.value);
  } else {
    payload.split_method = form.split_method.value;
    if (payload.split_method !== "equal") {
      const shareInputs = Array.from(
        els.splitInputs.querySelectorAll("input[data-share-person-id]")
      );
      payload.shares = shareInputs.map((input) => {
        const personId = Number(input.dataset.sharePersonId);
        const kind = input.dataset.shareKind;
        if (kind === "percent") {
          return {
            person_id: personId,
            share_bps: Math.round(Number(input.value || 0) * 100),
          };
        }
        return {
          person_id: personId,
          fixed_cents: toCents(input.value),
        };
      });
    }
  }
  return payload;
}

function incomePayloadFromForm() {
  const form = els.incomeForm;
  return {
    income_date: form.income_date.value,
    amount_cents: toCents(form.amount_eur.value),
    currency: "EUR",
    category: form.category.value.trim().toLowerCase(),
    received_by_person_id: Number(form.received_by_person_id.value),
    source: form.source.value.trim(),
    description: form.description.value.trim(),
  };
}

function expenseCategoryPayloadFromForm() {
  const form = els.expenseCategoryForm;
  return {
    name: form.name.value.trim(),
  };
}

function pocketPayloadFromForm() {
  const form = els.pocketForm;
  const ownerType = form.owner_type.value;
  const payload = {
    name: form.name.value.trim(),
    category: form.category.value,
    owner_type: ownerType,
    notes: form.notes.value.trim(),
    currency: "EUR",
  };
  if (ownerType === "person") {
    payload.owner_person_id = Number(form.owner_person_id.value);
  }
  return payload;
}

function entryPayloadFromForm() {
  const form = els.entryForm;
  return {
    pocket_id: Number(form.pocket_id.value),
    entry_date: form.entry_date.value,
    entry_kind: form.entry_kind.value,
    amount_cents: toCents(form.amount_eur.value),
    description: form.description.value.trim(),
  };
}

function applyExpenseToForm(expense) {
  const form = els.expenseForm;
  form.id.value = expense.id;
  form.expense_date.value = expense.expense_date;
  form.amount_eur.value = fromCents(expense.amount_cents);
  ensureExpenseCategoryOption(expense.category);
  form.category.value = expense.category;
  form.expense_type.value = expense.expense_type;
  form.paid_by_person_id.value = expense.paid_by_person_id;
  form.description.value = expense.description || "";
  if (expense.expense_type === "individual") {
    form.assigned_person_id.value = expense.assigned_person_id;
  } else {
    form.split_method.value = expense.split_method;
  }
  renderExpenseTypeControls(expense);
}

function applyPocketToForm(pocket) {
  const form = els.pocketForm;
  form.id.value = pocket.id;
  form.name.value = pocket.name;
  form.category.value = pocket.category;
  form.owner_type.value = pocket.owner_type;
  if (pocket.owner_person_id) {
    form.owner_person_id.value = pocket.owner_person_id;
  }
  form.notes.value = pocket.notes || "";
  renderPocketOwnerControls();
}

function applyEntryToForm(entry) {
  const form = els.entryForm;
  form.id.value = entry.id;
  form.pocket_id.value = entry.pocket_id;
  form.entry_date.value = entry.entry_date;
  form.entry_kind.value = entry.entry_kind;
  form.amount_eur.value = fromCents(entry.amount_cents);
  form.description.value = entry.description || "";
}

function applyIncomeToForm(income) {
  const form = els.incomeForm;
  form.id.value = income.id;
  form.income_date.value = income.income_date;
  form.amount_eur.value = fromCents(income.amount_cents);
  form.category.value = income.category;
  form.received_by_person_id.value = income.received_by_person_id;
  form.source.value = income.source || "";
  form.description.value = income.description || "";
}

function applyExpenseCategoryToForm(category) {
  const form = els.expenseCategoryForm;
  form.id.value = category.id;
  form.name.value = category.name;
}

function bindTabs() {
  els.tabs.forEach((tabBtn) => {
    tabBtn.addEventListener("click", () => {
      const selected = tabBtn.dataset.tab;
      state.tab = selected;
      els.tabs.forEach((btn) => btn.classList.toggle("is-active", btn === tabBtn));
      Object.entries(els.panels).forEach(([name, panel]) => {
        panel.classList.toggle("hidden", name !== selected);
      });
    });
  });
}

function bindGlobalControls() {
  if (!els.globalMonth || !els.globalView || !els.globalPerson || !els.personWrapper) return;
  els.globalMonth.value = state.month;
  els.globalView.value = state.view;

  els.globalMonth.addEventListener("change", async () => {
    state.month = els.globalMonth.value;
    await loadAll();
  });

  els.globalView.addEventListener("change", async () => {
    state.view = els.globalView.value;
    els.personWrapper.classList.toggle("hidden", state.view !== "individual");
    if (state.view === "individual") {
      state.personId = Number(els.globalPerson.value || state.personId);
    }
    await loadDashboard();
  });

  els.globalPerson.addEventListener("change", async () => {
    state.personId = Number(els.globalPerson.value);
    if (state.view === "individual") {
      await loadDashboard();
    }
  });
}

function bindTableSorting() {
  if (!els.sortHeaders || !els.sortHeaders.length) return;
  const renderByTable = {
    expense_categories: renderExpenseCategoriesTable,
    expenses: renderExpensesTable,
    incomes: renderIncomesTable,
    pockets: renderPocketsTable,
    entries: renderEntriesTable,
  };
  for (const header of els.sortHeaders) {
    header.addEventListener("click", () => {
      const tableKey = header.dataset.table;
      const sortKey = header.dataset.sortKey;
      const current = state.sorting[tableKey] || { key: sortKey, direction: "asc" };
      const direction =
        current.key === sortKey && current.direction === "asc" ? "desc" : "asc";
      state.sorting[tableKey] = { key: sortKey, direction };
      const render = renderByTable[tableKey];
      if (render) {
        render();
      }
      updateSortHeadersUI();
    });
  }
  updateSortHeadersUI();
}

function bindExpenseUI() {
  if (!els.expenseForm) return;
  els.expenseType.addEventListener("change", () => renderExpenseTypeControls());
  els.expenseSplitMethod.addEventListener("change", () => renderSplitInputs());

  els.expenseForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = expensePayloadFromForm();
      const id = els.expenseForm.id.value;
      if (id) {
        await api(`/api/expenses/${id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setAlert("Depense mise a jour.");
      } else {
        await api("/api/expenses", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setAlert("Depense creee.");
      }
      resetExpenseForm();
      await Promise.all([loadExpenses(), loadDashboard()]);
    } catch (error) {
      setAlert(error.message, "error");
    }
  });

  els.expenseCancel.addEventListener("click", () => resetExpenseForm());

  els.expenseTableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const id = Number(button.dataset.id);
    const action = button.dataset.action;
    const expense = state.expenses.find((item) => item.id === id);
    if (!expense) return;

    if (action === "edit") {
      applyExpenseToForm(expense);
      return;
    }

    if (action === "delete") {
      const ok = window.confirm("Supprimer cette depense ?");
      if (!ok) return;
      try {
        await api(`/api/expenses/${id}`, { method: "DELETE" });
        setAlert("Depense supprimee.");
        await Promise.all([loadExpenses(), loadDashboard()]);
      } catch (error) {
        setAlert(error.message, "error");
      }
    }
  });
}

function bindExpenseCategoryUI() {
  if (!els.expenseCategoryForm || !els.expenseCategoriesTableBody || !els.expenseCategoryCancel) {
    return;
  }

  els.expenseCategoryForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = expenseCategoryPayloadFromForm();
      const id = els.expenseCategoryForm.id.value;
      if (id) {
        await api(`/api/expense-categories/${id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setAlert("Catégorie mise à jour.");
      } else {
        await api("/api/expense-categories", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setAlert("Catégorie créée.");
      }
      resetExpenseCategoryForm();
      await Promise.all([loadExpenseCategories(), loadExpenses(), loadDashboard()]);
    } catch (error) {
      setAlert(error.message, "error");
    }
  });

  els.expenseCategoryCancel.addEventListener("click", () => resetExpenseCategoryForm());

  els.expenseCategoriesTableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const id = Number(button.dataset.id);
    const action = button.dataset.expenseCategoryAction;
    const category = state.expenseCategories.find((item) => item.id === id);
    if (!category) return;

    if (action === "edit") {
      applyExpenseCategoryToForm(category);
      return;
    }

    if (action === "delete") {
      const ok = window.confirm("Supprimer cette catégorie ?");
      if (!ok) return;
      try {
        await api(`/api/expense-categories/${id}`, { method: "DELETE" });
        setAlert("Catégorie supprimée.");
        await Promise.all([loadExpenseCategories(), loadExpenses(), loadDashboard()]);
      } catch (error) {
        setAlert(error.message, "error");
      }
    }
  });
}

function bindIncomeUI() {
  if (!els.incomeForm) return;
  els.incomeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = incomePayloadFromForm();
      const id = els.incomeForm.id.value;
      if (id) {
        await api(`/api/incomes/${id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setAlert("Revenu mis a jour.");
      } else {
        await api("/api/incomes", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setAlert("Revenu cree.");
      }
      resetIncomeForm();
      await Promise.all([loadIncomes(), loadDashboard()]);
    } catch (error) {
      setAlert(error.message, "error");
    }
  });

  els.incomeCancel.addEventListener("click", () => resetIncomeForm());

  els.incomeTableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const id = Number(button.dataset.id);
    const action = button.dataset.incomeAction;
    const income = state.incomes.find((item) => item.id === id);
    if (!income) return;

    if (action === "edit") {
      applyIncomeToForm(income);
      return;
    }

    if (action === "delete") {
      const ok = window.confirm("Supprimer ce revenu ?");
      if (!ok) return;
      try {
        await api(`/api/incomes/${id}`, { method: "DELETE" });
        setAlert("Revenu supprime.");
        await Promise.all([loadIncomes(), loadDashboard()]);
      } catch (error) {
        setAlert(error.message, "error");
      }
    }
  });
}

function bindPocketUI() {
  if (!els.pocketForm) return;
  els.pocketOwnerType.addEventListener("change", () => renderPocketOwnerControls());
  els.pocketCancel.addEventListener("click", () => resetPocketForm());

  els.pocketForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = pocketPayloadFromForm();
      const id = els.pocketForm.id.value;
      if (id) {
        await api(`/api/pockets/${id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setAlert("Poche mise a jour.");
      } else {
        await api("/api/pockets", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setAlert("Poche creee.");
      }
      resetPocketForm();
      await Promise.all([loadPockets(), loadDashboard(), loadEntries()]);
    } catch (error) {
      setAlert(error.message, "error");
    }
  });

  els.pocketsTableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const id = Number(button.dataset.id);
    const action = button.dataset.pocketAction;
    const pocket = state.pockets.find((item) => item.id === id);
    if (!pocket) return;

    if (action === "edit") {
      applyPocketToForm(pocket);
      return;
    }

    if (action === "delete") {
      const ok = window.confirm("Supprimer cette poche ? (les entrees associees seront aussi supprimees)");
      if (!ok) return;
      try {
        await api(`/api/pockets/${id}`, { method: "DELETE" });
        setAlert("Poche supprimee.");
        await Promise.all([loadPockets(), loadEntries(), loadDashboard()]);
      } catch (error) {
        setAlert(error.message, "error");
      }
    }
  });
}

function bindEntryUI() {
  if (!els.entryForm) return;
  els.entryCancel.addEventListener("click", () => resetEntryForm());

  els.entryForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = entryPayloadFromForm();
      const id = els.entryForm.id.value;
      if (id) {
        await api(`/api/wealth-entries/${id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setAlert("Entree mise a jour.");
      } else {
        await api("/api/wealth-entries", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setAlert("Entree creee.");
      }
      resetEntryForm();
      await Promise.all([loadEntries(), loadDashboard()]);
    } catch (error) {
      setAlert(error.message, "error");
    }
  });

  els.entriesTableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const id = Number(button.dataset.id);
    const action = button.dataset.entryAction;
    const entry = state.entries.find((item) => item.id === id);
    if (!entry) return;

    if (action === "edit") {
      applyEntryToForm(entry);
      return;
    }

    if (action === "delete") {
      const ok = window.confirm("Supprimer cette entree ?");
      if (!ok) return;
      try {
        await api(`/api/wealth-entries/${id}`, { method: "DELETE" });
        setAlert("Entree supprimee.");
        await Promise.all([loadEntries(), loadDashboard()]);
      } catch (error) {
        setAlert(error.message, "error");
      }
    }
  });
}

async function bootstrap() {
  try {
    const meta = await api("/api/meta");
    state.meta = meta;
    state.persons = meta.persons || [];
    populatePersonSelects();
    bindTabs();
    bindGlobalControls();
    bindTableSorting();
    bindExpenseUI();
    bindExpenseCategoryUI();
    bindIncomeUI();
    bindPocketUI();
    bindEntryUI();
    renderExpenseTypeControls();
    renderPocketOwnerControls();
    resetExpenseForm();
    resetExpenseCategoryForm();
    resetIncomeForm();
    resetPocketForm();
    resetEntryForm();
    els.personWrapper.classList.toggle("hidden", state.view !== "individual");
    await loadAll();
    resetExpenseForm();
  } catch (error) {
    setAlert(error.message, "error");
  }
}

bootstrap();
