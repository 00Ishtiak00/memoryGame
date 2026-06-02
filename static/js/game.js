/* Memory Card Game — front-end logic */
(function () {
  "use strict";

  const GRID = { easy: 4, medium: 6, hard: 8 };
  const EMOJIS = [
    "🍎","🍌","🍇","🍒","🍓","🍑","🥝","🍍","🥥","🍉","🍊","🍋",
    "🐶","🐱","🦊","🐼","🐸","🐵","🦁","🐯","🐨","🐰","🐷","🐮",
    "🚀","⭐","🌙","🔥","⚡","🎵","🎲","🎯","💎","🎈","🍀","🌈"
  ];

  let board, firstCard, secondCard, lock = false;
  let moves = 0, matches = 0, totalPairs = 0;
  let timer = null, seconds = 0, started = false;

  const $ = (id) => document.getElementById(id);

  function shuffle(arr) {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }

  function currentDifficulty() {
    const el = document.querySelector('input[name="difficulty"]:checked');
    return el ? el.value : "easy";
  }

  function resetState() {
    clearInterval(timer);
    timer = null; seconds = 0; started = false;
    moves = 0; matches = 0; firstCard = null; secondCard = null; lock = false;
    $("timer").textContent = "0s";
    $("moves").textContent = "0";
    $("matches").textContent = "0";
  }

  function buildBoard() {
    resetState();
    board = $("board");
    const size = GRID[currentDifficulty()];
    totalPairs = (size * size) / 2;

    const faces = shuffle(EMOJIS.slice()).slice(0, totalPairs);
    const deck = shuffle([...faces, ...faces]);

    board.dataset.difficulty = currentDifficulty();
    board.style.setProperty("--cols", size);
    board.innerHTML = "";

    deck.forEach((face) => {
      const card = document.createElement("button");
      card.className = "card-tile";
      card.type = "button";
      card.dataset.face = face;
      card.innerHTML = `
        <span class="card-inner">
          <span class="card-face card-front">?</span>
          <span class="card-face card-back">${face}</span>
        </span>`;
      card.addEventListener("click", () => onFlip(card));
      board.appendChild(card);
    });
  }

  function startTimer() {
    if (started) return;
    started = true;
    timer = setInterval(() => {
      seconds++;
      $("timer").textContent = seconds + "s";
    }, 1000);
  }

  function onFlip(card) {
    if (lock || card.classList.contains("flipped") || card.classList.contains("matched")) return;
    startTimer();
    card.classList.add("flipped");

    if (!firstCard) { firstCard = card; return; }

    secondCard = card;
    moves++;
    $("moves").textContent = moves;
    checkMatch();
  }

  function checkMatch() {
    const isMatch = firstCard.dataset.face === secondCard.dataset.face;
    if (isMatch) {
      firstCard.classList.add("matched");
      secondCard.classList.add("matched");
      matches++;
      $("matches").textContent = matches;
      resetTurn();
      if (matches === totalPairs) finishGame();
    } else {
      lock = true;
      setTimeout(() => {
        firstCard.classList.remove("flipped");
        secondCard.classList.remove("flipped");
        resetTurn();
      }, 750);
    }
  }

  function resetTurn() {
    firstCard = null; secondCard = null; lock = false;
  }

  function getCookie(name) {
    const m = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
    return m ? m.pop() : "";
  }

  async function finishGame() {
    clearInterval(timer);
    const payload = {
      difficulty: currentDifficulty(),
      moves: moves,
      time_seconds: seconds,
      won: true,
    };

    let data = { score: 0, new_best: false };
    try {
      const res = await fetch(window.GAME_CONFIG.submitUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: JSON.stringify(payload),
      });
      if (res.ok) data = await res.json();
    } catch (e) {
      console.error("Could not submit result:", e);
    }

    $("finalScore").textContent = data.score;
    $("finalTime").textContent = seconds + "s";
    $("finalMoves").textContent = moves;
    $("bestMsg").classList.toggle("d-none", !data.new_best);

    const modal = new bootstrap.Modal($("gameOverModal"));
    modal.show();
  }

  document.addEventListener("DOMContentLoaded", () => {
    buildBoard();
    $("startBtn").addEventListener("click", buildBoard);
    $("restartBtn").addEventListener("click", buildBoard);
    $("playAgainBtn").addEventListener("click", buildBoard);
    document.querySelectorAll('input[name="difficulty"]').forEach((r) =>
      r.addEventListener("change", buildBoard)
    );
  });
})();
