
// =====================================
// GET URL PARAMETERS
// =====================================

const params = new URLSearchParams(window.location.search);

const mode = params.get("mode") || "PvP";

const player1 = params.get("player1") || "Player X";

const player2 = mode === "PvC"
    ? "Computer"
    : (params.get("player2") || "Player O");

const player1Id = params.get("player1_id");
const player2Id = params.get("player2_id");


// =====================================
// GAME ELEMENTS
// =====================================

const cells = document.querySelectorAll(".cell");

const gameBoard = document.getElementById("gameBoard");
const winningLine = document.getElementById("winningLine");

const turnIndicator = document.getElementById("turnIndicator");
const gameMessage = document.getElementById("gameMessage");

const playerXName = document.getElementById("playerXName");
const playerOName = document.getElementById("playerOName");

const playerXScore = document.getElementById("playerXScore");
const playerOScore = document.getElementById("playerOScore");

const restartButton = document.getElementById("restartButton");


// Result Popup Elements

const resultOverlay = document.getElementById("resultOverlay");
const resultPopup = document.getElementById("resultPopup");

const resultIcon = document.getElementById("resultIcon");
const resultTitle = document.getElementById("resultTitle");
const resultWinner = document.getElementById("resultWinner");
const resultDescription = document.getElementById("resultDescription");
const resultSymbol = document.getElementById("resultSymbol");

const resultPlayerXName = document.getElementById("resultPlayerXName");
const resultPlayerOName = document.getElementById("resultPlayerOName");

const resultPlayerXScore = document.getElementById("resultPlayerXScore");
const resultPlayerOScore = document.getElementById("resultPlayerOScore");

const resultPlayAgain = document.getElementById("resultPlayAgain");


// =====================================
// SOUND SYSTEM
// =====================================

let audioContext = null;

function getAudioContext() {

    if (!audioContext) {

        const AudioContextClass =
            window.AudioContext || window.webkitAudioContext;

        if (!AudioContextClass) {
            return null;
        }

        audioContext = new AudioContextClass();

    }

    if (audioContext.state === "suspended") {
        audioContext.resume();
    }

    return audioContext;

}


// Generate Electronic Sound

function playTone(frequency, duration, type = "sine", volume = 0.12, delay = 0) {

    const context = getAudioContext();

    if (!context) {
        return;
    }

    const oscillator = context.createOscillator();
    const gain = context.createGain();

    const startTime = context.currentTime + delay;

    oscillator.type = type;
    oscillator.frequency.setValueAtTime(frequency, startTime);

    gain.gain.setValueAtTime(volume, startTime);

    gain.gain.exponentialRampToValueAtTime(
        0.001,
        startTime + duration
    );

    oscillator.connect(gain);
    gain.connect(context.destination);

    oscillator.start(startTime);
    oscillator.stop(startTime + duration);

}


// X Move Sound

function playXSound() {

    playTone(600, 0.12, "sine", 0.10);

}


// O Move Sound

function playOSound() {

    playTone(420, 0.16, "triangle", 0.10);

}


// Button Click Sound

function playClickSound() {

    playTone(750, 0.07, "square", 0.05);

}


// Victory Sound

function playWinSound() {

    playTone(523, 0.18, "sine", 0.12, 0);
    playTone(659, 0.18, "sine", 0.12, 0.18);
    playTone(784, 0.22, "sine", 0.12, 0.36);
    playTone(1046, 0.45, "sine", 0.14, 0.58);

}


// Draw Sound

function playDrawSound() {

    playTone(400, 0.20, "triangle", 0.10, 0);
    playTone(350, 0.20, "triangle", 0.10, 0.22);
    playTone(300, 0.35, "triangle", 0.10, 0.44);

}


// =====================================
// GAME VARIABLES
// =====================================

let board = ["", "", "", "", "", "", "", "", ""];

let currentPlayer = "X";

let gameActive = true;

let resultSaved = false;


// =====================================
// WINNING COMBINATIONS
// =====================================

const winningCombinations = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8],

    [0, 3, 6],
    [1, 4, 7],
    [2, 5, 8],

    [0, 4, 8],
    [2, 4, 6]
];


// =====================================
// DISPLAY PLAYER DETAILS
// =====================================

playerXName.textContent = player1;
playerOName.textContent = player2;

resultPlayerXName.textContent = player1;
resultPlayerOName.textContent = player2;


// =====================================
// LOAD SCORES FROM MYSQL
// =====================================

