let accessToken = null;

let offsetX = 0;
let offsetY = 0;

const triggerRadius = 50;
const pushForce = 30;

const btn = document.getElementById("hideBtn");
const style = window.getComputedStyle(btn);
const matrix = new DOMMatrix(style.transform);

const baseOffsetX = matrix.m41;
const baseOffsetY = matrix.m42;

const authScreen = document.getElementById('authScreen');
const appScreen = document.getElementById('appScreen');
const errorMsg = document.getElementById('errorMsg');

async function apiFetch(url, options = {}) {
  options.headers = options.headers || {};
  if (accessToken) {
    options.headers['Authorization'] = `Bearer ${accessToken}`;
  }

  let res = await fetch(url, options);

  if (res.status === 401) {
    const refreshRes = await fetch('/refresh', { method: 'POST' });
    if (refreshRes.ok) {
      const data = await refreshRes.json();
      accessToken = data.token;
      options.headers['Authorization'] = `Bearer ${accessToken}`;
      res = await fetch(url, options);
    } else {
      await logout(false);
    }
  }
  return res;
}

function showAuth() {
  authScreen.style.display = 'flex';
  appScreen.style.display = 'none';
}

async function showApp() {
  const loaded = await loadCount();
  if (loaded) {
    authScreen.style.display = 'none';
    appScreen.style.display = 'flex';
  }
}

async function auth(endpoint) {
  errorMsg.textContent = '';
  const username = document.getElementById('usernameInput').value.trim();
  const password = document.getElementById('passwordInput').value.trim();

  if (!username || !password) {
    errorMsg.textContent = 'Заполните все поля';
    return;
  }

  const res = await fetch(`/${endpoint}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });

  const data = await res.json();
  if (!res.ok) {
    errorMsg.textContent = Array.isArray(data.detail)
      ? data.detail[0].msg.replace('Value error, ', '')
      : (data.detail || 'Ошибка');
    return;
  }

  accessToken = data.token;
  await showApp();
}

async function loadCount() {
  const res = await apiFetch('/count');
  if (!res.ok) return false;

  const data = await res.json();
  document.getElementById('counter').textContent = data.count + '$';
  document.getElementById('displayUser').textContent = data.username;
  return true;
}

async function send(action) {
  const res = await apiFetch(`/${action}`, { method: 'POST' });
  if (!res.ok) return;

  const data = await res.json();
  document.getElementById('counter').textContent = data.count + '$';
}

async function logout(notifyServer = true) {
  if (notifyServer) {
    await fetch('/logout', { method: 'POST' });
  }
  accessToken = null;
  document.getElementById('counter').textContent = '0 $';
  document.getElementById('displayUser').textContent = '';
  document.getElementById('usernameInput').value = '';
  document.getElementById('passwordInput').value = '';

  btn.style.transform = '';

  showAuth();
}

// Навешиваем обработчики на кнопки
document.getElementById('loginBtn').addEventListener('click', () => auth('login'));
document.getElementById('registerBtn').addEventListener('click', () => auth('register'));
document.getElementById('incBtn').addEventListener('click', () => send('increment'));
document.getElementById('decBtn').addEventListener('click', () => send('decrement'));
document.getElementById('resetBtn').addEventListener('click', () => send('reset'));
document.getElementById('logoutBtn').addEventListener('click', () => logout());

btn.addEventListener('click', () => send('congratulate'));

document.addEventListener('mousemove', (e) => {
    const rect = btn.getBoundingClientRect();

    const btnCenterX = rect.left + rect.width / 2;
    const btnCenterY = rect.top + rect.height / 2;

    const deltaX = btnCenterX - e.clientX;
    const deltaY = btnCenterY - e.clientY;

    const distance = Math.hypot(deltaX, deltaY);

    if (distance < triggerRadius) {
        const angle = Math.atan2(deltaY, deltaX);

        if (angle * (180) / Math.PI > 25 && angle * (180) / Math.PI < 45){
            return
        }

        let nextX = offsetX + Math.cos(angle) * pushForce;
        let nextY = offsetY + Math.sin(angle) * pushForce;

        const maxLeft = -rect.left + offsetX + 40;
        const maxRight = window.innerWidth - rect.right + offsetX - 40;
        const maxTop = -rect.top + offsetY + 80;
        const maxBottom = window.innerHeight - rect.bottom + offsetY - 40;

        if (nextX < maxLeft || nextX > maxRight) nextX = 0;
        if (nextY < maxTop || nextY > maxBottom) nextY = 0;

        offsetX = nextX;
        offsetY = nextY;

        btn.style.transform = `translate(${offsetX}px, ${offsetY}px)`;
      }
});

// Старт приложения
showApp();
