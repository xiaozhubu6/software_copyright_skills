const KEY = "mini-archive-items";

export function listItems() {
  return JSON.parse(localStorage.getItem(KEY) || "[]");
}

export function addItem(title) {
  const items = listItems();
  items.push({ id: Date.now(), title });
  localStorage.setItem(KEY, JSON.stringify(items));
  return items;
}
