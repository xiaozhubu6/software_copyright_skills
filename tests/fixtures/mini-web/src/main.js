import { login, currentUser, logout } from "./auth.js";
import { listItems, addItem } from "./archive.js";

const app = document.getElementById("app");

function renderLogin() {
  app.innerHTML = `
    <h1>资料整理系统</h1>
    <p>请登录后管理资料条目。</p>
    <input id="username" placeholder="账号" />
    <input id="password" type="password" placeholder="密码" />
    <button id="loginBtn">登录</button>
    <p id="error"></p>
  `;
  document.getElementById("loginBtn").onclick = () => {
    const ok = login(
      document.getElementById("username").value,
      document.getElementById("password").value
    );
    if (!ok) {
      document.getElementById("error").textContent = "账号或密码错误";
      return;
    }
    renderHome();
  };
}

function renderHome() {
  const items = listItems();
  app.innerHTML = `
    <h1>资料整理系统</h1>
    <p>当前用户：${currentUser()}</p>
    <input id="title" placeholder="资料标题" />
    <button id="addBtn">新增资料</button>
    <button id="logoutBtn">退出</button>
    <ul>${items.map((item) => `<li>${item.title}</li>`).join("")}</ul>
  `;
  document.getElementById("addBtn").onclick = () => {
    addItem(document.getElementById("title").value || "未命名资料");
    renderHome();
  };
  document.getElementById("logoutBtn").onclick = () => {
    logout();
    renderLogin();
  };
}

if (currentUser()) {
  renderHome();
} else {
  renderLogin();
}
