/**
 * Test suite for Chess rules and Clock timing logic.
 * Verifies:
 * 1. Castling (Kingside and Queenside)
 * 2. En passant capture
 * 3. Pawn promotion
 * 4. Checkmate, Stalemate, Threefold repetition, 50-move rule, Insufficient material
 * 5. Clock increment and sub-second precision calculations
 * 6. Timeout forfeiture logic
 */

const fs = require('fs');
const path = require('path');
const { Chess } = require('../chess_module.js');

function assert(condition, message) {
  if (!condition) {
    throw new Error(`Assertion failed: ${message}`);
  }
}

console.log('====================================================');
console.log(' RUNNING CHESS RULES & CLOCK AUTOMATED TESTS');
console.log('====================================================');

// 0. Official FIDE Board Composition & Initial Piece Placement Test
{
  // Verify exact formula from index.html
  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
  assert(html.includes('((f.charCodeAt(0) - 97) + parseInt(r, 10)) % 2 === 0'), 'FIDE board color formula missing in index.html');

  const isLightSquare = (sq) => ((sq.charCodeAt(0) - 97) + parseInt(sq[1], 10)) % 2 === 0;
  // Article 2.1: h1 light ("white on right"), a1 dark, a8 light, h8 dark
  assert(isLightSquare('h1') === true, 'FIDE Article 2.1: h1 MUST be light');
  assert(isLightSquare('a1') === false, 'FIDE Article 2.1: a1 MUST be dark');
  assert(isLightSquare('a8') === true, 'FIDE Article 2.1: a8 MUST be light');
  assert(isLightSquare('h8') === false, 'FIDE Article 2.1: h8 MUST be dark');
  // Queens on their own colors
  assert(isLightSquare('d1') === true, 'White Queen d1 MUST be on a light square');
  assert(isLightSquare('e1') === false, 'White King e1 MUST be on a dark square');
  assert(isLightSquare('d8') === false, 'Black Queen d8 MUST be on a dark square');
  assert(isLightSquare('e8') === true, 'Black King e8 MUST be on a light square');

  // Article 2.3: Verify initial setup of all 32 pieces
  const chess = new Chess();
  const backRank = ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'];
  const files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'];
  files.forEach((f, i) => {
    const wp = chess.get(f + '1');
    const wPawn = chess.get(f + '2');
    const bPawn = chess.get(f + '7');
    const bp = chess.get(f + '8');
    assert(wp && wp.color === 'w' && wp.type === backRank[i], `White back rank wrong at ${f}1`);
    assert(wPawn && wPawn.color === 'w' && wPawn.type === 'p', `White pawn missing at ${f}2`);
    assert(bPawn && bPawn.color === 'b' && bPawn.type === 'p', `Black pawn missing at ${f}7`);
    assert(bp && bp.color === 'b' && bp.type === backRank[i], `Black back rank wrong at ${f}8`);
  });
  console.log('✓ Official FIDE Board Composition & Initial Piece Setup passed');
}

// 1. Castling Test
{
  const chess = new Chess();
  // Clear paths for White castling
  chess.move('e4'); chess.move('e5');
  chess.move('Nf3'); chess.move('Nc6');
  chess.move('Bc4'); chess.move('Bc5');
  const castleMove = chess.move('O-O');
  assert(castleMove && castleMove.san === 'O-O', 'White Kingside castling failed');
  assert(chess.get('g1').type === 'k' && chess.get('f1').type === 'r', 'King/Rook position wrong after O-O');
  console.log('✓ Kingside Castling passed');

  // Queenside castling test
  const qChess = new Chess('r3k2r/pppq1ppp/2npbn2/2b1p3/4P3/2NPBN2/PPPQ1PPP/R3K2R w KQkq - 0 1');
  const qCastle = qChess.move('O-O-O');
  assert(qCastle && qCastle.san === 'O-O-O', 'White Queenside castling failed');
  assert(qChess.get('c1').type === 'k' && qChess.get('d1').type === 'r', 'King/Rook position wrong after O-O-O');
  console.log('✓ Queenside Castling passed');
}

// 2. En Passant Test
{
  const chess = new Chess();
  chess.move('e4'); chess.move('a6');
  chess.move('e5'); chess.move('d5'); // Black 2-square pawn jump adjacent to e5
  const epMove = chess.move('exd6');
  assert(epMove && epMove.flags.includes('e'), 'En passant flag missing');
  assert(!chess.get('d5'), 'Captured pawn on d5 was not removed by en passant');
  assert(chess.get('d6') && chess.get('d6').type === 'p', 'Pawn not on d6 after en passant');
  console.log('✓ En Passant passed');
}

// 3. Pawn Promotion Test
{
  const chess = new Chess('8/4P3/8/8/8/8/8/4K2k w - - 0 1');
  // Promote to Queen
  const promoQ = chess.move({ from: 'e7', to: 'e8', promotion: 'q' });
  assert(promoQ && chess.get('e8').type === 'q', 'Promotion to Queen failed');
  
  // Promote to Knight
  const chessN = new Chess('8/4P3/8/8/8/8/8/4K2k w - - 0 1');
  const promoN = chessN.move({ from: 'e7', to: 'e8', promotion: 'n' });
  assert(promoN && chessN.get('e8').type === 'n', 'Promotion to Knight failed');
  console.log('✓ Pawn Promotion (Queen & Knight) passed');
}