async function loadScores() {

    try {

        const response = await fetch(
            `/api/scores?player1_id=${encodeURIComponent(player1Id)}&player2_id=${encodeURIComponent(player2Id)}`
        );

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Score Loading Failed");
        }

        playerXScore.textContent = data.X;
        playerOScore.textContent = data.O;

        return true;

    } catch (error) {

        console.error("Score Error:", error);

        return false;

    }

}


// =====================================
// UPDATE TURN
// =====================================

function updateTurn() {

    const currentName = currentPlayer === "X"
        ? player1
        : player2;

    turnIndicator.textContent = `${currentName}'S TURN`;

}


// =====================================
// CHECK WINNER
// =====================================

function checkWinner() {

    for (let combination of winningCombinations) {

        const [a, b, c] = combination;

        if (
            board[a] !== "" &&
            board[a] === board[b] &&
            board[b] === board[c]
        ) {

            return {
                symbol: board[a],
                combination: combination
            };

        }

    }

    return null;

}


// =====================================
// SHOW WINNING LINE
// =====================================

function showWinningLine(combination, symbol) {

    if (!winningLine) {
        console.error("Winning line element not found!");
        return;
    }

    const firstCell = cells[combination[0]];
    const lastCell = cells[combination[2]];

    const boardRect = gameBoard.getBoundingClientRect();

    const firstRect = firstCell.getBoundingClientRect();
    const lastRect = lastCell.getBoundingClientRect();

    const x1 = firstRect.left + firstRect.width / 2 - boardRect.left;
    const y1 = firstRect.top + firstRect.height / 2 - boardRect.top;

    const x2 = lastRect.left + lastRect.width / 2 - boardRect.left;
    const y2 = lastRect.top + lastRect.height / 2 - boardRect.top;

    const length = Math.sqrt(
        Math.pow(x2 - x1, 2) +
        Math.pow(y2 - y1, 2)
    );

    const angle = Math.atan2(
        y2 - y1,
        x2 - x1
    ) * (180 / Math.PI);

    const centerX = (x1 + x2) / 2;
    const centerY = (y1 + y2) / 2;

    winningLine.classList.remove(
        "show",
        "winner-x",
        "winner-o"
    );

    winningLine.style.animation = "none";

    winningLine.style.left = `${centerX}px`;
    winningLine.style.top = `${centerY}px`;
    winningLine.style.width = `${length}px`;

    winningLine.style.setProperty(
        "--line-angle",
        `${angle}deg`
    );

    if (symbol === "X") {
        winningLine.classList.add("winner-x");
    } else {
        winningLine.classList.add("winner-o");
    }

    void winningLine.offsetWidth;

    winningLine.style.animation = "";

    winningLine.classList.add("show");

}


// =====================================
// HIDE WINNING LINE
// =====================================

function hideWinningLine() {

    if (!winningLine) {
        return;
    }

    winningLine.classList.remove(
        "show",
        "winner-x",
        "winner-o"
    );

    winningLine.style.width = "0";
    winningLine.style.animation = "none";

}


// =====================================
// HANDLE CELL CLICK
// =====================================

function handleCellClick(event) {

    const index = Number(event.currentTarget.dataset.index);

    if (!gameActive || board[index] !== "") {
        return;
    }

    makeMove(index);

}


// =====================================
// MAKE MOVE
// =====================================

function makeMove(index) {

    if (!gameActive || board[index] !== "") {
        return;
    }

    board[index] = currentPlayer;

    cells[index].textContent = currentPlayer;

    cells[index].classList.add(
        currentPlayer.toLowerCase()
    );

    cells[index].disabled = true;


    // Play Move Sound

    if (currentPlayer === "X") {
        playXSound();
    } else {
        playOSound();
    }


    // Check Winner

    const winner = checkWinner();

    if (winner) {

        showWinningLine(
            winner.combination,
            winner.symbol
        );

        finishGame(winner.symbol);

        return;

    }


    // Check Draw

    if (!board.includes("")) {

        finishGame("Draw");

        return;

    }


    currentPlayer = currentPlayer === "X" ? "O" : "X";

    updateTurn();


    // Computer Turn

    if (mode === "PvC" && currentPlayer === "O") {

        gameActive = false;

        turnIndicator.textContent = "COMPUTER IS THINKING...";

        setTimeout(computerMove, 600);

    }

}


// =====================================
// COMPUTER MOVE
// =====================================

