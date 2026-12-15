# JEEVAN KUNDU — THE ULTIMATE CHESS BOT

A complete, professional chess application powered by the genuine **Stockfish 19** chess engine, featuring the supreme grandmaster opponent **Jeevan Kundu**.

---

## Quick Start (How to Run)

### Method 1: Windows 1-Click Launch (Recommended)
Simply double-click:
```bat
start.bat
```
This automatically starts the local HTTP server with correct WebAssembly MIME types and opens the application in your default web browser at `http://localhost:8080/index.html`.

### Method 2: Python Command Line
```bash
python server.py
```
Then visit `http://localhost:8080/index.html` in any modern web browser (Chrome, Edge, Firefox, Brave, Safari, etc.).

---

## Folder Structure

```
c:\chessbot\
│
├── index.html                   # Complete self-contained single-page application
├── start.bat                    # 1-click Windows launcher
├── server.py                    # Lightweight local Python server with WASM MIME types
├── README.md                    # Project documentation & instructions
│
├── stockfish-19-lite-single.js   # Official Stockfish 19 WebAssembly loader worker
├── stockfish-19-lite-single.wasm # Official Stockfish 19 WebAssembly engine binary (1.8 MB)
├── stockfish-19-asm.js          # Official Stockfish 19 Pure-JS fallback engine
│
└── tests/                       # Automated test suite
    ├── test_engine.js           # 35+ consecutive moves test in White & Black
    ├── test_rules_and_clock.js  # FIDE rules, castling, en passant, promotion, clock tests
    └── test_app_specs.js        # Specification and prompt requirement verifications
```

---

## Features & Highlights

### 1. Opening Screen
- Elegant welcome screen with exact requested message:
  > *"You think you can defeat Jeevan 🤣, Good luck."*
- Soothing design featuring warm ivory, muted sage green, and soft charcoal tones.
- Prominent **START GAME** button with smooth transitions.

### 2. Side Selection
- **Play as White**: User plays White, Jeevan Kundu plays Black.
- **Play as Black**: Jeevan Kundu plays White and immediately makes the opening move.
- **Random Side**: Automatically chooses a side with fair 50/50 probability.
- Automatic board perspective orientation matching user colour.

### 3. Genuine Stockfish 19 WebAssembly Engine
- Uses genuine **Stockfish 19** compiled to WebAssembly.
- Dedicated Web Worker thread prevents interface freezing during deep calculations.
- Zero-freeze state machine:
  - Sequence: `uci` -> `uciok` -> `ucinewgame` -> `isready` -> `readyok` -> `position fen ...` -> `go` -> `bestmove`.
  - Transaction tokens ensure stale engine calculations are never applied to new positions.
  - Alternating moves tested and verified for 35+ consecutive moves without interruption.
  - Pure JavaScript Stockfish 19 fallback included for restricted environments.

### 4. Time Controls (FIDE & Lichess Standards)
- **Bullet**: 1+0, 1+1, 2+1
- **Blitz**: 3+0, 3+2, 5+0, 5+3
- **Rapid**: 10+0, 10+5, 15+10, 25+0
- **Classical**: 30+0, 30+20, 60+0, 90+30, 120+0
- **Custom Time**: Starting time in minutes, increment in seconds, or Unlimited / No time limit mode.

### 5. Precision Dual Chess Clocks
- Sub-millisecond elapsed time calculation via `performance.now()`.
- Increments applied immediately upon move completion.
- Formats in `MM:SS`, automatically transitioning to `SS.t` with active pulse warning when under 10 seconds.
- Immediate timeout forfeiture detection.

### 6. Official Chess Rules (chess.js)
- Full legal move generation and validation.
- Castling (both kingside and queenside).
- En passant captures.
- Pawn promotion modal (Queen, Rook, Bishop, Knight).
- Checkmate, Stalemate, Threefold repetition, 50-move rule, and Insufficient material.

### 7. Game Completion Screens
Exact messages displayed on game end:
- **User Wins**: *"Congratulations! You defeated Jeevan Kundu!"*
- **Jeevan Wins**: *"HAHA! Khelna sikh le 100 elo ke bot 🤣"*
- **Draw**: *"Well played! It's a draw."*

---

## Verification & Automated Testing

To run the automated test suite:
```bash
node tests/test_app_specs.js
node tests/test_rules_and_clock.js
node tests/test_engine.js
```

All 3 automated test suites pass with 100% success rate:
- **Engine Reliability**: 35+ consecutive moves playing as White and Black without hanging.
- **Rules & Mechanics**: Kingside castling, queenside castling, en passant, promotion, checkmate, stalemate, and clock increments verified.
- **Specifications**: All 16 time control presets, exact dialogue strings, and assets verified.