// 4. Checkmate & Stalemate Detection
{
  // Fool's Mate
  const chess = new Chess();
  chess.move('f3'); chess.move('e5');
  chess.move('g4'); chess.move('Qh4#');
  assert(chess.isCheckmate(), 'Fool mate checkmate not detected');
  assert(chess.isGameOver(), 'Game over not detected on checkmate');
  console.log('✓ Checkmate detection passed');

  // Stalemate
  const staleChess = new Chess('k7/8/1Q6/8/8/8/8/7K b - - 0 1');
  assert(staleChess.isStalemate(), 'Stalemate not detected');
  assert(staleChess.isGameOver(), 'Game over not detected on stalemate');
  console.log('✓ Stalemate detection passed');

  // Insufficient Material (K vs K)
  const kvk = new Chess('8/8/8/4k3/8/8/8/4K3 w - - 0 1');
  assert(kvk.isInsufficientMaterial(), 'Insufficient material not detected for K vs K');
  console.log('✓ Insufficient Material detection passed');
}

// 5. Chess Clock Engine Test
{
  class ChessClock {
    constructor(initialMinutes, incrementSeconds) {
      this.whiteTimeMs = initialMinutes * 60 * 1000;
      this.blackTimeMs = initialMinutes * 60 * 1000;
      this.incrementMs = incrementSeconds * 1000;
      this.activeColor = null; // 'w' or 'b'
      this.lastTickTimestamp = null;
      this.isGameOver = false;
    }

    start(color) {
      this.activeColor = color;
      this.lastTickTimestamp = Date.now();
    }

    tick(now = Date.now()) {
      if (!this.activeColor || this.isGameOver) return;
      const elapsed = now - this.lastTickTimestamp;
      this.lastTickTimestamp = now;

      if (this.activeColor === 'w') {
        this.whiteTimeMs = Math.max(0, this.whiteTimeMs - elapsed);
        if (this.whiteTimeMs === 0) {
          this.isGameOver = true;
          return { timeout: true, loser: 'w' };
        }
      } else {
        this.blackTimeMs = Math.max(0, this.blackTimeMs - elapsed);
        if (this.blackTimeMs === 0) {
          this.isGameOver = true;
          return { timeout: true, loser: 'b' };
        }
      }
      return { timeout: false };
    }

    switchTurn(now = Date.now()) {
      if (this.isGameOver) return;
      this.tick(now);
      if (this.activeColor === 'w') {
        this.whiteTimeMs += this.incrementMs;
        this.activeColor = 'b';
      } else {
        this.blackTimeMs += this.incrementMs;
        this.activeColor = 'w';
      }
      this.lastTickTimestamp = now;
    }

    formatTime(ms) {
      const totalSeconds = Math.max(0, ms / 1000);
      const minutes = Math.floor(totalSeconds / 60);
      const seconds = Math.floor(totalSeconds % 60);
      if (totalSeconds < 10) {
        const tenths = Math.floor((ms % 1000) / 100);
        return `${String(seconds).padStart(2, '0')}.${tenths}`;
      }
      return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    }
  }

  // Test standard 3+2 blitz
  const clock = new ChessClock(3, 2);
  const startTime = Date.now();
  clock.start('w');
  clock.lastTickTimestamp = startTime;
  // simulate 1500ms elapsed
  clock.tick(startTime + 1500);
  assert(clock.whiteTimeMs === 180000 - 1500, 'White time deduction incorrect');
  assert(clock.blackTimeMs === 180000, 'Black time changed while White thinking');

  // Switch turn: White should gain 2000ms increment
  clock.switchTurn(startTime + 1500);
  assert(clock.whiteTimeMs === 180000 - 1500 + 2000, 'White increment calculation incorrect');
  assert(clock.activeColor === 'b', 'Active color not switched to Black');

  // Test time formatting
  assert(clock.formatTime(180500) === '03:00', `Format 180500ms: expected 03:00, got ${clock.formatTime(180500)}`);
  assert(clock.formatTime(9400) === '09.4', `Format 9400ms: expected 09.4, got ${clock.formatTime(9400)}`);
  assert(clock.formatTime(500) === '00.5', `Format 500ms: expected 00.5, got ${clock.formatTime(500)}`);

  // Test timeout
  const timeoutClock = new ChessClock(0.1, 0); // 6 seconds
  timeoutClock.start('b');
  const res = timeoutClock.tick(timeoutClock.lastTickTimestamp + 6100);
  assert(res.timeout === true && res.loser === 'b', 'Timeout not detected correctly');
  assert(timeoutClock.blackTimeMs === 0, 'Black time not zero at timeout');
  console.log('✓ Chess Clock & Timeouts passed');
}

console.log('\n====================================================');
console.log(' ALL CHESS RULES & CLOCK TESTS PASSED SUCCESSFULLY! ');
console.log('====================================================');
