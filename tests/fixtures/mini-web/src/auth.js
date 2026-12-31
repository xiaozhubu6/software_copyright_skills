const USER = "admin";
const PASS = "admin123";

export function login(username, password) {
  if (username === USER && password === PASS) {
    sessionStorage.setItem("mini-archive-user", username);
    return true;
  }
  return false;
}

export function currentUser() {
  return sessionStorage.getItem("mini-archive-user");
}

export function logout() {
  sessionStorage.removeItem("mini-archive-user");
}
