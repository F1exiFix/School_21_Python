let token = null;
let currentField = [[0,0,0],[0,0,0],[0,0,0]];
let currentGameId = null;

// ---------- Утилита ----------
function authHeaders() { 
    return token ? { "Authorization": "Bearer " + token } : {}; 
}

// ---------- Авторизация ----------
async function signUp() {
    const login = document.getElementById("login").value;
    const password = document.getElementById("password").value;
    const res = await fetch("/sign-up", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ login, password })
    });
    const data = await res.json();
    document.getElementById("auth-status").innerText = data.success ? "Зарегистрирован" : "Ошибка";
}

async function signIn() {
    const login = document.getElementById("login").value;
    const password = document.getElementById("password").value;
    const res = await fetch("/sign-in", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ login, password })
    });
    const data = await res.json();
    if (data.accessToken) {
        token = data.accessToken;
        document.getElementById("auth-status").innerText = "Вошёл как " + login;
        document.getElementById("game-controls").style.display = "block";
        document.getElementById("history-section").style.display = "block";
        document.getElementById("leaderboard-section").style.display = "block";
    } else {
        document.getElementById("auth-status").innerText = "Ошибка входа";
    }
}

// ---------- Вспомогательные функции ----------
function emptyBoard() {
    return [[0,0,0],[0,0,0],[0,0,0]];
}

function drawBoard(cells) {
    const board = document.getElementById("board");
    board.innerHTML = "";
    for (let i = 0; i < 3; i++) {
        for (let j = 0; j < 3; j++) {
            const cell = document.createElement("button");
            cell.className = "cell";
            cell.innerText = cells[i][j] === 0 ? "" : (cells[i][j] === 1 ? "X" : "O");
            cell.onclick = () => makeMove(i, j);
            board.appendChild(cell);
        }
    }
}

// ---------- Игра ----------
async function createGame(vsComputer) {
    const res = await fetch("/games", {
        method: "POST",
        headers: { "Authorization": "Bearer " + token, "Content-Type": "application/json" },
        body: JSON.stringify({ vs_computer: vsComputer })
    });
    const data = await res.json();

    if (data.error) {
        document.getElementById("turn-status").innerText = data.error;
        return;
    }

    currentGameId = data.game_id;
    document.getElementById("board-section").style.display = "block";
    drawBoard(data.field.cells);
    document.getElementById("turn-status").innerText = "Игра создана. Ваш ход (X)";
}

async function makeMove(i, j) {
    if (!currentGameId) return;

    const newCells = currentField.map(row => row.slice());
    newCells[i][j] = 1; // игрок всегда X

    const res = await fetch(`/games/${currentGameId}`, {
        method: "POST",
        headers: {
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ field: { cells: newCells } }) // <-- Добавили }
    }); // <-- Добавили )

    if (!res.ok) {
        document.getElementById("turn-status").innerText = "Ошибка сервера";
        return;
    }

    const data = await res.json();

    if (data.error) {
        document.getElementById("turn-status").innerText = data.error;
        return;
    }

    // Обновляем текущее поле
    currentField = data.field.cells.map(row => row.slice());
    drawBoard(currentField);

    if (data.state_type === "win") {
        document.getElementById("turn-status").innerText = "Победа!";
        document.querySelectorAll('.cell').forEach(c => c.disabled = true);
    } else if (data.state_type === "draw") {
        document.getElementById("turn-status").innerText = "Ничья";
        document.querySelectorAll('.cell').forEach(c => c.disabled = true);
    } else {
        if (data.bot_move) {
            document.getElementById("turn-status").innerText = "Ход бота сделан. Ваш ход (X)";
        } else if (data.your_turn) {
            document.getElementById("turn-status").innerText = "Ваш ход (X)";
        } else {
            document.getElementById("turn-status").innerText = "Ход противника";
        }
    }
}

// ---------- Доступные игры ----------
async function loadAvailable() {
    const res = await fetch("/games/available", { headers: { "Authorization": "Bearer " + token } });
    const games = await res.json();
    const ul = document.getElementById("available-games");
    ul.innerHTML = "";
    games.forEach(g => {
        const li = document.createElement("li");
        li.innerText = g.game_id + " ";
        const btn = document.createElement("button");
        btn.innerText = "Присоединиться";
        btn.onclick = () => joinGame(g.game_id);
        li.appendChild(btn);
        ul.appendChild(li);
    });
}

async function loadGameState(gameId) {
    const res = await fetch(`/games/${gameId}`, {
        method: "GET",
        headers: { "Authorization": "Bearer " + token }
    });
    const data = await res.json();
    if (data.error) {
        alert(data.error);
        return;
    }
    currentGameId = gameId;
    currentField = data.field.cells.map(row => row.slice());
    drawBoard(currentField);
    document.getElementById("turn-status").innerText = 
        data.your_turn ? "Ваш ход" : "Ход противника";
}


async function joinGame(gameId) {
    const res = await fetch("/games/" + gameId + "/join", {
        method: "POST",
        headers: { "Authorization": "Bearer " + token }
    });
    const data = await res.json();
    if (data.success) {
        currentGameId = gameId;
        document.getElementById("board-section").style.display = "block";
        loadGameState(gameId); // Сразу отрисовываем поле после присоединения
        alert("Присоединились к игре " + gameId);
    } else {
        alert(data.error);
    }
}

// ---------- История ----------
async function loadHistory() {
    const res = await fetch("/games/history", { headers: { "Authorization": "Bearer " + token } });
    const games = await res.json();
    const ul = document.getElementById("history");
    ul.innerHTML = "";
    games.forEach(g => {
        const li = document.createElement("li");
        li.innerText = `${g.id} — ${g.state_type} (${g.created_at})`;
        ul.appendChild(li);
    });
}

// ---------- Лидерборд ----------
async function loadLeaderboard() {
    const res = await fetch("/leaderboard?n=5", { headers: { "Authorization": "Bearer " + token } });
    const players = await res.json();
    const ul = document.getElementById("leaderboard");
    ul.innerHTML = "";
    players.forEach(p => {
        const li = document.createElement("li");
        li.innerText = `${p.login}: ${p.win_ratio.toFixed(1)}`;
        ul.appendChild(li);
    });
}