function computerMove() {

    if (!gameActive && board.includes("")) {

        const emptyCells = [];

        board.forEach((value, index) => {

            if (value === "") {
                emptyCells.push(index);
            }

        });

        let selectedMove = findBestMove("O");

        if (selectedMove === null) {
            selectedMove = findBestMove("X");
        }

        if (selectedMove === null && board[4] === "") {
            selectedMove = 4;
        }

        if (selectedMove === null) {

            const randomIndex = Math.floor(
                Math.random() * emptyCells.length
            );

            selectedMove = emptyCells[randomIndex];

        }

        currentPlayer = "O";

        gameActive = true;

        makeMove(selectedMove);

    }

}


// =====================================
// FIND BEST MOVE
// =====================================

function findBestMove(symbol) {

    for (let combination of winningCombinations) {

        const [a, b, c] = combination;

        const values = [
            board[a],
            board[b],
            board[c]
        ];

        const count = values.filter(
            value => value === symbol
        ).length;

        const emptyIndex = combination.find(
            index => board[index] === ""
        );

        if (count === 2 && emptyIndex !== undefined) {
            return emptyIndex;
        }

    }

    return null;

}


// =====================================
// SAVE RESULT IN MYSQL
// =====================================

async function saveMatchResult(result) {

    try {

        const response = await fetch("/api/save-result", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                player1: player1,
                player2: player2,

                player1_id: Number(player1Id),
                player2_id: Number(player2Id),

                mode: mode,

                winner: result

            })

        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Unable To Save Result");
        }

        console.log("Match Saved Successfully!");

        const scoresLoaded = await loadScores();

        if (!scoresLoaded) {
            throw new Error("Match saved, but scores could not be loaded.");
        }

        restartButton.disabled = false;

        showResultPopup(result);

    } catch (error) {

        console.error("Result Saving Error:", error);

        gameMessage.textContent = "RESULT SAVE FAILED! PLEASE TRY AGAIN.";

        restartButton.disabled = false;

    }

}


// =====================================
// SHOW RESULT POPUP
// =====================================

function showResultPopup(result) {

    resultPlayerXScore.textContent = playerXScore.textContent;
    resultPlayerOScore.textContent = playerOScore.textContent;

    if (result === "Draw") {

        resultPopup.classList.add("draw");

        resultIcon.textContent = "🤝";
        resultTitle.textContent = "IT'S A DRAW!";
        resultWinner.textContent = "WELL PLAYED!";

        resultDescription.textContent =
            "An incredible match! Both players gave their best.";

        resultSymbol.textContent = "≡";

    } else {

        resultPopup.classList.remove("draw");

        const winnerName = result === "X"
            ? player1
            : player2;

        resultIcon.textContent = "🏆";
        resultTitle.textContent = "VICTORY!";
        resultWinner.textContent = `${winnerName} WINS!`;

        resultDescription.textContent =
            "Congratulations! What a fantastic performance!";

        resultSymbol.textContent = result;

    }

    resultOverlay.classList.add("show");

}


// =====================================
// FINISH GAME
// =====================================

function finishGame(result) {

    if (resultSaved) {
        return;
    }

    gameActive = false;
    resultSaved = true;

    cells.forEach(cell => {
        cell.disabled = true;
    });


    // Play Result Sound

    if (result === "Draw") {
        playDrawSound();
    } else {
        playWinSound();
    }


    if (result === "Draw") {

        gameMessage.textContent = "IT'S A DRAW!";
        turnIndicator.textContent = "MATCH DRAW";

    } else {

        const winnerName = result === "X"
            ? player1
            : player2;

        gameMessage.textContent = `${winnerName} WINS!`;
        turnIndicator.textContent = "MATCH COMPLETED";

    }

    gameMessage.textContent = "SAVING RESULT...";

    restartButton.disabled = true;

    saveMatchResult(result);

}


// =====================================
// RESTART GAME
// =====================================

function restartGame() {

    if (restartButton.disabled) {
        return;
    }

    playClickSound();

    resultOverlay.classList.remove("show");
    resultPopup.classList.remove("draw");

    hideWinningLine();

    board = ["", "", "", "", "", "", "", "", ""];

    currentPlayer = "X";

    gameActive = true;

    resultSaved = false;

    cells.forEach(cell => {

        cell.textContent = "";

        cell.classList.remove("x", "o");

        cell.disabled = false;

    });

    gameMessage.textContent = "";

    restartButton.disabled = false;

    updateTurn();

}


// =====================================
// EVENT LISTENERS
// =====================================

cells.forEach(cell => {

    cell.addEventListener("click", handleCellClick);

});

restartButton.addEventListener("click", restartGame);

resultPlayAgain.addEventListener("click", restartGame);


// =====================================
// INITIALIZE GAME
// =====================================

resultOverlay.classList.remove("show");

hideWinningLine();

loadScores();

updateTurn();
