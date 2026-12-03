(function () {
  "use strict";

  const millisecondsPerDay = 86_400_000;
  // Match EON's OwnershipCost: the purchase day is day one, and each divisor is at least one.
  const daysPerMonth = 30.4375;
  const daysPerYear = 365.25;
  const root = document.documentElement;
  const form = document.getElementById("purchase-calculator");
  const price = document.getElementById("purchase-price");
  const date = document.getElementById("purchase-date");
  const currency = document.getElementById("purchase-currency");
  const message = document.getElementById("calculator-message");
  const days = document.getElementById("calculator-days");
  const amounts = ["day", "month", "year"].map((unit) => document.getElementById("cost-per-" + unit));

  function localToday() {
    const now = new Date();
    // Date inputs use UTC midnight for a calendar date. Do the subtraction on the
    // same scale so daylight-saving changes don't affect the number of days.
    return Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  }

  function isoDate(day) {
    return new Date(day).toISOString().slice(0, 10);
  }

  function update() {
    const today = localToday();
    date.max = isoDate(today);
    const amount = Math.abs(price.valueAsNumber);
    const bought = date.valueAsNumber;
    const badPrice = price.validity.badInput || price.validity.rangeUnderflow;
    const badDate = date.validity.badInput || bought > today;
    const zh = root.dataset.lang === "zh";
    const lang = zh ? "zh-Hans" : "en";
    let error = "";
    if (badPrice) error = zh ? "请输入大于或等于 0 的价格。" : "Enter a price of zero or more.";
    else if (badDate) error = zh ? "请选择今天或更早的购买日期。" : "Choose a purchase date that is today or earlier.";

    price.setAttribute("aria-invalid", String(badPrice));
    date.setAttribute("aria-invalid", String(badDate));
    message.textContent = error;
    message.hidden = !error;
    const ready = !error && Number.isFinite(amount) && Number.isFinite(bought);
    days.hidden = !ready;
    if (!ready) {
      amounts.forEach((output) => { output.textContent = "—"; });
      return;
    }

    const ownedDays = (today - bought) / millisecondsPerDay + 1;
    const count = new Intl.NumberFormat(lang).format(ownedDays);
    days.textContent = zh ? "已持有 " + count + " 天"
      : "Owned for " + count + (ownedDays === 1 ? " day" : " days");

    const money = new Intl.NumberFormat(lang, { style: "currency", currency: currency.value });
    const minimum = 10 ** -money.resolvedOptions().maximumFractionDigits;
    const costs = [
      amount / ownedDays,
      amount / Math.max(ownedDays / daysPerMonth, 1),
      amount / Math.max(ownedDays / daysPerYear, 1),
    ];
    amounts.forEach((output, index) => {
      const cost = costs[index];
      output.textContent = cost > 0 && cost < minimum ? "<" + money.format(minimum) : money.format(cost);
    });
  }

  currency.value = root.dataset.lang === "zh" ? "CNY" : "USD";
  form.addEventListener("submit", (event) => event.preventDefault());
  form.addEventListener("input", update);
  document.getElementById("calculator-example").addEventListener("click", () => {
    price.value = "120";
    date.value = isoDate(localToday() - 729 * millisecondsPerDay);
    update();
  });
  new MutationObserver(update).observe(root, { attributes: true, attributeFilter: ["data-lang"] });
  window.addEventListener("focus", update);
  update();
})();
